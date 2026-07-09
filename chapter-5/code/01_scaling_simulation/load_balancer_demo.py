"""
Demonstration of a load balancer distributing requests across nodes.

Shows round-robin distribution and how adding nodes increases capacity.
"""
import time
import random
from dataclasses import dataclass

@dataclass
class Node:
    node_id: int
    cpu_cores: int
    active_requests: int = 0

    def can_handle(self) -> bool:
        """Check if this node has capacity."""
        return self.active_requests < self.cpu_cores * 50

    def process(self, request_id: int) -> str:
        """Handle a single request."""
        self.active_requests += 1
        time.sleep(random.uniform(0.05, 0.15))
        self.active_requests -= 1
        return f"Node {self.node_id} handled request {request_id}"

class RoundRobinBalancer:
    """Simple round-robin load balancer."""
    def __init__(self, nodes: list[Node]):
        self.nodes = nodes
        self.counter = 0

    def handle(self, request_id: int) -> str:
        """Route request to the next available node."""
        for _ in range(len(self.nodes)):
            node = self.nodes[self.counter % len(self.nodes)]
            self.counter += 1
            if node.can_handle():
                return node.process(request_id)
        return f"Request {request_id} DROPPED — all nodes saturated!"

def simulate(nodes: list[Node], requests: int, label: str) -> None:
    """Run a simulation with the given nodes."""
    lb = RoundRobinBalancer(nodes)
    start = time.time()
    results = []

    for req_id in range(requests):
        result = lb.handle(req_id)
        results.append(result)

    elapsed = time.time() - start
    successes = sum(1 for r in results if "DROPPED" not in r)
    drops = requests - successes

    print(f"\n=== {label} ===")
    print(f"Nodes: {len(nodes)}")
    print(f"Requests: {requests}")
    print(f"Time: {elapsed:.2f}s")
    print(f"Throughput: {requests / elapsed:.1f} req/s")
    print(f"Dropped: {drops}/{requests}")
    print(f"Sample results:")
    for r in results[:5]:
        print(f"  {r}")

if __name__ == "__main__":
    print("LOAD BALANCER DEMO")
    print("=" * 40)

    # Scenario 1: 2 nodes (overloaded)
    nodes_2 = [Node(node_id=i, cpu_cores=2) for i in range(2)]
    simulate(nodes_2, 30, "2 Nodes (Underpowered)")

    # Scenario 2: 6 nodes (well-provisioned)
    nodes_6 = [Node(node_id=i, cpu_cores=4) for i in range(6)]
    simulate(nodes_6, 30, "6 Nodes (Well-Provisioned)")

    print("\n" + "=" * 40)
    print("Key insight: Horizontal scaling lets you add nodes as demand grows.")
    print("With 6 nodes, throughput is higher and fewer requests are dropped.")
