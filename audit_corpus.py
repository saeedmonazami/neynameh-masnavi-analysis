#!/usr/bin/env python3
"""Standalone read-only audit of the Masnavi / Neynameh corpus and retrieval JSON.

Dependencies: Python standard library + pandas + numpy only.
No transformers, no scikit-learn, no model downloads.

Creates (and only creates):
    audit_summary.json
    audit_report.md

It never modifies or deletes any pre-existing file.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from collections import Counter, defaultdict
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent
JSON_NAME = "neynameh_vs_masnavi_similarity.json"
NGRAM_N = 7
MAX_DF = 100
MIN_SHARED = 2
LENGTH_GATE = 0.85
CROSS_THRESHOLD = 0.90
INTERNAL_THRESHOLD = 0.90
INTERNAL_WIDE_THRESHOLD = 0.85
FUZZY_FALLBACK = 0.85

TRANS = {
    0x0622: "\u0627", 0x0623: "\u0627", 0x0625: "\u0627",
    0x0626: "\u06cc", 0x0627: "\u0627", 0x0629: "\u0647",
    0x06c0: "\u0647", 0x0649: "\u06cc", 0x064a: "\u06cc",
    0x0643: "\u06a9", 0x0640: "",
}


def log(message: str) -> None:
    print(f"[{datetime.now():%H:%M:%S}] {message}", flush=True)


def find_masnavi(root: Path) -> Path:
    for candidate in (root / "masnavi", root.parent / "masnavi"):
        if (candidate / "daftar1").is_dir() and (candidate / "neynameh.txt").is_file():
            return candidate
    raise FileNotFoundError("Could not locate the masnavi corpus folder")


def find_json(root: Path) -> Path:
    candidates = (
        root / "results" / JSON_NAME,
        root.parent / "neynameh-masnavi-analysis-main" / "results" / JSON_NAME,
        root.parent / JSON_NAME,
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"Could not locate {JSON_NAME}")


def read_utf8_no_bom(path: Path) -> tuple[str, bool]:
    raw = path.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    return raw.decode("utf-8"), has_bom


def normalize(text: str) -> tuple[str, bool]:
    """Strip diacritics, fold yeh/kaf, collapse whitespace, strip leading '*'.

    TAB becomes a normal space. Returns (normalized_text, had_leading_star).
    """
    text = text.replace("\t", " ")
    chars = []
    for ch in text:
        code = ord(ch)
        if 0x064B <= code <= 0x065F:
            continue
        if code == 0x0670:
            continue
        if 0x06D6 <= code <= 0x06ED:
            continue
        if 0x08D3 <= code <= 0x08FF:
            continue
        chars.append(TRANS.get(code, ch))
    value = re.sub(r"\s+", " ", "".join(chars)).strip()
    had_star = value.startswith("*")
    value = re.sub(r"\s+", " ", value.lstrip("*").strip()).strip()
    return value, had_star


def jaccard(a: str, b: str) -> float:
    ta, tb = set(a.split()), set(b.split())
    if not ta and not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def ngram_postings(entries: list[dict]) -> dict[str, list[int]]:
    postings: dict[str, list[int]] = defaultdict(list)
    for index, entry in enumerate(entries):
        text = entry["norm"]
        for pos in range(len(text) - NGRAM_N + 1):
            postings[text[pos:pos + NGRAM_N]].append(index)
    return postings


def build_shared_pairs(entries: list[dict]) -> Counter:
    postings = ngram_postings(entries)
    useful = {g: pl for g, pl in postings.items() if 2 <= len(pl) <= MAX_DF}
    log(f"n-gram postings built: {len(postings):,} distinct, "
        f"{len(useful):,} usable (df 2..{MAX_DF})")
    shared: Counter = Counter()
    for pl in useful.values():
        # A single text can contain the same n-gram several times; de-duplicate
        # the postings so no couplet is ever paired with itself.
        pl = sorted(set(pl))
        for left in range(len(pl)):
            a = pl[left]
            la = len(entries[a]["norm"])
            for right in range(left + 1, len(pl)):
                b = pl[right]
                lb = len(entries[b]["norm"])
                if min(la, lb) / max(la, lb) < LENGTH_GATE:
                    continue
                pair = (a, b) if a < b else (b, a)
                shared[pair] += 1
    log(f"candidate pairs with >= {MIN_SHARED} shared rare n-grams: "
        f"{sum(1 for value in shared.values() if value >= MIN_SHARED):,}")
    return shared


def score_pairs(entries: list[dict], shared: Counter) -> tuple[list[dict], list[dict]]:
    cross, internal = [], []
    wide_by_file: dict[str, list[dict]] = defaultdict(list)
    scored = 0
    for (a, b), count in shared.items():
        if count < MIN_SHARED:
            continue
        ea, eb = entries[a], entries[b]
        ratio = SequenceMatcher(None, ea["norm"], eb["norm"]).ratio()
        scored += 1
        record = {
            "a_file": ea["rel"], "a_line": ea["line"],
            "b_file": eb["rel"], "b_line": eb["line"],
            "similarity": round(ratio, 6),
            "shared_ngrams": count,
            "token_jaccard": round(jaccard(ea["norm"], eb["norm"]), 6),
            "a_text": ea["raw"], "b_text": eb["raw"],
        }
        if ea["rel"] == eb["rel"]:
            if ratio >= INTERNAL_WIDE_THRESHOLD:
                wide_by_file[ea["rel"]].append(record)
            if ratio >= INTERNAL_THRESHOLD:
                internal.append(record)
        elif ratio >= CROSS_THRESHOLD:
            cross.append(record)
    cross.sort(key=lambda item: (-item["similarity"], item["a_file"], item["a_line"]))
    internal.sort(key=lambda item: (-item["similarity"], item["a_file"], item["a_line"]))
    log(f"SequenceMatcher comparisons: {scored:,}; "
        f"cross pairs >= {CROSS_THRESHOLD}: {len(cross):,}; "
        f"internal pairs >= {INTERNAL_THRESHOLD}: {len(internal):,}")
    return cross, internal, dict(wide_by_file)


def md_table(headers: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(headers) + " |",
             "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        cells = [str(value).replace("|", "\\|").replace("\n", " ") for value in row]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def short(text: str, limit: int = 90) -> str:
    return text if len(text) <= limit else text[:limit] + "..."


def main() -> None:
    started = time.time()
    log("Starting corpus audit (read-only)")

    masnavi = find_masnavi(PROJECT_ROOT)
    json_path = find_json(PROJECT_ROOT)
    log(f"Corpus: {masnavi}")
    log(f"JSON:   {json_path}")

    entries: list[dict] = []
    file_meta: dict[str, dict] = {}
    inventory_rows: list[dict] = []

    for daftar in range(1, 7):
        folder = masnavi / f"daftar{daftar}"
        daftar_files = 0
        daftar_lines = 0
        daftar_couplets = 0
        daftar_bytes = 0
        for path in sorted(folder.glob("*.txt")):
            text, has_bom = read_utf8_no_bom(path)
            rel = f"daftar{daftar}/{path.name}"
            lines = text.splitlines()
            couplet_count = 0
            star_count = 0
            for line_no, raw in enumerate(lines, 1):
                value, had_star = normalize(raw)
                if had_star:
                    star_count += 1
                if "\t" in raw:
                    couplet_count += 1
                    entries.append({
                        "rel": rel, "line": line_no,
                        "couplet_index": couplet_count,
                        "raw": raw, "norm": value,
                        "star": had_star,
                    })
            file_meta[rel] = {
                "lines": len(lines), "couplets": couplet_count,
                "star_lines": star_count, "bom": has_bom,
                "size_bytes": path.stat().st_size,
            }
            daftar_files += 1
            daftar_lines += len(lines)
            daftar_couplets += couplet_count
            daftar_bytes += path.stat().st_size
        inventory_rows.append({
            "daftar": f"daftar{daftar}", "files": daftar_files,
            "lines": daftar_lines, "couplets": daftar_couplets,
            "size_bytes": daftar_bytes,
        })
        log(f"Loaded daftar{daftar}: {daftar_files} files, "
            f"{daftar_couplets} couplets")
    log(f"Loaded daftar corpus: {len(entries):,} couplets")

    ney_path = masnavi / "neynameh.txt"
    ney_text, ney_bom = read_utf8_no_bom(ney_path)
    ney_lines = ney_text.splitlines()
    ney_couplets = []
    for line_no, raw in enumerate(ney_lines, 1):
        value, had_star = normalize(raw)
        if "\t" in raw:
            ney_couplets.append(value)
            entries.append({
                "rel": "neynameh.txt", "line": line_no,
                "couplet_index": len(ney_couplets),
                "raw": raw, "norm": value, "star": had_star,
            })
    log(f"Loaded neynameh.txt: {len(ney_lines)} lines, {len(ney_couplets)} couplets")

    inventory_df = pd.DataFrame(inventory_rows)
    total_files = int(inventory_df["files"].sum())
    total_lines = int(inventory_df["lines"].sum())
    total_couplets = int(inventory_df["couplets"].sum())
    distinct_norm = len({entry["norm"] for entry in entries})
    inventory = {
        "per_daftar": inventory_rows,
        "daftar_files": total_files,
        "neynameh_files": 1,
        "loaded_text_files": total_files + 1,
        "daftar_lines": total_lines,
        "daftar_couplets": total_couplets,
        "neynameh_lines": len(ney_lines),
        "neynameh_couplets": len(ney_couplets),
        "total_couplets_loaded": total_couplets + len(ney_couplets),
        "distinct_normalized_couplet_texts": distinct_norm,
        "bom_files": sum(1 for meta in file_meta.values() if meta["bom"]) + int(ney_bom),
        "star_marked_couplets": sum(1 for entry in entries if entry["star"]),
    }
    log(f"Inventory: {total_files} daftar files, "
        f"{total_couplets + len(ney_couplets)} loaded couplets, "
        f"{distinct_norm:,} distinct normalized texts")

    first_poem = masnavi / "daftar1" / "1.txt"
    d1_text, _ = read_utf8_no_bom(first_poem)
    d1_lines = d1_text.splitlines()
    ney_slice_raw = ney_lines[1:19]
    d1_slice_raw = d1_lines[1:19]
    raw_equal = sum(1 for a, b in zip(ney_slice_raw, d1_slice_raw) if a == b)
    norm_equal = sum(1 for a, b in zip(ney_slice_raw, d1_slice_raw)
                     if normalize(a)[0] == normalize(b)[0])
    verification = {
        "description": "neynameh.txt lines 2-19 vs daftar1/1.txt lines 2-19",
        "couplets_compared": len(ney_slice_raw),
        "raw_exact_matches": raw_equal,
        "normalized_exact_matches": norm_equal,
        "exact_match": raw_equal == 18,
        "normalized_match": norm_equal == 18,
    }
    log(f"Verification: raw {raw_equal}/18, normalized {norm_equal}/18")

    # Exact duplicate scan.
    by_norm: dict[str, list[dict]] = defaultdict(list)
    for entry in entries:
        by_norm[entry["norm"]].append(entry)
    exact_texts = []
    for value, places in by_norm.items():
        distinct_files = {place["rel"] for place in places}
        if len(distinct_files) > 1:
            exact_texts.append({
                "normalized_text": value,
                "occurrences": len(places),
                "files": sorted(distinct_files),
                "locations": [f"{p['rel']}:{p['line']}" for p in places],
            })
    exact_texts.sort(key=lambda item: (-len(item["files"]), item["normalized_text"]))
    hashes: dict[str, list[str]] = defaultdict(list)
    for rel in file_meta:
        path = masnavi / rel.replace("/", "\\")
        hashes[hashlib.sha256(path.read_bytes()).hexdigest()].append(rel)
    duplicate_files = [sorted(paths) for paths in hashes.values() if len(paths) > 1]
    log(f"Exact duplicates: {len(exact_texts)} normalized texts across files; "
        f"{len(duplicate_files)} duplicate file groups")

    # Near-duplicate scan.
    log("Starting near-duplicate scan (n-gram candidates + SequenceMatcher)")
    shared = build_shared_pairs(entries)
    cross, internal, internal_wide = score_pairs(entries, shared)

    # JSON analysis.
    log("Loading retrieval JSON")
    data = json.loads(json_path.read_text(encoding="utf-8-sig"))
    records = []
    for query in data:
        for match in query["matches"]:
            records.append({
                "query_id": query["query_id"],
                "id": match["id"],
                "text": match.get("text", ""),
                "similarity": match.get("similarity"),
            })
    ids = sorted({record["id"] for record in records})
    id_to_queries: dict[str, set[str]] = defaultdict(set)
    for record in records:
        id_to_queries[record["id"]].add(record["query_id"])
    repeated_ids = {
        key: sorted(value) for key, value in id_to_queries.items() if len(value) > 1
    }
    log(f"JSON: {len(data)} queries, {len(records)} records, "
        f"{len(ids)} distinct IDs, {len(repeated_ids)} IDs in >1 query")

    # Locate each stored JSON text in the corpus and compute offsets.
    location_index: dict[str, list[dict]] = defaultdict(list)
    for entry in entries:
        location_index[entry["norm"]].append(entry)
    offsets = []
    for candidate_id in ids:
        match = re.fullmatch(r"daftar(\d+)_poem(\d+)_beyt(\d+)", candidate_id)
        if not match:
            offsets.append({"id": candidate_id, "error": "bad ID format"})
            continue
        daftar, poem_no, beyt_no = map(int, match.groups())
        claimed = f"daftar{daftar}/{poem_no}.txt"
        stored = next(rec["text"] for rec in records if rec["id"] == candidate_id)
        key, _ = normalize(stored)
        hits = location_index.get(key, [])
        in_file = [hit for hit in hits if hit["rel"] == claimed]
        if in_file:
            hit = in_file[0]
            method = "exact"
        elif hits:
            hit = hits[0]
            method = "exact-elsewhere"
        else:
            best = None
            for entry in entries:
                if entry["rel"] != claimed:
                    continue
                ratio = SequenceMatcher(None, key, entry["norm"]).ratio()
                if best is None or ratio > best[0]:
                    best = (ratio, entry)
            if best is None or best[0] < FUZZY_FALLBACK:
                offsets.append({"id": candidate_id, "error": "not located"})
                continue
            hit = best[1]
            method = f"fuzzy({best[0]:.3f})"
        offsets.append({
            "id": candidate_id,
            "claimed_file": claimed,
            "claimed_beyt": beyt_no,
            "actual_file": hit["rel"],
            "actual_line": hit["line"],
            "actual_couplet_number": hit["couplet_index"],
            "offset": hit["couplet_index"] - beyt_no,
            "method": method,
            "stored_text": stored,
            "corpus_text": hit["raw"],
        })
    non_zero = [item for item in offsets
                if "offset" in item and item["offset"] != 0]
    log(f"Offsets: {sum(1 for item in offsets if item.get('offset') == 0)} zero, "
        f"{len(non_zero)} non-zero")

    cluster_ids = {
        "daftar6_poem68_beyt014", "daftar6_poem68_beyt028",
        "daftar6_poem68_beyt029", "daftar6_poem68_beyt030",
        "daftar6_poem68_beyt031",
    }
    cluster_records = [rec for rec in records if rec["id"] in cluster_ids]
    log(f"daftar6/68 cluster records: {len(cluster_records)}")

    summary = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "paths": {
            "project_root": str(PROJECT_ROOT),
            "masnavi": str(masnavi),
            "json": str(json_path),
        },
        "parameters": {
            "ngram_n": NGRAM_N, "max_df": MAX_DF,
            "min_shared_ngrams": MIN_SHARED,
            "length_gate": LENGTH_GATE,
            "cross_threshold": CROSS_THRESHOLD,
            "internal_threshold": INTERNAL_THRESHOLD,
            "internal_wide_threshold": INTERNAL_WIDE_THRESHOLD,
        },
        "inventory": inventory,
        "verification": verification,
        "exact_duplicate_texts": exact_texts,
        "exact_duplicate_files": duplicate_files,
        "near_duplicates_cross_file": cross,
        "near_duplicates_internal": internal,
        "internal_wide_by_file": {
            key: len(value) for key, value in internal_wide.items()
        },
        "daftar6_68_internal_wide_count": len(
            internal_wide.get("daftar6/68.txt", [])
        ),
        "json_analysis": {
            "queries": len(data),
            "records": len(records),
            "distinct_ids": len(ids),
            "ids_in_more_than_one_query": repeated_ids,
            "non_self_records": len(records) - len(data),
        },
        "offsets": {
            "zero": sum(1 for item in offsets if item.get("offset") == 0),
            "non_zero": len(non_zero),
            "details": offsets,
        },
        "daftar6_68_cluster": {
            "record_count": len(cluster_records),
            "records": [
                {"id": rec["id"], "query_id": rec["query_id"],
                 "similarity": rec["similarity"], "text": rec["text"]}
                for rec in cluster_records
            ],
        },
    }

    # Structured output.
    summary_path = PROJECT_ROOT / "audit_summary.json"
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    log(f"Wrote {summary_path.name}")

    # Human-readable report.
    inv_table = md_table(
        ["Daftar", "Files", "Lines", "Couplets", "Bytes"],
        [[row["daftar"], row["files"], row["lines"], row["couplets"],
          row["size_bytes"]] for row in inventory_rows],
    )
    near_rows = [
        [f"{p['a_file']}:{p['a_line']}", f"{p['b_file']}:{p['b_line']}",
         f"{p['similarity']:.4f}", f"{p['token_jaccard']:.3f}"]
        for p in cross
    ]
    internal_rows = [
        [p["a_file"], p["a_line"], p["b_line"], f"{p['similarity']:.4f}"]
        for p in internal
    ]
    non_zero_rows = [
        [p["id"], p.get("claimed_file", ""), p.get("claimed_beyt", ""),
         p.get("actual_file", ""), p.get("actual_couplet_number", ""),
         p.get("offset", "")]
        for p in non_zero
    ]
    repeated_rows = [[key, ", ".join(value)] for key, value in repeated_ids.items()]
    cluster_rows = [
        [p["id"], p["query_id"], f"{p['similarity']:.6f}", short(p["text"], 70)]
        for p in cluster_records
    ]
    exact_file_rows = [", ".join(paths) for paths in duplicate_files]

    report = f"""# Corpus Audit Report

