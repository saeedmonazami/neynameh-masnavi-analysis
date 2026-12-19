# Corpus Audit Report

Generated: 2026-12-19T14:02:01

## Scope

Read-only audit of the six daftar folders, `neynameh.txt`, and
`neynameh_vs_masnavi_similarity.json`. Dependencies: standard library, pandas, numpy.
No external downloads.

## 1. Inventory

| Daftar | Files | Lines | Couplets | Bytes |
|---|---|---|---|---|
| daftar1 | 182 | 4906 | 4535 | 466447 |
| daftar2 | 121 | 4393 | 4152 | 416385 |
| daftar3 | 235 | 5715 | 5246 | 544893 |
| daftar4 | 155 | 4353 | 4044 | 430251 |
| daftar5 | 187 | 4926 | 4549 | 510008 |
| daftar6 | 145 | 5659 | 5353 | 561083 |

- Daftar files: **1025**
- Loaded text files (daftars + neynameh): **1026**
- Daftar lines: **29,952**; neynameh lines: **19**
- Daftar couplets: **27,879**; neynameh couplets: **18**
- Distinct normalized couplet texts: **27,835**
- Files with BOM: **0**
- Star-marked couplets: **2,007**

## 2. Neynameh verification

- Raw exact matches: **18/18**
- Normalized exact matches: **18/18**
- Result: **EXACT MATCH**

## 3. Exact duplicates

- Normalized couplet texts appearing in more than one file: **60**
- Byte-identical file groups: **1**
- daftar3/235.txt, daftar4/155.txt

## 4. Near-duplicates across files (similarity >= 0.9)

Count: **99**

