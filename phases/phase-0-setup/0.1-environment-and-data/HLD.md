# HLD — High-Level Design
### Module 0.1: Environment & Data Setup

> **What is an HLD?** A "High-Level Design" is the big-picture map. It doesn't
> worry about tiny details — it shows the main pieces and how they connect. Like a
> subway map: it tells you which stops connect to which, not the exact street address
> of every station.

---

## 1. The project's folder layout

The whole project lives in one top folder called the **project root**. Inside it are
a handful of clearly-named folders, each with one job:

| Folder | Plain-English job |
|--------|-------------------|
| `data/` | All the raw typing files and the answer keys live here. The "ingredients." |
| `scripts/` | The Python programs that do the real work (turn typing into numbers, train models). The "recipes." |
| `results/` | Where finished outputs (scores, tables, charts) get saved. The "finished dishes." |
| `notebooks/` | Jupyter notebooks — interactive scratchpads for experimenting. The "kitchen counter where you try things." |
| `docs/` | The written explanations of the whole project (plain-English docs). The "cookbook." |
| `phases/` | Step-by-step documentation broken into phases and modules (you are reading a file inside here). The "chapter-by-chapter guide." |

---

## 2. How a run flows

The project is a pipeline — data goes in one end, and a score comes out the other.
Each stage takes what the previous one made and hands its result to the next:

```
   ┌──────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
   │  RAW DATA    │     │  FEATURES    │     │   MODELS     │     │   RESULTS    │
   │ (typing +    │ --> │ (typing      │ --> │ (programs    │ --> │ (scores,     │
   │  answer key) │     │  turned into │     │  that learn  │     │  tables,     │
   │              │     │  numbers)    │     │  patterns)   │     │  charts)     │
   └──────────────┘     └──────────────┘     └──────────────┘     └──────────────┘
        data/              scripts/              scripts/             results/
   (this module 0.1     (Phase 2)            (Phase 3)
    makes sure this
    end is ready)
```

- **Raw data** — the actual recordings of key presses and releases, plus a file
  that says who really has Parkinson's (the "answer key" / ground truth).
- **Features** — raw timing is messy, so scripts squeeze it into tidy summary numbers
  (e.g. "average hold time", "how much the two hands differ").
- **Models** — programs that study those numbers and learn to guess Parkinson's vs.
  healthy.
- **Results** — the final scores telling us how good the guessing is.

---

## 3. Where this module fits

**Module 0.1 is the very first stage** — the far-left box above. Its only job is to
make sure the software tools are installed and the raw data is sitting in the right
place, so that every later stage has something to work with. It does not turn typing
into numbers or train anything; it just gets the kitchen stocked and the oven warm.

## 4. The two datasets in play

| Dataset | Files | People | Used? |
|---------|-------|--------|-------|
| MIT neuroQWERTY **CS1PD** | 62 typing files | 31 subjects | ✅ Yes |
| MIT neuroQWERTY **CS2PD** | 54 typing files | 54 subjects | ✅ Yes |
| IKDD "healthy" | (present in `data/`) | — | ❌ No — timestamps are synthesized, would cause data leakage |
