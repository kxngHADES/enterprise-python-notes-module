# Tracing Requests Inside Microservices

Tracing allows us to visualize the flow of a request through multiple
components. This helps find performance bottlenecks and identify components
that produce incorrect results.

---

## The OpenTracing Standard

Many tracing solutions exist (both proprietary and open source). Without a
standard, switching providers requires significant infrastructure and code
changes.

**OpenTracing** provides a common set of **vendor-neutral APIs** and
instrumentation for distributed tracing. Any tracing solution that implements
these standard APIs can interoperate with other OpenTracing-compliant tools.

**Jaeger** is an open-source OpenTracing-compliant tool used in this chapter.

---

## Implementing Tracing Inside ToDo Manager

### Requirements

| Component | Purpose |
|---|---|
| **Jaeger all-in-one image** | Provides Jaeger server, agent, and UI for collecting and visualizing trace data |
| **`jaeger_client`** | Python client for reporting trace data to Jaeger |
| **`flask_opentracing`** | OpenTracing instrumentation for Flask applications |

### Setup Steps

#### 1. Import Libraries

```python
from jaeger_client import Config
from flask_opentracing import FlaskTracer
```

#### 2. Initialize the Tracer

```python
def init_tracer():
    """Initialize tracing for the application."""
    config = Config(
        config={
            'sampler': {'type': 'const', 'param': 1}
        },
        service_name='user_service'
    )
    return config.initialize_tracer()

# Attach the tracer to the Flask app
flask_tracer = FlaskTracer(init_tracer, True, app)
```

#### 3. View Traces

Make a request to the service, then open the Jaeger UI at
`http://localhost:16686` to see the trace.

---

## Distributed Tracing

In microservices, requests travel from one service to another before a
response is generated. The todo-manager service calls the user service for
authentication — distributed tracing follows this chain.

### How It Works

A **unique tracing key** is embedded in the HTTP headers of every request.
The tracing system reads this identifier to aggregate a single request's path
across multiple services.

### Enabling Distributed Tracing in the To-do Manager

```python
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from jaeger_client import Config
from flask_opentracing import FlaskTracer
from opentracing_instrumentation.client_hooks import install_all_patches
import requests

app = Flask(__name__, instance_relative_config=True)
app.config.from_object('config')


def init_tracer():
    """Initialize the tracing system."""
    config = Config(
        config={
            'enabled': True,
            'sampler': {
                'type': 'const',
                'param': 1,
            },
            'logging': True,
        },
        service_name='todo-service',
        validate=True,
    )
    return config.initialize_tracer()


install_all_patches()  # Enables tracing for SQL and HTTP client calls
flask_tracer = FlaskTracer(init_tracer, True, app)
```

The `install_all_patches()` method (from `opentracing_instrumentation`)
enables tracing of actions inside SQLAlchemy and the `requests` library.

### Viewing Distributed Traces

After restarting the todo-manager and making a request to
`/list/new`, the Jaeger UI shows:

- The todo-manager API endpoint
- The user-service endpoint it called (for auth validation)
- Time spent in each service

---

## Benefits of Distributed Tracing

| Benefit | Description |
|---|---|
| **Understand application flow** | Visualize how an incoming request flows from one service to another |
| **Narrow down bugs** | Isolate which service produced an incorrect result by analyzing the request path |
| **Find performance bottlenecks** | Timing data pinpoints which part of the request-response cycle is slow |

---

## Summary

| Concept | Description |
|---|---|
| **OpenTracing** | Vendor-neutral standard for distributed tracing APIs |
| **Jaeger** | Open-source OpenTracing-compliant tracing tool |
| **`flask_opentracing`** | Instrumentation for Flask apps |
| **`install_all_patches()`** | Enables tracing of SQL and HTTP client libraries |
| **Distributed tracing** | Follows a request across multiple microservices via HTTP header tracing keys |