| A (file:line) | B (file:line) | Similarity | Jaccard |
|---|---|---|---|
| daftar1/1.txt:2 | neynameh.txt:2 | 1.0000 | 1.000 |
| daftar1/1.txt:3 | neynameh.txt:3 | 1.0000 | 1.000 |
| daftar1/1.txt:4 | neynameh.txt:4 | 1.0000 | 1.000 |
| daftar1/1.txt:5 | neynameh.txt:5 | 1.0000 | 1.000 |
| daftar1/1.txt:6 | neynameh.txt:6 | 1.0000 | 1.000 |
| daftar1/1.txt:7 | neynameh.txt:7 | 1.0000 | 1.000 |
| daftar1/1.txt:8 | neynameh.txt:8 | 1.0000 | 1.000 |
| daftar1/1.txt:9 | neynameh.txt:9 | 1.0000 | 1.000 |
| daftar1/1.txt:10 | neynameh.txt:10 | 1.0000 | 1.000 |
| daftar1/1.txt:11 | neynameh.txt:11 | 1.0000 | 1.000 |
| daftar1/1.txt:12 | neynameh.txt:12 | 1.0000 | 1.000 |
| daftar1/1.txt:13 | neynameh.txt:13 | 1.0000 | 1.000 |
| daftar1/1.txt:14 | neynameh.txt:14 | 1.0000 | 1.000 |
| daftar1/1.txt:15 | daftar6/68.txt:29 | 1.0000 | 1.000 |
| daftar1/1.txt:15 | neynameh.txt:15 | 1.0000 | 1.000 |
| daftar1/1.txt:16 | neynameh.txt:16 | 1.0000 | 1.000 |
| daftar1/1.txt:17 | neynameh.txt:17 | 1.0000 | 1.000 |
| daftar1/1.txt:18 | daftar6/68.txt:32 | 1.0000 | 1.000 |
| daftar1/1.txt:18 | neynameh.txt:18 | 1.0000 | 1.000 |
| daftar1/1.txt:19 | neynameh.txt:19 | 1.0000 | 1.000 |
| daftar1/1.txt:25 | daftar1/94.txt:53 | 1.0000 | 1.000 |
| daftar1/11.txt:85 | daftar1/118.txt:10 | 1.0000 | 1.000 |
| daftar2/10.txt:8 | daftar6/45.txt:45 | 1.0000 | 1.000 |
| daftar3/119.txt:20 | daftar6/35.txt:32 | 1.0000 | 1.000 |
| daftar3/235.txt:2 | daftar4/155.txt:2 | 1.0000 | 1.000 |
| daftar3/235.txt:3 | daftar4/155.txt:3 | 1.0000 | 1.000 |
| daftar3/235.txt:4 | daftar4/155.txt:4 | 1.0000 | 1.000 |
| daftar3/235.txt:5 | daftar4/155.txt:5 | 1.0000 | 1.000 |
| daftar3/235.txt:6 | daftar4/155.txt:6 | 1.0000 | 1.000 |
| daftar3/235.txt:7 | daftar4/155.txt:7 | 1.0000 | 1.000 |
| daftar3/235.txt:8 | daftar4/155.txt:8 | 1.0000 | 1.000 |
| daftar3/235.txt:9 | daftar4/155.txt:9 | 1.0000 | 1.000 |
| daftar3/235.txt:10 | daftar4/155.txt:10 | 1.0000 | 1.000 |
| daftar3/235.txt:11 | daftar4/155.txt:11 | 1.0000 | 1.000 |
| daftar3/235.txt:12 | daftar4/155.txt:12 | 1.0000 | 1.000 |
| daftar3/235.txt:13 | daftar4/155.txt:13 | 1.0000 | 1.000 |
| daftar3/235.txt:14 | daftar4/155.txt:14 | 1.0000 | 1.000 |
| daftar3/235.txt:15 | daftar4/155.txt:15 | 1.0000 | 1.000 |
| daftar3/235.txt:16 | daftar4/155.txt:16 | 1.0000 | 1.000 |
| daftar3/235.txt:17 | daftar4/155.txt:17 | 1.0000 | 1.000 |
| daftar3/235.txt:18 | daftar4/155.txt:18 | 1.0000 | 1.000 |
| daftar3/235.txt:19 | daftar4/155.txt:19 | 1.0000 | 1.000 |
| daftar3/235.txt:20 | daftar4/155.txt:20 | 1.0000 | 1.000 |
| daftar3/235.txt:21 | daftar4/155.txt:21 | 1.0000 | 1.000 |
| daftar3/235.txt:22 | daftar4/155.txt:22 | 1.0000 | 1.000 |
| daftar3/235.txt:23 | daftar4/155.txt:23 | 1.0000 | 1.000 |
| daftar3/235.txt:24 | daftar4/155.txt:24 | 1.0000 | 1.000 |
| daftar3/235.txt:25 | daftar4/155.txt:25 | 1.0000 | 1.000 |
| daftar3/235.txt:26 | daftar4/155.txt:26 | 1.0000 | 1.000 |
| daftar3/235.txt:27 | daftar4/155.txt:27 | 1.0000 | 1.000 |
| daftar3/235.txt:28 | daftar4/155.txt:28 | 1.0000 | 1.000 |
| daftar3/235.txt:29 | daftar4/155.txt:29 | 1.0000 | 1.000 |
| daftar3/235.txt:30 | daftar4/155.txt:30 | 1.0000 | 1.000 |
| daftar3/235.txt:31 | daftar4/155.txt:31 | 1.0000 | 1.000 |
| daftar3/235.txt:32 | daftar4/155.txt:32 | 1.0000 | 1.000 |
| daftar3/235.txt:33 | daftar4/155.txt:33 | 1.0000 | 1.000 |
| daftar3/235.txt:34 | daftar4/155.txt:34 | 1.0000 | 1.000 |
| daftar3/235.txt:35 | daftar4/155.txt:35 | 1.0000 | 1.000 |
| daftar3/235.txt:36 | daftar4/155.txt:36 | 1.0000 | 1.000 |
| daftar3/235.txt:37 | daftar4/155.txt:37 | 1.0000 | 1.000 |
| daftar5/50.txt:8 | daftar6/84.txt:92 | 1.0000 | 1.000 |
| daftar6/140.txt:19 | daftar6/141.txt:18 | 1.0000 | 1.000 |
| daftar6/68.txt:29 | neynameh.txt:15 | 1.0000 | 1.000 |
| daftar6/68.txt:32 | neynameh.txt:18 | 1.0000 | 1.000 |
| daftar1/6.txt:16 | daftar5/187.txt:48 | 0.9910 | 0.857 |
| daftar2/1.txt:84 | daftar4/65.txt:45 | 0.9908 | 0.929 |
| daftar1/124.txt:22 | daftar5/185.txt:31 | 0.9905 | 0.786 |
| daftar2/45.txt:9 | daftar3/156.txt:5 | 0.9903 | 0.800 |
| daftar6/1.txt:16 | daftar6/71.txt:21 | 0.9903 | 0.800 |
| daftar1/177.txt:12 | daftar1/99.txt:5 | 0.9901 | 0.833 |
| daftar2/45.txt:12 | daftar3/156.txt:14 | 0.9899 | 0.818 |
| daftar1/1.txt:26 | daftar1/94.txt:54 | 0.9833 | 0.800 |
| daftar1/57.txt:17 | daftar4/35.txt:6 | 0.9821 | 0.733 |
| daftar1/81.txt:17 | daftar2/45.txt:16 | 0.9811 | 0.786 |
| daftar2/45.txt:10 | daftar3/156.txt:6 | 0.9811 | 0.889 |
| daftar2/45.txt:20 | daftar5/109.txt:19 | 0.9811 | 0.857 |
| daftar6/144.txt:18 | daftar6/145.txt:6 | 0.9811 | 0.714 |
| daftar1/178.txt:5 | daftar2/31.txt:14 | 0.9808 | 0.769 |
| daftar2/45.txt:11 | daftar3/156.txt:7 | 0.9808 | 0.800 |
| daftar3/197.txt:3 | daftar5/81.txt:19 | 0.9800 | 0.636 |
| daftar4/141.txt:15 | daftar4/56.txt:44 | 0.9796 | 0.643 |
| daftar1/57.txt:18 | daftar4/35.txt:7 | 0.9655 | 0.643 |
| daftar1/160.txt:17 | daftar2/30.txt:37 | 0.9608 | 0.462 |
| daftar2/10.txt:61 | daftar5/5.txt:18 | 0.9608 | 0.900 |
| daftar2/6.txt:8 | daftar6/1.txt:118 | 0.9580 | 0.800 |
| daftar5/107.txt:2 | daftar6/35.txt:31 | 0.9485 | 0.769 |
| daftar1/56.txt:6 | daftar1/92.txt:33 | 0.9423 | 0.615 |
| daftar1/23.txt:23 | daftar1/6.txt:36 | 0.9381 | 0.714 |
| daftar1/1.txt:16 | daftar6/68.txt:30 | 0.9320 | 0.643 |
| daftar2/21.txt:40 | daftar6/83.txt:23 | 0.9320 | 0.643 |
| daftar6/68.txt:30 | neynameh.txt:16 | 0.9320 | 0.643 |
| daftar2/21.txt:65 | daftar3/1.txt:34 | 0.9259 | 0.647 |
| daftar1/2.txt:22 | daftar5/71.txt:29 | 0.9245 | 0.667 |
| daftar1/1.txt:27 | daftar1/138.txt:16 | 0.9231 | 0.667 |
| daftar2/68.txt:19 | daftar4/107.txt:10 | 0.9200 | 0.643 |
| daftar1/1.txt:20 | daftar6/68.txt:33 | 0.9109 | 0.533 |
| daftar1/1.txt:17 | daftar6/68.txt:31 | 0.9106 | 0.500 |
| daftar6/68.txt:31 | neynameh.txt:17 | 0.9106 | 0.500 |
| daftar1/1.txt:41 | daftar1/32.txt:14 | 0.9016 | 0.529 |

