# HLD — High-Level Design

**Module:** Enhanced Feature Engineering (`scripts/enhanced_features.py`)

---

## What is this document?

An **HLD (High-Level Design)** is the "big picture map." It shows the main pieces
and how information flows between them, without getting lost in the tiny details.
Think of it as the map of a theme park showing the main areas — not the wiring
diagram of every ride. (The wiring diagram is the DLD, the next document.)

---

## 1. The idea in one sentence

Take the **raw typing recordings**, squeeze **18 new numbers** out of each one,
and **glue** those numbers onto the table of features we already had — matching
them up by the file each came from.

---

## 2. The flow (ASCII diagram)

```
                                                +--------------------------+
   RAW typing files                             |  extract_new_features()  |
   (one .csv per person,   ------------------>  |  computes 18 new numbers |
    keys + timing)                              |  for ONE raw file        |
                                                +------------+-------------+
                                                             |
                                                             | (one row of new
                                                             |  features, tagged
                                                             |  with "filename")
                                                             v
   existing feature table                         +---------------------+
   cs1_features.csv        ------------------->    |  MERGE on "filename"|
   (old features + label)                          |  (line up by file)  |
                                                    +----------+----------+
                                                               |
                                                               v
                                              +-------------------------------+
                                              |   ENHANCED CSV                |
                                              |   old features                |
                                              |   + 18 new features           |
                                              |   + label (0 = healthy,       |
                                              |            1 = Parkinson's)   |
                                              +-------------------------------+
```

---

## 3. Walking through the diagram

1. **Raw files in.** Each person has one raw recording file. It lists every key
   they pressed and exactly when they pressed and released it.
2. **`extract_new_features()`** looks at a single raw file and produces one row of
   18 new numbers. Every row is stamped with the `filename` it came from — this
   stamp is the ID we use to match things up later.
3. **The existing feature table** (`cs1_features.csv`) already holds the old,
   good features plus the correct label for each file. We are **not** rebuilding
   it — we keep it.
4. **Merge on `filename`.** We line up the two tables by their shared `filename`
   column — like matching two class rosters by student ID so each student's rows
   sit side by side. Nothing old is lost; 18 columns are simply added on the
   right.
5. **Enhanced CSV out.** The result is saved. Old features + 18 new features +
   label, all in one table, ready for the model.

This whole flow runs **twice** — once for the CS1 dataset and once for the CS2
dataset — producing `cs1_enhanced_features.csv` (62 rows) and
`cs2_enhanced_features.csv` (54 rows). Each has 38 columns.