Generated: {summary['generated_at']}

## Scope

Read-only audit of the six daftar folders, `neynameh.txt`, and
`{json_path.name}`. Dependencies: standard library, pandas, numpy.
No external downloads.

## 1. Inventory

{inv_table}

- Daftar files: **{total_files}**
- Loaded text files (daftars + neynameh): **{inventory['loaded_text_files']}**
- Daftar lines: **{total_lines:,}**; neynameh lines: **{len(ney_lines)}**
- Daftar couplets: **{total_couplets:,}**; neynameh couplets: **{len(ney_couplets)}**
- Distinct normalized couplet texts: **{distinct_norm:,}**
- Files with BOM: **{inventory['bom_files']}**
- Star-marked couplets: **{inventory['star_marked_couplets']:,}**

## 2. Neynameh verification

- Raw exact matches: **{raw_equal}/18**
- Normalized exact matches: **{norm_equal}/18**
- Result: **{'EXACT MATCH' if verification['exact_match'] and verification['normalized_match'] else 'DIFFERENCES FOUND'}**

## 3. Exact duplicates

- Normalized couplet texts appearing in more than one file: **{len(exact_texts)}**
- Byte-identical file groups: **{len(duplicate_files)}**
{chr(10).join('- ' + row for row in exact_file_rows) if exact_file_rows else '- None'}

