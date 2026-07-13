# Building Your First Microservices Application

This chapter walks through building two microservices: a **User Service**
for authentication and a **To-do Manager Service** that depends on it.

---

## The User Microservice

The user service handles user registration, login, and token validation.

### Database Models

Two models are required:

- **User** — stores username, hashed password, and email
- **Token** — stores authentication tokens linked to a user; each user can
  have only one token at a time, valid for 60 minutes

```python
'''
File: models.py
Description: The models for the User service.
'''
from user_service.user_service import db
import datetime

class User(db.Model):
    """User database model."""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(25), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), nullable=False, unique=True)

    def __repr__(self):
        return "<User {}>".format(self.username)


class Token(db.Model):
    """User Authentication Token Model."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey(User.id))
    auth_token = db.Column(db.String(64), nullable=False, unique=True)
    token_timestamp = db.Column(
        db.DateTime, nullable=False, default=datetime.datetime.now()
    )

    def __repr__(self):
        return "<Token {}>".format(self.id)
```

### API Endpoints

The user service exposes three endpoints:

| Endpoint | Method | Purpose |
|---|---|---|
| `/auth/register` | POST | Register a new user |
| `/auth/login` | POST | Authenticate user, return token |
| `/auth/validate` | POST | Validate a token, return user ID |

```python
def check_required_fields(req_fields, input_list):
    """Check if all required fields are present."""
    if all(field in req_fields for field in input_list):
        return True
    return False


@app.route('/auth/register', methods=['POST'])
def user_registration():
    """Handle the user registration."""
    required_fields = ['username', 'email', 'password']
    response = {}
    user_data = request.get_json()

    if not check_required_fields(required_fields, user_data.keys()):
        response['message'] = "Required fields are missing"
        return jsonify(response), 400

    username = user_data['username']
    password = generate_password_hash(user_data['password'])
    email = user_data['email']
    user = User(username=username, password=password, email=email)

    db.session.add(user)
    try:
        db.session.commit()
    except Exception:
        response['message'] = 'Unable to register the user'
        return jsonify(response), 400

    response['message'] = "User registration successful"
    return jsonify(response), 200


@app.route('/auth/login', methods=['POST'])
def user_login():
    """Handle the user login."""
    # See full implementation in code/ directory
    pass


@app.route('/auth/validate', methods=['POST'])
def validate_token():
    """Validate an authentication token and return user ID."""
    # See full implementation in code/ directory
    pass
```

### Running

```bash
cd user_service
python3 run.py
```

The service starts at `http://localhost:5000`. Verify with:

```bash
curl http://localhost:5000/ping
# Response: PONG
```

---

## The To-do Manager Service

The to-do manager service depends on the user service for authentication.
It manages user-created to-do lists and their items.

### Database Models

```python
'''
File: models.py
Description: The models for the todo service.
'''
from todo_service.todo_service import db


class List(db.Model):
    """The list database model."""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    list_name = db.Column(db.String(25), nullable=False)
    db.UniqueConstraint('user_id', 'list_name', name='list_name_uiq')

    def __repr__(self):
        return "<List {}>".format(self.list_name)


class Item(db.Model):
    """The item database model."""
    id = db.Column(db.Integer, primary_key=True)
    list_id = db.Column(db.Integer, db.ForeignKey(List.id))
    item_name = db.Column(db.String(50), nullable=False)
    db.UniqueConstraint('list_id', 'item_name', name='item_list_uiq')

    def __repr__(self):
        return "<Item {}>".format(self.item_name)
```

### Inter-service Communication

The to-do manager validates users by calling the user service:

```python
def validate_user(auth_token):
    """Validates a user and returns their user ID."""
    endpoint = USER_SERVICE_ENDPOINT + '/auth/validate'
    resp = requests.post(endpoint, json={"auth_token": auth_token})
    if resp.status_code == 200:
        user = resp.json()
        return user['user_id']
    return None
```

### API Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/list/new` | POST | Create a new to-do list |
| `/list/add_item` | POST | Add items to a list |
| `/list/view` | POST | View contents of a list |

```python
@app.route('/list/new', methods=['POST'])
def new_list():
    """Handle creation of new list."""
    required_fields = ['auth_token', 'list_name']
    response = {}
    list_data = request.get_json()

    if not check_required_fields(required_fields, list_data.keys()):
        response['message'] = 'The required parameters are not provided'
        return jsonify(response), 400

    auth_token = list_data['auth_token']
    user_id = validate_user(auth_token)

    if user_id is None:
        response['message'] = "Unable to login user. Please check the auth token"
        return jsonify(response), 400

    list_name = list_data['list_name']
    new_list = List(user_id=user_id, list_name=list_name)
    db.session.add(new_list)

    try:
        db.session.commit()
    except Exception:
        response['message'] = "Unable to create a new todo-list"
        return jsonify(response), 500

    response['message'] = "List created"
    return jsonify(response), 200


@app.route('/list/add_item', methods=['POST'])
def add_item():
    """Handle addition of new items to the list."""
    # See full implementation in code/ directory
    pass
```

### Configuration

```python
# config.py
DEBUG = False
SECRET_KEY = 'du373r3uie3yf3@U#^$*EU9373^#'
BCRYPT_LOG_ROUNDS = 5
SQLALCHEMY_DATABASE_URI = 'sqlite:///todo_service.db'
SQLALCHEMY_ECHO = False
USER_SERVICE_ENDPOINT = 'http://localhost:5000'
```

### Running

```bash
cd todo_service
python3 run.py
```

The service starts at `http://localhost:5001`.

### Usage Example

1. Register a user with the user service:
   ```bash
   curl -X POST http://localhost:5000/auth/register \
     -H "Content-Type: application/json" \
     -d '{"username":"alice","email":"alice@test.com","password":"secret"}'
   ```

2. Login to get an auth token:
   ```bash
   curl -X POST http://localhost:5000/auth/login \
     -H "Content-Type: application/json" \
     -d '{"username":"alice","password":"secret"}'
   ```

3. Create a to-do list:
   ```bash
   curl -X POST http://localhost:5001/list/new \
     -H "Content-Type: application/json" \
     -d '{"auth_token":"<token>","list_name":"Work Tasks"}'
   ```

---

## Service Discovery Problem

Hard-coding `USER_SERVICE_ENDPOINT` in the config works for 2-3 services on
fixed endpoints, but breaks down when:

- The number of services grows beyond a handful
- Services are dynamically deployed and stopped
- Endpoints change frequently

This motivates the need for **service discovery** — an automatic way to
locate services and resolve their endpoints at runtime.

---

## Summary

| Service | Port | Models | Endpoints |
|---|---|---|---|
| **User Service** | `:5000` | User, Token | `/auth/register`, `/auth/login`, `/auth/validate` |
| **To-do Manager** | `:5001` | List, Item | `/list/new`, `/list/add_item`, `/list/view` |

- The to-do manager validates users by calling the user service via HTTP
- Configuration-based endpoint resolution works for small deployments
- As the system grows, service discovery replaces hard-coded endpoints
- Full code is in the `code/` directory
