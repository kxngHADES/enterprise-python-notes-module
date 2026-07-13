# Testing and Tracing in Microservices

## [Testing in the microservices world](Testing_in_Microservices.md)

### [Unit testing in microservices](Testing_in_Microservices.md#unit-testing-in-microservices)

- Same principles as monolithic unit testing — test individual methods in isolation
- Validate that each component produces the expected result

### [Functionality testing in microservices](Testing_in_Microservices.md#functionality-testing-in-microservices)

- Verify the microservice works independently with its own dependencies and data sources
- API endpoints may need other microservices — **mock** those external services to complete the test

### [Integration testing in microservices](Testing_in_Microservices.md#integration-testing-in-microservices)

- Test the **request-response cycle** between microservices
- Introduce correct and incorrect parameters to verify communication interfaces are robust
- Ensures services interact correctly over the network

### [End-to-end testing in microservices](Testing_in_Microservices.md#end-to-end-testing-in-microservices)

- Validate the **whole system** — all microservices and dependencies working together
- Covers the full request-response cycle through intermediate and final stages
- Ensures the system behaves predictably even with out-of-domain inputs

### [Scalability testing](Testing_in_Microservices.md#scalability-testing)

- Ensures a service can **scale up and down** as load varies
- Critical during spikes (e.g., flash sales) to avoid timeouts and customer frustration

### [Challenges in microservices testing](Testing_in_Microservices.md#challenges-in-microservices-testing)

- **Incomplete knowledge** of infrastructure → tests miss request flows; bugs escape
- **Poor coordination** between teams → dependent microservices aren't ready for testing
- **Increased complexity** as services grow → more request flows and endpoints to cover
- **High flexibility** (different tech stacks per service) → tests must account for varied components

#### [Overcoming the challenges](Testing_in_Microservices.md#overcoming-the-challenges)

- **Implement release schedules** — milestone-based releases prioritize services for testing
- **Standardize API endpoints** — well-defined parameters make it easy to mock unavailable services
- **Standardize development practices** — agreed tooling reduces infrastructure complexity
- **Integrate DevOps practices** — teams own the full lifecycle, enabling thorough pre-production testing


## [Tracing requests inside microservices](Tracing_Requests.md)

### [The OpenTracing standard](Tracing_Requests.md#the-opentracing-standard)

- Provides **vendor-neutral APIs** for distributed tracing — no lock-in to a specific tracing solution
- Any tool implementing the standard can interoperate with others
- Jaeger is an OpenTracing-compliant tool used in this chapter

### [Implementing tracing inside ToDo manager](Tracing_Requests.md#implementing-tracing-inside-todo-manager)

- **Requirements:** Jaeger all-in-one image (server + UI), `jaeger_client`, `flask_opentracing`
- Steps: import `jaeger_client.Config` and `FlaskTracer`, initialize tracer in `init_tracer()` with sampler config, attach `FlaskTracer` to the Flask app
- Traces visible in Jaeger UI at `http://localhost:16686`

### [Distributed tracing](Tracing_Requests.md#distributed-tracing)

- Traces requests as they travel **from one microservice to another**
- Uses a **unique tracing key embedded in HTTP headers** to aggregate a request across services
- `install_all_patches()` from `opentracing_instrumentation` enables tracing of SQL and HTTP client calls
- Jaeger UI shows both the todo-manager endpoint and the user-service endpoint it called, with timing for each

#### [Benefits of distributed tracing](Tracing_Requests.md#benefits-of-distributed-tracing)

- **Understand application flow** — visualize how requests traverse services
- **Narrow down bugs** — isolate which service produces incorrect results
- **Find performance bottlenecks** — timing visualization pinpoints slow components