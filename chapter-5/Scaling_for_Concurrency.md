# The Problems of Accommodating Increased Concurrency

## Overview

As more users come online and utilise web applications, infrastructure must scale
to handle the increasing concurrency. For enterprise applications, the number of
concurrent users is not fixed — it grows with the organisation. Without scaling,
response times degrade, requests time out, and the application becomes unusable.

There are two fundamental approaches to scaling:

- **Vertical scaling** — make the existing machine more powerful
- **Horizontal scaling** — add more machines to share the load

![Vertical vs Horizontal Scaling](figures/scaling.png)

---

## Vertical Scaling

**Definition:** Adding more resources (CPU cores, RAM, faster disk, better network)
to the existing single machine to increase its capacity.

```python
# Conceptual: vertical scaling = increasing capacity of one server

class Server:
    def __init__(self, cpu_cores: int, ram_gb: int):
        self.cpu_cores = cpu_cores
        self.ram_gb = ram_gb
        self.max_connections = cpu_cores * 100  # Rough heuristic

    def handle_request(self, request_id: int) -> str:
        """Simulate handling a single request."""
        import time
        processing_time = 1.0 / self.cpu_cores  # More cores = faster processing
        time.sleep(processing_time)
        return f"Request {request_id} handled by {self.cpu_cores}-core server"

# Before vertical scaling: 4-core server
small_server = Server(cpu_cores=4, ram_gb=8)
print(f"Max connections: {small_server.max_connections}")  # 400

# After vertical scaling: 16-core server
big_server = Server(cpu_cores=16, ram_gb=64)
print(f"Max connections: {big_server.max_connections}")     # 1600
```

### Pros

- **Simple** — no application architecture changes required
- **Familiar** — sysadmins know how to add RAM/CPU to a machine
- **Single license** — for proprietary software, one license covers one big machine

### Cons

- **Physical limit** — a machine can only hold so many CPUs or DIMM slots
- **Diminishing returns** — doubling CPU cores does not double throughput
  (memory bandwidth, cache coherency, bus saturation)
- **Single point of failure** — if the machine goes down, the application is gone
- **Expensive at the top end** — the biggest enterprise servers cost exponentially more

> **Real-world example:** In the early 2000s, Sun Microsystems sold high-end
> "mainframe-class" servers with up to 64 CPUs. Companies like eBay hit the
> vertical ceiling — even the biggest Sun servers couldn't handle their traffic.
> That's when the industry shifted to horizontal scaling.

---

## Horizontal Scaling

**Definition:** Adding more machines (nodes) to a pool and distributing the
workload across them, typically behind a **load balancer**.

```python
# Conceptual: horizontal scaling = adding more servers behind a load balancer

import random
import time
from dataclasses import dataclass

@dataclass
class Node:
    node_id: int
    cpu_cores: int
    active_requests: int = 0

    def can_handle(self) -> bool:
        return self.active_requests < self.cpu_cores * 50

    def process(self, request_id: int) -> str:
        self.active_requests += 1
        time.sleep(0.1)  # Simulate processing
        self.active_requests -= 1
        return f"Request {request_id} handled by Node {self.node_id}"

class LoadBalancer:
    def __init__(self, nodes: list[Node]):
        self.nodes = nodes

    def round_robin(self) -> Node | None:
        """Distribute requests evenly across available nodes."""
        available = [n for n in self.nodes if n.can_handle()]
        return random.choice(available) if available else None

    def handle_request(self, request_id: int) -> str:
        node = self.round_robin()
        if node is None:
            return f"Request {request_id} DROPPED — all nodes at capacity!"
        return node.process(request_id)

# Start with 2 nodes
nodes = [Node(node_id=i, cpu_cores=4) for i in range(2)]
lb = LoadBalancer(nodes)

# Simulate 20 concurrent requests
for req_id in range(20):
    result = lb.handle_request(req_id)
    print(result)

print("\n=== Adding 2 more nodes ===")
nodes.extend([Node(node_id=i, cpu_cores=4) for i in range(2, 4)])
lb = LoadBalancer(nodes)

for req_id in range(20, 40):
    result = lb.handle_request(req_id)
    print(result)
```

### Load Balancing Strategies

| Strategy | How It Works | Best For |
|---|---|---|
| **Round Robin** | Requests distributed evenly in rotation | Identical nodes, uniform request load |
| **Least Connections** | Sends to the node with fewest active connections | Variable-length requests |
| **IP Hash** | Routes based on client IP hash | Session affinity (stickiness) |
| **Weighted** | Nodes with more capacity get more requests | Heterogeneous nodes (different sizes) |

