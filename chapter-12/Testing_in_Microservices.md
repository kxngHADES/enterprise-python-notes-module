# Testing in the Microservices World

As we move from monolithic to microservices architecture, testing strategies
must evolve. In monolithic applications, unit testing and integration testing
covered individual methods and their interactions. In microservices, we must
also test inter-service communication over the network.

---

## Unit Testing in Microservices

Unit testing follows the same principles as in monolithic applications:
writing tests for individual methods inside a microservice to validate they
produce expected results.

- Test each method in isolation
- Run tests manually or through automation
- Ensure individual components work correctly before integration

---

## Functionality Testing in Microservices

Once individual methods work, we need to verify the microservice as a
**complete, independent package** — with its own dependencies and data
sources.

- Test that the microservice interacts properly with its dependencies
- If an API endpoint needs another microservice to produce results,
  **mock** that external service for the test

---

## Integration Testing in Microservices

Integration testing ensures microservices work correctly when interacting
with each other over the network.

- Test the **request-response cycle** between services
- Use both correct and incorrect parameters to verify robustness
- Ensure communication interfaces handle varied inputs without failure

---

## End-to-End Testing in Microservices

End-to-end testing validates the **whole system** — all microservices and
their dependencies working together.

- Covers the full request-response cycle through the entire system
- Validates intermediate and final stage outputs
- Ensures the system behaves well even with out-of-domain inputs

---

## Scalability Testing

Every microservice is designed to handle a certain load. Scalability testing
ensures services can scale up and down as load varies.

### Example

In an e-commerce platform during a flash sale, checkout and payment services
face a massive spike in requests. If these services cannot scale up, customers
face timeouts and increased response times.

### Goal

- Keep response times adequate under varying loads
- Ensure services scale properly during their lifecycle

---

## Challenges in Microservices Testing

| Challenge | Description |
|---|---|
| **Incomplete knowledge** | Testers must understand the full infrastructure and all request flows; missing knowledge lets bugs escape |
| **Poor coordination** | Multiple teams work at their own pace; dependent microservices may not be ready for testing |
| **Increased complexity** | More microservices mean more request flows and endpoints to cover |
| **High flexibility** | Different tech stacks per service require tests to account for varied components |

### Overcoming the Challenges

| Solution | Description |
|---|---|
| **Implement release schedules** | Milestone-based releases prioritize services for testing at each stage |
| **Standardize API endpoints** | Well-defined parameters make it easy to mock services, even before they exist |
| **Standardize development practices** | Agreed tooling reduces unnecessary infrastructure complexity |
| **Integrate DevOps practices** | Teams own the full lifecycle, enabling thorough pre-production testing |

---

## Summary

| Test Type | What It Validates |
|---|---|
| **Unit testing** | Individual methods within a microservice |
| **Functionality testing** | The microservice as a complete package with dependencies |
| **Integration testing** | Inter-service communication over the network |
| **End-to-end testing** | The whole system working together |
| **Scalability testing** | Ability to scale up/down under varying load |
