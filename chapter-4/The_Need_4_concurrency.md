# The Need for Concurrency

## Overview

Concurrency allows a program to make progress on multiple tasks at the same time. In
simple applications, sequential programming (one step after another) is perfectly adequate.
But as applications grow in complexity, the ability to run tasks concurrently becomes
essential for performance, responsiveness, and user satisfaction.

Concurrency does not necessarily mean *parallelism* (executing on multiple CPU cores at
the exact same instant). It means *interleaving* tasks so that while one task is waiting
(e.g., for I/O, a database query, or a file read), another task can make progress. This
distinction is crucial in Python due to the Global Interpreter Lock (GIL).

---

## Sequential Programming — The Baseline

In sequential programming, tasks are executed one after the other. If task A takes 10 seconds
and task B takes 5 seconds, the total time is always 15 seconds. The program cannot start
task B until task A finishes completely.

```python
import time

def process_image(image_id: int) -> None:
    """Simulate a CPU-intensive image processing task."""
    print(f"[{time.strftime('%H:%M:%S')}] Processing image {image_id}...")
    time.sleep(3)  # Simulate work
    print(f"[{time.strftime('%H:%M:%S')}] Image {image_id} processed.")

def save_bug_report(report_id: int) -> None:
    """Simulate saving a bug report to the database."""
    print(f"[{time.strftime('%H:%M:%S')}] Saving bug report {report_id}...")
    time.sleep(1)
    print(f"[{time.strftime('%H:%M:%S')}] Bug report {report_id} saved.")

def submit_bug_sequential() -> None:
    """Submit a bug with an image attachment — sequential version."""
    print("=== Sequential Bug Submission ===")
    save_bug_report(1)
    process_image(1)
    print(f"[{time.strftime('%H:%M:%S')}] Done — total ~4 seconds\n")

submit_bug_sequential()
```

**Output:**
```
=== Sequential Bug Submission ===
[10:00:00] Saving bug report 1...
[10:00:01] Bug report 1 saved.
[10:00:01] Processing image 1...
[10:00:04] Image 1 processed.
[10:00:04] Done — total ~4 seconds
```

The user waits 3 extra seconds for the image processing to finish before the bug report is
fully submitted. At scale (many users, large images), this delay becomes unacceptable.

---

## Concurrency — The Better Way

With concurrency, independent tasks can run in parallel. The bug report save and the image
processing do not depend on each other, so they can be overlapped.

```python
import threading
import time

def process_image_concurrent(image_id: int) -> None:
    """Simulate image processing in a background thread."""
    print(f"[{time.strftime('%H:%M:%S')}] [BACKGROUND] Processing image {image_id}...")
    time.sleep(3)
    print(f"[{time.strftime('%H:%M:%S')}] [BACKGROUND] Image {image_id} processed.")

def submit_bug_concurrent() -> None:
    """Submit a bug with image processing offloaded to a background thread."""
    print("=== Concurrent Bug Submission ===")

    bg_thread = threading.Thread(target=process_image_concurrent, args=(1,), daemon=True)
    bg_thread.start()

    # Main thread continues immediately
    save_bug_report(1)

    # Optionally wait for background work
    bg_thread.join()
    print(f"[{time.strftime('%H:%M:%S')}] Done — total ~3 seconds\n")

submit_bug_concurrent()
```

**Output:**
```
=== Concurrent Bug Submission ===
[10:00:00] [BACKGROUND] Processing image 1...
[10:00:00] Saving bug report 1...
[10:00:01] Bug report 1 saved.
[10:00:03] [BACKGROUND] Image 1 processed.
[10:00:03] Done — total ~3 seconds
```

The bug report is saved in ~1 second (not 4). The image processing finishes in the
background. The user sees the confirmation almost immediately.

---

## Real-World Case: GUI Freezing (Photo Gallery & Windows "Not Responding")

### The Problem

When a GUI application performs a long-running task on the **main thread**, the event
loop cannot process user input (clicks, scrolls, key presses). The OS detects that the
application is not processing messages and marks it as **"Not Responding"**.