## 4. Near-duplicates across files (similarity >= {CROSS_THRESHOLD})

Count: **{len(cross)}**

{md_table(['A (file:line)', 'B (file:line)', 'Similarity', 'Jaccard'], near_rows) if near_rows else 'None'}

## 5. Per-file internal duplication

Internal pairs >= {INTERNAL_THRESHOLD}: **{len(internal)}**

{md_table(['File', 'Line A', 'Line B', 'Similarity'], internal_rows[:80]) if internal_rows else 'None'}

`daftar6/68.txt` internal pairs >= {INTERNAL_WIDE_THRESHOLD}:
**{summary['daftar6_68_internal_wide_count']}**

## 6. Retrieval JSON

- Queries: **{len(data)}**
- Records: **{len(records)}**
- Distinct candidate IDs: **{len(ids)}**
- IDs appearing in more than one query: **{len(repeated_ids)}**

{md_table(['ID', 'Queries'], repeated_rows) if repeated_rows else 'None'}

## 7. Index offsets

- Offset 0: **{summary['offsets']['zero']}**
- Non-zero: **{summary['offsets']['non_zero']}**

{md_table(['ID', 'Claimed file', 'Claimed beyt', 'Actual file', 'Actual couplet', 'Offset'], non_zero_rows) if non_zero_rows else 'None'}

## 8. daftar6/68 near-copy cluster

Records: **{len(cluster_records)}**

{md_table(['ID', 'Query', 'Similarity', 'Stored text'], cluster_rows) if cluster_rows else 'None'}

---

Generated by `audit_corpus.py`; see `audit_summary.json` for full structured data.
"""
    report_path = PROJECT_ROOT / "audit_report.md"
    report_path.write_text(report, encoding="utf-8")
    log(f"Wrote {report_path.name}")
    log(f"Done in {time.time() - started:.1f}s")


if __name__ == "__main__":
    main()
