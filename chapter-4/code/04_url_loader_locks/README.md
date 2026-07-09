# URL Loader — Without Lock vs With Lock

## Run the examples

```bash
python before.py    # No Lock — file corruption likely
python after.py     # With Lock — clean sequential writes
```

## What to observe

**Before:** Multiple processes write to `combinedhtml.txt` simultaneously.
The file may contain interleaved/corrupted content like:
```
=== Content from http://www.w3c.org ===
=== Content from http://www.google.com ===
<htm<htaml>l...
```

**After:** The Lock ensures only one process writes at a time. `combinedhtml.txt`
contains clean, complete content from each URL in sequence.

## Key takeaway

Use `Lock` whenever multiple processes (or threads) access a shared resource
(file, database, printer). The `acquire()` / `release()` pattern serializes
access and prevents race conditions.
