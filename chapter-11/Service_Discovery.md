# Service Discovery in Microservices

In traditional application development, services are deployed statically
with fixed network locations. A configuration file updated occasionally is
sufficient.

In modern microservice-based applications, the number of services fluctuates
based on load balancing, upscaling, new feature launches, and so on. Cloud
environments rarely offer static network deployments, making configuration
files hard to maintain.

**Service discovery** solves this by dynamically resolving network endpoints
of required services, removing the need for manually updated configuration
files.

---

## Service Registry Inside Microservices

The **service registry** is a special database that keeps records of which
services are running on an infrastructure and where they are located.

Think of it like a registration desk at an event entrance — attendees
register their information and receive a ticket. Similarly:

1. When a new service comes up, it **registers itself** with the service
   registry, identifying itself and its network location.
2. When Service A wants to communicate with Service B, it queries the
   registry for Service B's address.
3. The registry looks up the address and returns it to Service A.
4. Service A then makes the call directly to Service B.

### Heartbeats

The service registry keeps its database updated through **heartbeats**:

- Every registered service sends periodic heartbeats to mark itself as alive
- If a service goes down, heartbeats cease
- The registry removes the dead service's entry from its database

---

## Client-Side Service Discovery

In this pattern, individual services are **aware of the service registry**
and query it directly.

![Client-side service discovery](figures/Client-side_service_discovery_figure.png)

### Flow

1. Service Instance A queries the service registry for the network address
   of Service Instance C.
2. The registry checks its database and returns the address. If Service C is
   load-balanced with multiple instances, the registry runs an appropriate
   load-balancing algorithm to return the correct address.
3. Service Instance A makes the request directly to Service Instance C.

### Drawback

The service discovery logic must be added to **every service** in the
infrastructure, making individual services more complicated and duplicating
code.

---

## Server-Side Service Discovery

In this pattern, the ability to resolve network addresses is moved out of
the individual clients and into the **load balancer**.

![Server-side service discovery](figures/Server-side_service_discovery_figure.png)

### Flow

1. The Client makes a request for an API endpoint.
2. The Load Balancer intercepts the request and queries the Service Registry
   to resolve the network address for the appropriate service.
3. The Load Balancer sends the request to the appropriate network service to
   handle the request.

### Advantages

- **No code duplication** — service discovery logic is centralized in the
  load balancer, not replicated across every service
- **Better load balancing** — the service registry is not responsible for
  load-balancing algorithms; that responsibility belongs to the load
  balancer

---

## API Gateway (Next Step)

Making clients aware of every single API endpoint becomes a maintenance
issue as the application grows and APIs change. An **API gateway** acts as
an intermediate layer that handles routing, composition, and protocol
translation — the natural next step after service discovery.

---

## Summary

| Concept | Description |
|---|---|
| **Service registry** | Central database of running services and their network locations; updated via heartbeats |
| **Client-side discovery** | Services query the registry directly; simple but requires duplicate logic in every service |
| **Server-side discovery** | Load balancer handles registry queries; centralizes logic and improves load balancing |
