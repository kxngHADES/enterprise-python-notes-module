# API Gateways in Microservices

In a microservices architecture, different devices may use different
microservices tailored to their features. This adds complexity to the client,
which must handle all these scenarios.

---

## Challenges Without an API Gateway

![API Gateway Challenges](figures/API_gateway_in_microservice_figure.png)

### Handling Different APIs

When every device has a specific microservice, the client needs to know the
API endpoints for that service. Client development teams must be aware of
microservice-specific endpoints, slowing development.

### Changing API Endpoints

Modifying an API endpoint requires updating every client that uses it — a
cumbersome process that can introduce bugs or break existing functionality.

### Poor Protocol Support

A microservice may use a protocol (e.g., AMQP) that the client platform does
not support or has poor support for. Building protocol-handling logic into
every client is hard or impossible.

### Security

Embedding individual microservice network locations in clients opens security
vulnerabilities if any microservice is not properly secured.

---

## How an API Gateway Works

An **API gateway** is an intermediary between the client and the backend
microservices. It handles routing, protocol translation, and response
aggregation without exposing backend topology to the client.

### Request Flow

1. The client sends a request to a common API endpoint.
2. The API gateway intercepts the request.
3. The gateway determines the client type and its capabilities.
4. The gateway identifies which microservices need to be called.
5. The gateway forwards the request (translating protocols if needed).
6. The gateway collects responses and sends a single response back to the
   client.

---

## Advantages of Using an API Gateway

| Advantage | Description |
|---|---|
| **Simple clients** | Clients only know the gateway endpoint, not individual microservice addresses |
| **Ease of changing endpoints** | The gateway handles backward compatibility for older clients |
| **Simpler protocol support** | The gateway translates between client and backend protocols |
| **Improved security** | Backend network topology is hidden from clients |
| **Improved failure handling** | Returns degraded responses for non-essential failures; avoids request queuing for essential failures |

---

## Drawback: Synchronous Nature

The API gateway approach is **serialized and synchronous** — a call is made
and the caller waits for a response.

- High load causes **request queuing** and **timeouts**
- Reduces application throughput
- Risks taking the whole infrastructure down

This motivates the need for **asynchronous communication** between services
using message queues.

---

## Summary

| Concept | Description |
|---|---|
| **Challenges** | Different APIs per device, changing endpoints, protocol incompatibility, security exposure |
| **API gateway** | Intermediary that routes, translates, and aggregates — clients only know one endpoint |
| **Advantages** | Simple clients, endpoint change flexibility, protocol abstraction, security, failure isolation |
| **Drawback** | Synchronous/serialized calls lead to queuing and timeouts under load → message queues |
