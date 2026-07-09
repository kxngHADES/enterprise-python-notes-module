# Scaling Simulation — Single Server vs Horizontal Scaling

## Run the examples

```bash
python before.py              # Single server — overloaded and slow
python after.py               # 4 worker nodes — much higher throughput
python load_balancer_demo.py  # Compare 2 nodes vs 6 nodes
```

## What to observe

**before.py:**
- One server handles 20 requests one at a time
- Requests start timing out as the server gets overloaded
- Total time ~4 seconds, throughput ~5 req/s

**after.py:**
- 4 worker nodes share the load via a queue (acting as a load balancer)
- All requests succeed — no timeouts
- Total time ~1 second, throughput ~20 req/s

**load_balancer_demo.py:**
- Round-robin balancer distributing across 2 nodes vs 6 nodes
- 2 nodes drop requests under high load
- 6 nodes handle the same load with no drops

## Key takeaway

Horizontal scaling (adding more nodes) increases capacity linearly.
This is how Netflix, Twitter, and Amazon handle millions of requests —
not by buying one super-server, but by running thousands of commodity
servers behind load balancers.
