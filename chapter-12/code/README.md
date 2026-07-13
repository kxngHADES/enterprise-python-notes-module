# Tracing in Microservices

This directory contains Jaeger-traced versions of the User Service and
To-do Manager Service from Chapter 11.

## Requirements

```bash
pip install flask flask-sqlalchemy werkzeug requests \
  jaeger-client flask-opentracing opentracing-instrumentation
```

A Jaeger all-in-one instance must be running:

```bash
docker run -d --name jaeger \
  -p 6831:6831/udp \
  -p 16686:16686 \
  jaegertracing/all-in-one:latest
```

## Usage

1. Start the traced user service:
   ```bash
   python user_service_traced.py
   ```
   (listens on `http://localhost:5000`)

2. Start the traced todo-manager service:
   ```bash
   python todo_service_traced.py
   ```
   (listens on `http://localhost:5001`)

3. Make requests through the services (register, login, create list, etc.)

4. View traces in the Jaeger UI at `http://localhost:16686`