### Pros

- **Virtually unlimited** — add nodes as demand grows (elasticity)
- **Fault-tolerant** — if a node fails, the load balancer routes around it
- **Cost-effective** — use many commodity machines instead of one supercomputer
- **Cloud-native** — AWS Auto Scaling, GCP Instance Groups, Azure Scale Sets

### Cons

- **Architecture complexity** — the app must be stateless or share state via
  a distributed cache / database (no local session storage)
- **Network overhead** — inter-node communication adds latency
- **Data consistency challenges** — distributed databases require coordination
  (consensus algorithms, distributed transactions)

---

## Real-World Case: Netflix's Microservices Architecture

### The Problem

Netflix grew from a DVD-by-mail service to the world's largest streaming platform
with 200+ million subscribers. A single server — no matter how big — could never
handle the load.

### The Solution: Horizontal Scaling + Microservices

Netflix moved to a fully **horizontal** architecture:

```
User → CDN → AWS Elastic Load Balancer → API Gateway
                                              ↓
                ┌─────────────────────────────┼─────────────────────────────┐
                ↓                             ↓                             ↓
         User Service                   Content Service               Recommendation
        (5 instances)                  (20 instances)                (10 instances)
                ↓                             ↓                             ↓
         ┌──────────────┐           ┌──────────────┐           ┌──────────────┐
         │  Cassandra   │           │   S3 + CDN   │           │  Spark ML    │
         └──────────────┘           └──────────────┘           └──────────────┘
```

Key lessons from Netflix:

1. **Stateless services** — any instance can handle any request
2. **Auto-scaling** — instances spin up during peak hours, shut down overnight
3. **Chaos engineering** — Netflix deliberately kills instances (Chaos Monkey)
   to ensure the system handles failures gracefully
4. **Circuit breakers** — if a downstream service fails, the caller fails fast
   instead of hanging

### Why This Matters

If Netflix used **vertical scaling** alone, they would need a server the size of
a warehouse. Instead, they run **tens of thousands** of commodity instances on
AWS. When a new season of *Stranger Things* drops, AWS Auto Scaling provisions
thousands of additional instances in minutes — something vertical scaling simply
cannot do.

---

## Real-World Case: Twitter's "Fail Whale"

### The Problem

In Twitter's early years (2007-2010), they relied heavily on **vertical scaling**
— Ruby on Rails monolith running on powerful single servers. As Twitter grew
explosively, the servers couldn't keep up.

The result: the infamous **"Fail Whale"** — a page displayed when the site was
overloaded and couldn't handle the request volume.

### The Fix: Shift to Horizontal Scaling

Twitter rebuilt their architecture:

1. **Decoupled the monolith** into services (tweet service, user service, timeline
   service, search service)
2. **Introduced a distributed message queue** (Kafka) to decouple tweet writing
   from timeline fan-out
3. **Sharded the database** across hundreds of MySQL instances
4. **Added caching layers** (Redis, Memcached) to reduce database load

After the shift, Twitter scaled from ~5,000 tweets per minute to **500,000+
tweets per minute** without the Fail Whale reappearing.

```python
# Simplified simulation of Twitter's scaling evolution

import time
import random

# ===== PHASE 1: Vertical Scaling (The Fail Whale Era) =====

class MonolithServer:
    """A single huge server handling everything."""
    def __init__(self):
        self.capacity = 100  # Max requests per second

    def handle_tweet(self, user_id: int, tweet: str) -> str:
        time.sleep(0.01)  # Process tweet
        # Inefficient: user lookup, write to DB, fan-out to followers, all in one process
        return f"Tweet posted by {user_id}"

    def is_overloaded(self, current_rps: int) -> bool:
        return current_rps > self.capacity

# ===== PHASE 2: Horizontal Scaling (Post-Fail Whale) =====

class TweetService:
    """Stateless microservice — easily horizontally scalable."""
    def __init__(self, instance_id: int):
        self.instance_id = instance_id

    def handle_tweet(self, user_id: int, tweet: str) -> str:
        # Just validates and queues the tweet
        return f"Tweet queued by instance {self.instance_id}"

class LoadBalancer:
    def __init__(self, services: list):
        self.services = services
        self.index = 0

    def route(self, user_id: int, tweet: str) -> str:
        service = self.services[self.index % len(self.services)]
        self.index += 1
        return service.handle_tweet(user_id, tweet)

# Vertical: single server fails under load
single = MonolithServer()
rps = 150  # More than capacity
print(f"Single server overloaded? {single.is_overloaded(rps)}")  # True → Fail Whale

# Horizontal: add instances behind load balancer
instances = [TweetService(i) for i in range(5)]  # 5 instances
lb = LoadBalancer(instances)
rps = 150  # Each instance handles ~30 rps

print("\nDistributed load across 5 instances:")
for i in range(10):
    result = lb.route(i, f"tweet_{i}")
    print(f"  {result}")
```

