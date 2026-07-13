# The Shift Toward Microservices

Developers have been experimenting with new ways to develop applications to
reduce development life cycles, ship faster to production, increase decoupling
between components, and improve team parallelism. The **microservices**
approach emerged as a solution.

---

## Monolithic Development Model Versus Microservices

### The Monolithic Model

In a monolithic application, a single codebase contains all functional
components closely tied together. Development follows a rigorous approach:

1. Requirements gathering and design
2. Development of all components
3. Thorough testing of the entire application
4. Deployment to production

Every step depends on the successful completion of the previous one.

![Monolith vs Microservice Model](figures/monolith_vs_microservice_model_figure.png)

#### Challenges of the Monolithic Model

| Challenge | Description |
|---|---|
| **Slow development** | One large codebase; a change to one component may affect others; huge care needed not to break existing functionality |
| **Highly serialized approach** | Each step heavily depends on the preceding step |
| **Higher risks** | Modifications risk breaking existing functionality; requires rigorous full-application testing |
| **Higher downtime during deployments** | The whole application must be taken down for upgrades |
| **Difficult to scale** | Only option is adding more resources to the single application or running multiple instances behind a load balancer |

### The Microservices Model

The microservices approach breaks individual components into logical services,
where each service does one thing and does it perfectly.

---

## Advantages of the Microservices Architecture

### Modelled as Services

Individual functionality is broken into a set of logical services developed
independently. For example, user authentication can be segregated into an
**authentication service**.

### Built for the Business

Each team works on a complete component they own — not just development, but
also the functioning of that component throughout its lifetime in production.

### Decentralized Throughout

Every service manages its own data. This contrasts with the monolithic
architecture where a single database stores information for all components.

---

## Guidelines for Microservice Development

Getting microservices right is hard. Following these guidelines helps make
the journey smoother.

### Design Before Developing

The biggest mistake is not defining service boundaries upfront. As the domain
evolves, an undefined service becomes complex and bulky, increasing runtime
and maintenance costs.

### Single Responsibility Principle (SRP)

> A microservice should do only one task and do it well.

As the underlying domain grows, roll out **new microservices** instead of
adding more functionality to an existing one.

### Maintain the Abstractions

A microservice should provide increased independence. If other services need
knowledge of its internals to integrate, the design is flawed. Services
should act as **black boxes** that take well-defined input and produce
well-defined output.

### Keep the Message Format Simple

The message format for inter-service communication should be simple enough to
enable straightforward processing without heavy decoding overhead.

### Every Service Should Be Self-Sustained

Every microservice should handle all operations related to its functionality
independently — message processing, data storage, and so on.

### Avoid Centralization of Data

Microservices should not utilize a single data source. If all services share
one data source and it goes down, **all services fail** — a single point of
failure that defeats the purpose of the architecture.

---

## Service-Level Agreements in Microservices

Production microservices depend on the availability of other services. For
example, an administration panel requires the authentication service to be
available for admin logins.

**Service-Level Agreements (SLAs)** act as contracts between teams delivering
microservices, providing guarantees about different aspects of the services.

### Uptime Guarantees

If Service A depends on Service B, Service A may require an uptime guarantee
from Service B. The SLA may specify redundant deployment for higher failure
resilience and alert generation when the service goes down.

### API Stability

If API endpoints change in every release, developers of dependent services
face constant adaptation overhead. SLAs contract the lifetime of API
endpoints and how frequently they may change.

### Rate Limiting

No microservice scales infinitely. SLAs specify rate-limiting policies:
at what point a service starts limiting requests from another service based
on available infrastructure resources.

### Error Rate Guarantees

A service with a high error rate is of little use. SLAs specify error rate
thresholds that, if breached, flag the service as malfunctioning.

---

## Summary

| Topic | Key Points |
|---|---|
| **Monolithic vs Microservices** | Monolithic: single codebase, serialized, hard to scale. Microservices: independent services, decentralized, parallel development |
| **Advantages** | Modelled as services, built for business, decentralized data |
| **Guidelines** | Design boundaries upfront, SRP, maintain abstractions, simple message format, self-sustained services, avoid centralized data |
| **SLAs** | Uptime guarantees, API stability, rate limiting, error rate guarantees |