This is exactly what happens when a photo gallery loads thumbnails on the main thread.

### Simulated Example

```python
import tkinter as tk
import time

def load_thumbnails_blocking() -> None:
    """Simulate loading many thumbnails — blocks the GUI."""
    for i in range(10):
        time.sleep(1)  # Simulate filesystem read
        label.config(text=f"Loading thumbnail {i+1}/10...")
        root.update_idletasks()  # This still won't help fully
    label.config(text="Done loading!")

root = tk.Tk()
root.title("Bad Gallery — No Concurrency")
root.geometry("400x200")

label = tk.Label(root, text="Press 'Load' to freeze the UI")
label.pack(pady=20)

button = tk.Button(root, text="Load Thumbnails", command=load_thumbnails_blocking)
button.pack(pady=10)

# root.mainloop()  # Uncomment to run — you'll see the UI freeze
```

**Result:** The window becomes unresponsive for 10 seconds. On Windows, the title bar
shows "(Not Responding)". The user cannot close, resize, or interact with the window.

### The Fix (Concurrent Loading)

```python
import tkinter as tk
import threading
import time

def load_thumbnails_background() -> None:
    """Load thumbnails in a background thread — GUI stays responsive."""
    def worker():
        for i in range(10):
            time.sleep(1)
            # Schedule UI update back on the main thread
            root.after(0, lambda i=i: label.config(text=f"Loading thumbnail {i+1}/10..."))
        root.after(0, lambda: label.config(text="Done loading!"))

    threading.Thread(target=worker, daemon=True).start()

root = tk.Tk()
root.title("Good Gallery — With Concurrency")
root.geometry("400x200")

label = tk.Label(root, text="Press 'Load' to start loading")
label.pack(pady=20)

button = tk.Button(root, text="Load Thumbnails", command=load_thumbnails_background)
button.pack(pady=10)

# root.mainloop()  # Uncomment to run — UI stays responsive
```

**Result:** The window stays responsive throughout. The label updates as each thumbnail
loads. The user can resize, close, or interact with the app at any time.

---

## Real-World Case: Instagram's Image Processing Pipeline

### The Problem

Instagram (and similar platforms like Facebook, Twitter) receives millions of image uploads
per day. Users upload photos from their phones — these photos can be extremely high
resolution (12 MP, 24 MP, or more). Processing every image synchronously would:

1. Make the upload endpoint hang for seconds or minutes per request
2. Require massive server resources to handle concurrent uploads
3. Create terrible user experience — users waiting for "Processing..." spinners

### The Solution: Background Job Queues

Instagram uses an **asynchronous image processing pipeline** (similar to what the textbook
describes with background threads/processing queues):

```
User uploads image → API validates the image → Job queued in Redis/RabbitMQ
                                                      ↓
                                              Worker picks up job
                                                      ↓
                                              Resize to multiple resolutions
                                                      ↓
                                              Store processed versions in CDN
                                                      ↓
                                              Mark upload as complete
```

The user gets an **immediate "Upload successful" response**. The processing happens
in the background, often on separate worker machines.