---

## Before vs After — Scaling Simulation

### Without Scaling (Single Server)

```python
import time
from threading import Thread
from queue import Queue

REQUESTS = 20

def handle_request(req_id: int) -> None:
    """Simulate processing a request on a single server."""
    time.sleep(0.2)  # Process takes 200ms
    print(f"Handled request {req_id}")

def single_server() -> None:
    """Process all requests one-by-one on one server."""
    start = time.time()
    for i in range(REQUESTS):
        handle_request(i)
    print(f"Single server total: {time.time() - start:.2f}s")
    print(f"Throughput: {REQUESTS / (time.time() - start):.1f} req/s\n")

single_server()
```

**Result:** 20 requests × 200ms = 4.0 seconds total. Throughput ~5 req/s.

### With Horizontal Scaling (4 Nodes)

```python
def worker(q: Queue) -> None:
    """Worker node: pulls requests from queue and processes them."""
    while not q.empty():
        req_id = q.get()
        if req_id is None:
            break
        handle_request(req_id)
        q.task_done()

def horizontal_scale() -> None:
    """Distribute requests across 4 worker nodes."""
    q = Queue()
    for i in range(REQUESTS):
        q.put(i)

    start = time.time()
    workers = [Thread(target=worker, args=(q,), daemon=True) for _ in range(4)]
    for w in workers:
        w.start()
    q.join()
    print(f"4 nodes total: {time.time() - start:.2f}s")
    print(f"Throughput: {REQUESTS / (time.time() - start):.1f} req/s\n")

horizontal_scale()
```

**Result:** 20 requests × 200ms across 4 nodes in parallel ≈ 1.0 second total.
Throughput ~20 req/s — **4x improvement**.

```text
┌─────────────────────────────────────────────────────┐
│                  Load Balancer                       │
├─────────┬─────────┬─────────┬─────────┬─────────────┤
│ Node 1  │ Node 2  │ Node 3  │ Node 4  │ ... Node N  │
│ req 1   │ req 2   │ req 3   │ req 4   │             │
│ req 5   │ req 6   │ req 7   │ req 8   │             │
│ ...     │ ...     │ ...     │ ...     │             │
└─────────┴─────────┴─────────┴─────────┴─────────────┘
```

---

## When to Use Which

| Factor | Vertical Scaling | Horizontal Scaling |
|---|---|---|
| Application size | Small to medium | Large / enterprise |
| Growth rate | Slow, predictable | Fast, unpredictable |
| Budget | Upfront CAPEX | Ongoing OPEX (cloud) |
| Fault tolerance | Low (single point) | High (redundancy) |
| Complexity | Low | High |
| Maximum scale | Physical limit | Effectively infinite |
| Example | Upgrading a DB server from 16 GB to 64 GB RAM | Adding 10 more web server instances on AWS |

### Practical Guideline

1. **Start vertical** — for early-stage apps, a bigger server is simpler
2. **Design for horizontal** — architect the app to be stateless so you *can*
   scale horizontally later (no sticky sessions, shared-nothing design)
3. **Go horizontal when you hit the vertical ceiling** — once a single machine
   isn't enough, add a load balancer and more nodes

---

## Summary

- **Vertical scaling** adds resources to one machine — simple but bounded
- **Horizontal scaling** adds more machines — unbounded but complex
- **Cloud providers** (AWS, GCP, Azure) made horizontal scaling the default
  for modern applications
- **Load balancers** distribute requests across nodes using strategies like
  round-robin, least connections, or IP hash
- **Real-world failures** (Twitter's Fail Whale) and successes (Netflix)
  demonstrate that horizontal scaling is essential for internet-scale applications
- Always **design for horizontal scaling** from the start, even if you vertically
  scale initially — this avoids a costly rewrite later
- Runnable code examples are available in the `code/` directory
