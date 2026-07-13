# Taking the Microservice approach

## [The shift toward microservices](Shift_Toward_Microservices.md)

### [Monolithic development model versus microservices](Shift_Toward_Microservices.md#monolithic-development-model-versus-microservices)

- **Monolithic:** single large codebase, all components tightly coupled, serialized dev cycle, whole app redeployed for any change
- **Challenges:** slow development, high serialization, higher risk of breaking existing functionality, higher downtime during deploys, difficult to scale up
- **Microservices:** individual components broken into logical services, each doing one thing well

### [Advantages of the microservices architecture](Shift_Toward_Microservices.md#advantages-of-the-microservices-architecture)

- **Modelled as services** — functionality broken into independent logical services (e.g., authentication service)
- **Built for the business** — each team owns a complete component for its lifetime
- **Decentralized throughout** — every service manages its own data, unlike monolithic shared-DB model

### [Guidelines for microservice development](Shift_Toward_Microservices.md#guidelines-for-microservice-development)

- **Design before developing** — define service boundaries upfront; don't let domains bloat a single service
- **Single Responsibility Principle (SRP)** — one service = one task; spin up new services as the domain grows
- **Maintain abstractions** — services should be black boxes; consumers need no knowledge of internals
- **Keep the message format simple** — easy to encode/decode without heavy processing
- **Every service should be self-sustained** — handle all operations related to its functionality independently
- **Avoid centralization of data** — no single data source; each service owns its own data store

### [Service-level agreements in microservices](Shift_Toward_Microservices.md#service-level-agreements-in-microservices)

- **Uptime guarantees** — redundant deployment and alerting when a service goes down
- **API stability** — contracts for endpoint lifetimes and change frequency
- **Rate limiting** — max transaction thresholds based on available infrastructure resources
- **Error rate guarantees** — thresholds that, if breached, flag the service as malfunctioning

## [Building your first microservices application](Building_Microservices.md)

### [The user microservice](Building_Microservices.md#the-user-microservice)

- **Models:** `User` (id, username, password, email) and `Token` (id, user_id, auth_token, token_timestamp with 60min expiry)
- **Endpoints:** `/auth/register` (creates user), `/auth/login` (validates credentials, returns token), `/auth/validate` (validates token, returns user_id)
- Passwords hashed with `generate_password_hash` before storage
- Run: `python3 run.py` — listens on `http://localhost:5000`; `/ping` returns `PONG`

### [The to-do manager service](Building_Microservices.md#the-to-do-manager-service)

- **Models:** `List` (id, user_id, list_name) and `Item` (id, list_id, item_name) with unique constraints
- **Endpoints:** `/list/new` (creates list), `/list/add_item` (adds items), `/list/view` (displays list contents)
- **Inter-service communication:** validates auth tokens by calling `USER_SERVICE_ENDPOINT/auth/validate`
- **Config** stores `USER_SERVICE_ENDPOINT = 'http://localhost:5000'` — works for 2-3 services but doesn't scale; service discovery needed beyond that
- Run: `python3 run.py` — listens on `http://localhost:5001/`

## [Service discovery in microservices](Service_Discovery.md)

### [Service registry inside microservices](Service_Discovery.md#service-registry-inside-microservices)

- A **service registry** is a database that keeps records of which services are running and their network locations
- New services **register themselves** on startup
- Acts as a **lookup point** — Service A queries the registry to find Service B's address
- **Heartbeats** keep the registry updated: if a service stops sending heartbeats, its entry is removed

### [Client-side service discovery](Service_Discovery.md#client-side-service-discovery)

- Individual services are **aware of the service registry**
- Service A queries the registry for Service C's address, then calls Service C directly
- Drawback: **service discovery logic must be added to every service**, increasing complexity

### [Server-side service discovery](Service_Discovery.md#server-side-service-discovery)

- A **load balancer** handles service resolution instead of individual clients
- Client makes a request → load balancer queries the registry → forwards to the appropriate service
- Advantage: **no code duplication** in clients; **better load balancing** (registry isn't responsible for load-balancing algorithms)

## [API gateways in microservices](API_Gateways.md)

### [Challenges without an API gateway](API_Gateways.md#challenges-without-an-api-gateway)

- **Handling different APIs** — clients must know every microservice-specific endpoint, slowing client development
- **Changing API endpoints** — updating a backend endpoint requires updating all clients; risk of bugs and breakage
- **Poor protocol support** — backend microservices may use protocols (e.g., AMQP) unsupported on client platforms
- **Security** — embedding individual microservice network locations in clients increases attack surface

### [How an API gateway works](API_Gateways.md#how-an-api-gateway-works)

- Acts as **intermediary** between clients and backend microservices
- Routes requests, translates protocols (e.g., HTTP → AMQP), aggregates responses
- Clients only know the gateway's single endpoint — backend topology is hidden

### [Advantages of using an API gateway](API_Gateways.md#advantages-of-using-an-api-gateway)

- **Simple clients** — no need to know individual microservice addresses or protocols
- **Ease of changing endpoints** — gateway handles backward compatibility for older clients
- **Simpler protocol support** — gateway translates between client and backend protocols
- **Improved security** — backend network topology is hidden from clients
- **Improved failure handling** — returns degraded responses for non-essential failures; avoids request queuing for essential ones

### [Drawback: synchronous nature](API_Gateways.md#drawback-synchronous-nature)

- API gateway calls are **serialized and synchronous** — clients wait for responses
- High load causes **request queuing** and **timeouts**, reducing throughput and risking infrastructure collapse
- Leads to the need for **asynchronous communication** via message queues


## [Asynchronous communication in microservices](Asynchronous_Communication.md)

### [Message queues for microservices communication](Asynchronous_Communication.md#message-queues-for-microservices-communication)

- **Key terms:** Message (data package), Queue (topic-based channel), Producer (sends messages), Consumer (listens and processes), Router (routes messages to queues)
- **Protocol:** AMQP is a common async protocol for microservice communication
- **Flow:** Producer sends to topic → broker routes to queue → consumer processes → consumer puts response on response topic → original producer (now consumer of response) completes the cycle
- **Better distribution** — multiple consumers can process messages in parallel; automatic load balancing
- **Better error resilience** — if a consumer is down, messages queue up and are processed when it recovers
- **Reduction in duplicate responses** — messages delivered once to a single consumer, dequeued after consumption
- **Increased tolerance** — async request-response cycle reduces request queue-ups during high load