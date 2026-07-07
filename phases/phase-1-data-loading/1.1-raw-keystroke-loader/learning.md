# Learning — Key Ideas in Plain English

Phase 1 · Module 1.1 · Data Loading

This page explains every technical word used in this module, with everyday
analogies. No prior knowledge needed.

---

## Keystroke

A **keystroke** is one single press of one key on the keyboard. When you type
the word "cat", that's three keystrokes: `c`, `a`, `t`. Our whole project is
built from measuring thousands of these tiny events.

---

## Press timestamp and Release timestamp

Every keystroke has two moments in time:

- **Press timestamp** — the instant your finger pushes the key *down*.
- **Release timestamp** — the instant your finger lifts the key back *up*.

Think of a stopwatch that notes the exact second something happens. A
"timestamp" is just that noted time. In our files, times are measured in
**seconds** from the start of the typing session.

*Analogy:* it's like a stamp clock at a parking garage — one stamp when you
drive in (press), one stamp when you drive out (release).

---

## Hold time  (= release − press)

**Hold time** is how long the key was held down:

```
hold time = release timestamp − press timestamp
```

*Example:* press at 1.8314 s, release at 1.9508 s → hold = 0.1194 s (about a
tenth of a second — a normal quick tap).

*Analogy:* how long you kept the doorbell button pushed in. Parkinson's can make
these hold times longer or more uneven, which is one of the clues we look for.

---

## Flight time

**Flight time** is the gap *between* keystrokes — the time your finger spends
"flying" through the air from one key to the next. It is measured as the
difference between one key's press time and the *next* key's press time.

```
flight time = press time of next key − press time of this key
```

*Analogy:* hold time is how long you push each doorbell; flight time is how long
you spend walking to the next doorbell. Both rhythms can change with Parkinson's.

---

## Why we throw away 5-second holds

If a row says a key was held for 5 seconds or more, it's almost certainly *not*
real typing — the person paused to think, answered the phone, or walked away
with a finger resting on the key. Real letter taps last a fraction of a second.

If we kept these giant holds, they would **poison the averages**: one 5-second
value can drag the "typical" hold time way up and hide the real pattern. So we
drop any hold that is 0 seconds or less (impossible) or 5 seconds or more (not
typing).

---

## Why we filter out Shift, Ctrl, Alt, and Backspace

These are **not rhythm keys** — they don't reflect the smooth finger movements
we care about:

- **Shift / Ctrl / Alt** are "modifier" keys. You often hold them down a long,
  irregular time while reaching for another key, so their timing is noisy and
  unrelated to typing rhythm.
- **Backspace** means the person made a mistake and is correcting it — again,
  not a normal flowing keystroke.

Removing them leaves only the ordinary letter/character taps, so the timing
patterns we measure truly reflect **motor control** (how the brain and muscles
coordinate movement), which is what Parkinson's affects.

---

## What a NumPy array is

A **NumPy array** is a special kind of list built for numbers. NumPy is a
popular Python library (a toolbox of ready-made code) for doing math fast.

*Analogy:* a normal Python list is like a shopping bag — it can hold anything and
you take items out one at a time. A NumPy array is like a **calculator's memory
row**: all the items are numbers, lined up neatly, and you can do math on *all of
them at once* ("multiply every hold time by 1000") in a single step.

We use NumPy arrays because we do arithmetic on thousands of keystrokes at once,
and doing it one-by-one in a plain list would be slow and clumsy.

---

## Quick glossary

| Term | One-line meaning |
|---|---|
| CSV | a text file that acts like a spreadsheet, columns split by commas |
| Keystroke | one press of one key |
| Press timestamp | when the key went down (seconds) |
| Release timestamp | when the key came up (seconds) |
| Hold time | release − press; how long a key was held |
| Flight time | gap between consecutive key presses |
| Array | an ordered list of values |
| NumPy | a Python toolbox for fast number math |
| Filter | remove rows we don't want |
| Motor control | how the body coordinates movement (affected by Parkinson's) |