## 5. Per-file internal duplication

Internal pairs >= 0.9: **3**

| File | Line A | Line B | Similarity |
|---|---|---|---|
| daftar1/6.txt | 50 | 53 | 0.9821 |
| daftar1/6.txt | 51 | 54 | 0.9600 |
| daftar3/41.txt | 21 | 40 | 0.9455 |

`daftar6/68.txt` internal pairs >= 0.85:
**0**

## 6. Retrieval JSON

- Queries: **18**
- Records: **180**
- Distinct candidate IDs: **175**
- IDs appearing in more than one query: **5**

| ID | Queries |
|---|---|
| daftar4_poem71_beyt008 | neynameh_beyt001, neynameh_beyt013 |
| daftar4_poem84_beyt032 | neynameh_beyt007, neynameh_beyt018 |
| daftar2_poem30_beyt061 | neynameh_beyt009, neynameh_beyt016 |
| daftar4_poem5_beyt011 | neynameh_beyt010, neynameh_beyt017 |
| daftar1_poem160_beyt013 | neynameh_beyt010, neynameh_beyt017 |

## 7. Index offsets

- Offset 0: **174**
- Non-zero: **1**

| ID | Claimed file | Claimed beyt | Actual file | Actual couplet | Offset |
|---|---|---|---|---|---|
| daftar1_poem94_beyt036 | daftar1/94.txt | 36 | daftar1/94.txt | 34 | -2 |

## 8. daftar6/68 near-copy cluster

Records: **5**

| ID | Query | Similarity | Stored text |
|---|---|---|---|
| daftar6_poem68_beyt014 | neynameh_beyt012 | 0.697611 | سوی او نی هاتف و نی پیک بود گوش ِ امیدش پُر از لبیک بود |
| daftar6_poem68_beyt028 | neynameh_beyt014 | 0.988335 | دو دهان داریم گویا همچو نی یک دهان پنهانست در لبهای وی |
| daftar6_poem68_beyt029 | neynameh_beyt015 | 0.906871 | یک دهان نالان شده سوی سما های و هوئی در فکنده در هوا |
| daftar6_poem68_beyt030 | neynameh_beyt016 | 0.890942 | لیک داند هر که او را منظر است که فغان این سری هم ز ان سر است |
| daftar6_poem68_beyt031 | neynameh_beyt017 | 0.978989 | دمدمۀ این نای از دمهای اوست های و هوی روح از هیهای اوست |

---

Generated by `audit_corpus.py`; see `audit_summary.json` for full structured data.