```python
# Simplified simulation of Instagram's pattern

import time
import threading
from queue import Queue
from dataclasses import dataclass
from typing import List

@dataclass
class UploadJob:
    user_id: int
    image_path: str
    upload_id: str

class ImageProcessingPipeline:
    def __init__(self):
        self.queue: Queue = Queue()
        # Start worker threads
        for _ in range(3):
            worker = threading.Thread(target=self._worker_loop, daemon=True)
            worker.start()

    def _worker_loop(self) -> None:
        """Background worker: picks jobs and processes images."""
        while True:
            job: UploadJob = self.queue.get()
            self._resize_image(job)
            self._generate_thumbnails(job)
            self._store_in_cdn(job)
            print(f"[DONE] Upload {job.upload_id} fully processed")
            self.queue.task_done()

    def _resize_image(self, job: UploadJob) -> None:
        print(f"[WORKER] Resizing {job.image_path} for user {job.user_id}...")
        time.sleep(2)

    def _generate_thumbnails(self, job: UploadJob) -> None:
        print(f"[WORKER] Generating thumbnails for {job.image_path}...")
        time.sleep(1.5)

    def _store_in_cdn(self, job: UploadJob) -> None:
        print(f"[WORKER] Storing processed images in CDN...")
        time.sleep(1)

    def submit_upload(self, user_id: int, image_path: str) -> str:
        """API endpoint — returns immediately after queuing."""
        upload_id = f"upload_{user_id}_{int(time.time())}"
        print(f"[API] Upload {upload_id} accepted — queuing for processing")
        self.queue.put(UploadJob(user_id, image_path, upload_id))
        return upload_id

# Simulate usage
pipeline = ImageProcessingPipeline()

# User uploads — gets immediate response
upload_id = pipeline.submit_upload(42, "IMG_2024.jpg")
print(f"[API] Returned to user: {upload_id}")

time.sleep(0.5)  # User does other things

upload_id2 = pipeline.submit_upload(42, "IMG_2025.jpg")
print(f"[API] Returned to user: {upload_id2}")

# Let background processing complete
time.sleep(6)
```

**Output:**
```
[API] Upload upload_42_1700000000 accepted — queuing for processing
[API] Returned to user: upload_42_1700000000
[WORKER] Resizing IMG_2024.jpg for user 42...
[API] Upload upload_42_1700000001 accepted — queuing for processing
[API] Returned to user: upload_42_1700000001
[WORKER] Generating thumbnails for IMG_2024.jpg...
[WORKER] Resizing IMG_2025.jpg for user 42...
[DONE] Upload upload_42_1700000000 fully processed
[WORKER] Generating thumbnails for IMG_2025.jpg...
[WORKER] Storing processed images in CDN...
[DONE] Upload upload_42_1700000001 fully processed
[WORKER] Storing processed images in CDN...
```

The user sees **instant success** for each upload. Workers process images asynchronously.

---

## Real-World Case: Twitter Account Deletion

### The Problem

When a user deletes their Twitter account, a massive amount of work must happen:

- Remove the user's profile and settings
- Delete or anonymize tweets (by law & privacy requirements)
- Remove followers/following relationships
- Remove likes, retweets, replies
- Revoke API tokens
- Notify third-party services
- Purge cached data from CDNs
- Send confirmation email

Doing all of this synchronously would make the "Delete Account" button take minutes.

### The Solution

Twitter (and most large platforms) uses a **deferred deletion pattern**:

1. Mark the account as **"deletion pending"** in the database (instant)
2. Show the user a confirmation: *"Your account will be deleted within 30 days"*
3. Enqueue a background job to perform the actual deletion
4. Worker processes the job asynchronously

