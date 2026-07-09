# URL Loader — Without IPC vs With Pipe

## Run the examples

```bash
python before.py    # No IPC — child's result is lost
python after.py     # With Pipe — child sends data back to parent
```

## What to observe

**Before:** The child process fetches the URL and prints it. But the parent
process cannot access the data — it's gone when the child exits.

**After:** The child sends the HTML data through a `Pipe()` connection.
The parent receives it with `recv()`. Data successfully flows between
processes.

## Key takeaway

Processes don't share memory. Use `Pipe()` (or `Queue()`) when you need
to transfer data between processes. Only pickle-able objects can be sent.
