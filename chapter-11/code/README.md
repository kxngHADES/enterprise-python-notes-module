# Building Your First Microservices Application

This directory contains two microservices:

## User Service (`user_service/`)

Handles user registration, login, and token validation.

### Setup

```bash
cd user_service
python -m venv venv
source venv/Scripts/activate   # Windows
# source venv/bin/activate     # Linux/macOS
pip install flask flask-sqlalchemy werkzeug
python run.py
```

Service starts at `http://localhost:5000`.

## To-do Manager Service (`todo_service/`)

Manages to-do lists and items, authenticates via the user service.

### Setup

```bash
cd todo_service
python -m venv venv
source venv/Scripts/activate   # Windows
# source venv/bin/activate     # Linux/macOS
pip install flask flask-sqlalchemy requests
python run.py
```

Service starts at `http://localhost:5001`.

## Usage

1. Register a user:
```bash
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@test.com","password":"secret"}'
```

2. Login:
```bash
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"secret"}'
```

3. Create a list:
```bash
curl -X POST http://localhost:5001/list/new \
  -H "Content-Type: application/json" \
  -d '{"auth_token":"<token>","list_name":"Work Tasks"}'
```

4. Add items:
```bash
curl -X POST http://localhost:5001/list/add_item \
  -H "Content-Type: application/json" \
  -d '{"auth_token":"<token>","list_name":"Work Tasks","items":["Task 1","Task 2"]}'
```

5. View list:
```bash
curl -X POST http://localhost:5001/list/view \
  -H "Content-Type: application/json" \
  -d '{"auth_token":"<token>","list_name":"Work Tasks"}'
```