```python
import time
import threading
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional

class AccountStatus(Enum):
    ACTIVE = "active"
    PENDING_DELETION = "pending_deletion"
    DELETED = "deleted"

@dataclass
class User:
    user_id: int
    username: str
    status: AccountStatus = AccountStatus.ACTIVE
    deletion_job: Optional[str] = None

class AccountDeletionService:
    def __init__(self):
        self._pending_deletions: list[User] = []
        self._lock = threading.Lock()
        self._start_worker()

    def _start_worker(self) -> None:
        worker = threading.Thread(target=self._deletion_worker, daemon=True)
        worker.start()

    def _deletion_worker(self) -> None:
        """Background worker that processes deletions."""
        while True:
            time.sleep(2)  # Check every 2 seconds for pending deletions
            with self._lock:
                if not self._pending_deletions:
                    continue
                user = self._pending_deletions.pop(0)
            self._perform_full_deletion(user)

    def _perform_full_deletion(self, user: User) -> None:
        """The heavy deletion work — runs in background."""
        print(f"[WORKER] Starting full deletion for {user.username}...")
        time.sleep(1)  # Remove tweets
        print(f"[WORKER]   Removed tweets for {user.username}")
        time.sleep(0.5) # Remove relationships
        print(f"[WORKER]   Removed follower relationships")
        time.sleep(0.5) # Revoke tokens
        print(f"[WORKER]   Revoked API tokens")
        time.sleep(0.5) # Purge cache
        print(f"[WORKER]   Purged CDN cache")
        time.sleep(0.5) # Send email
        print(f"[WORKER]   Sent deletion confirmation email")
        user.status = AccountStatus.DELETED
        print(f"[WORKER] {user.username} fully deleted.")

    def request_deletion(self, user: User) -> str:
        """API call — returns immediately."""
        user.status = AccountStatus.PENDING_DELETION
        with self._lock:
            self._pending_deletions.append(user)
        print(f"[API] Deletion requested for {user.username} — will be processed shortly")
        return f"Account {user.username} will be deleted within 30 days."

# Simulate
service = AccountDeletionService()
user = User(user_id=1, username="@john_doe")

# User clicks "Delete Account" — instant response
result = service.request_deletion(user)
print(f"[API] Response: {result}")
print(f"[API] User sees confirmation immediately, status: {user.status.value}")

time.sleep(1)
print(f"[USER] Can still use app during background deletion...")

time.sleep(4)  # Worker completes
print(f"[API] Final status: {user.status.value}")
```

**Output:**
```
[API] Deletion requested for @john_doe — will be processed shortly
[API] Response: Account @john_doe will be deleted within 30 days.
[API] User sees confirmation immediately, status: pending_deletion
[USER] Can still use app during background deletion...
[WORKER] Starting full deletion for @john_doe...
[WORKER]   Removed tweets for @john_doe
[WORKER]   Removed follower relationships
[WORKER]   Revoked API tokens
[WORKER]   Purged CDN cache
[WORKER]   Sent deletion confirmation email
[WORKER] @john_doe fully deleted.
[API] Final status: deleted
```

---

## When to Use Concurrency — Decision Guide

| Scenario | Sequential? | Concurrent? | Why |
|---|---|---|---|
| Bug report with image upload | No | Yes | Image processing is independent of saving the report |
| User registration → send activation email | No | Yes | Email sending is I/O-bound and independent |
| Photo gallery loading thumbnails | No | Yes | Background loading keeps GUI responsive |
| Simple form submission (no side effects) | Yes | No | No benefit — adds complexity |
| Credit card payment + fraud check + receipt | Depends | Yes if tasks are independent | Often uses queues for decoupling |
| Account deletion | No | Yes | Many independent sub-tasks; user should see instant confirmation |

---

## Common Pitfalls to Avoid

1. **Pretending every problem needs concurrency** — sequential code is simpler, easier to
   debug, and less error-prone. Only reach for concurrency when there's a clear benefit.

2. **Forgetting about the GIL (Global Interpreter Lock)** — CPython's GIL prevents multiple
   threads from executing Python bytecode simultaneously. For CPU-bound work, use
   `multiprocessing` instead of `threading`.

3. **Shared state without synchronization** — threads sharing mutable data must use locks,
   queues, or other synchronization primitives to avoid race conditions.

4. **Blocking the main thread anyway** — offloading work to a thread is useless if the main
   thread then blocks waiting for the result unnecessarily (unless the result is truly needed
   before continuing).

---

## Summary

- Concurrency improves **responsiveness** and **user experience** by running independent
  tasks in parallel or by interleaving them.
- **GUI applications** use background threads to keep the interface responsive during
  long-running operations (file I/O, network requests, heavy computation).
- **Enterprise applications** use background threads, worker queues, and async processing
  to decouple user-facing operations from heavy background work (image processing,
  email sending, account deletion).
- The key insight: **if two tasks don't depend on each other, they can run concurrently**.
- Real-world platforms (Instagram, Twitter, Facebook) all use concurrent processing
  pipelines to handle millions of operations per day while keeping response times low.
