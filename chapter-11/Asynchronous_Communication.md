# Asynchronous Communication in Microservices

In a microservices architecture, services communicate over the network. If a
service is slow or down, requests queue up and time out — especially for
critical services under heavy load.

Asynchronous communication solves this: the client makes a request and
registers a callback for when a response is ready, rather than blocking
and waiting.

---

## Message Queues for Microservices Communication

Message queues are a well-established mechanism for asynchronous
communication between components. They work well with microservices.

### Key Terminology

| Term | Description |
|---|---|
| **Message** | A data package a service generates to communicate with another service |
| **Queue** | A topic under which messages of a specific type arrive |
| **Producer** | A service that generates messages and sends them to a topic |
| **Consumer** | A service that listens to a topic and processes incoming messages |
| **Router** | A component that routes messages for a topic to the appropriate queue |

### How It Works

1. A **message broker** is set up to manage queues and route messages.
2. A new service registers the topics it wants to listen to (consumer) or
   send to (producer). The broker creates queues and registers the service.
3. A service sends a message to a topic (e.g., `Topic Authenticate`).
4. A consumer listening to that topic is notified and consumes the message.
5. The consumer processes the message and puts a response on another topic
   (e.g., `Topic Auth_Response`).
6. The original producer (now a consumer of `Topic Auth_Response`) is
   notified of the new message.
7. The original requesting client reads the response, completing the cycle.

### Benefits

| Benefit | Description |
|---|---|
| **Better distribution of requests** | Multiple consumers per topic enable parallel processing and automatic load balancing |
| **Better error resilience** | Messages queue up while a consumer is down and are processed when it recovers; reduces data loss |
| **Reduction in duplicate responses** | Each message is delivered once to a single consumer and dequeued after consumption |
| **Increased tolerance** | Async request-response cycle prevents request queue-ups during high load on backend services |

---

## Summary

| Concept | Description |
|---|---|
| **Message queue** | Asynchronous communication channel between microservices |
| **Producer / Consumer** | Services that send and receive messages via topics |
| **Broker** | Manages queues, routing, and delivery guarantees |
| **Benefits** | Parallel processing, error resilience, no duplicate responses, high-load tolerance |
