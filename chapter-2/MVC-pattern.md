# Model-View-Controller (MVC) Pattern

The **Model-View-Controller** pattern separates an application into three interconnected components. It is one of the most widely used architectural patterns in web frameworks (Django, Rails, Spring, ASP.NET) and GUI applications.

## Request Flow

```
User → Request → Controller → Model → Controller → View → Response → User
```

![MVC Flow Diagram](images/MVC-figure1.png)

1. A user makes a **Request**.
2. The application intercepts it and forwards it to the appropriate **Controller**.
3. The Controller interacts with the **Model**, which executes business logic (querying/updating databases, fetching files, etc.).
4. Once the Model finishes, the Controller executes the **View** with the data.
5. The View generates the **Response** and sends it back to the user.

---

## Components

### Controller

The Controller acts as an **intermediary** between the Model and the View.

**Responsibilities:**
- Intercept incoming requests and route them to the correct handler.
- Decide which Model(s) to invoke based on the request.
- Execute business logic via the Model and retrieve results.
- Pass data to the appropriate View for rendering.
- Manipulate the Model based on user interaction with the View.
- Handle request parameters, validation, and error handling.

**The Controller should be thin** — it should contain minimal logic, delegating most work to the Model and View.

### Model

The Model contains the **business logic** and **data** of the application. It is **not** just a database — it encompasses the rules, calculations, and data access logic.

**Responsibilities:**
- Provide methods to access and manipulate data (databases, filesystems, APIs).
- Enforce business rules and validation.
- Provide persistence for the application's data.
- Present a consistent interface for data operations, hiding storage details.
- Decouple presentation logic from business logic entirely.

**The Model is the heart of the application** — it changes least frequently and is reusable across different views.

### View

The View is responsible for **presenting data** to the user. It contains only presentation logic.

**Responsibilities:**
- Render data from the Model into a user-readable format (HTML, JSON, PDF, etc.).
- Provide UI elements for users to interact with the Model.
- Optionally cache presentation state to accelerate rendering.
- Handle template logic (loops, conditionals) but **no business logic**.

**The View changes most frequently** — UI/UX updates affect only the View, not the Model or Controller.

---

## Benefits of MVC

| Benefit | Description |
|---------|-------------|
| **Separation of concerns** | Presentation logic is completely separated from business logic. |
| **Code reuse** | The same Model can be used with multiple Views (web UI, API, CLI). |
| **Testability** | Each component can be unit tested independently. |
| **Parallel development** | Teams can work on Model, View, and Controller simultaneously. |
| **Maintainability** | Changes to one component rarely affect the others. |
| **Scalability** | Components can be scaled independently (e.g., cache Views, replicate Models). |

---

## Example: Bug Tracking Application (BugZot)

A typical MVC implementation for a bug tracker:

### Model (`models.py`)

```python
class Bug:
    def __init__(self):
        self.db = []  # Simulate a database

    def create(self, title, description, severity):
        bug = {
            "id": len(self.db) + 1,
            "title": title,
            "description": description,
            "severity": severity,
            "status": "open",
        }
        self.db.append(bug)
        return bug

    def get_all(self):
        return self.db

    def get_by_id(self, bug_id):
        for bug in self.db:
            if bug["id"] == bug_id:
                return bug
        return None

    def update_status(self, bug_id, status):
        bug = self.get_by_id(bug_id)
        if bug:
            bug["status"] = status
        return bug
```

### View (`views.py`)

```python
class BugView:
    @staticmethod
    def render_list(bugs):
        if not bugs:
            return "<h2>No bugs found</h2>"
        html = "<ul>"
        for bug in bugs:
            html += f"<li>[{bug['id']}] {bug['title']} - {bug['status']}</li>"
        html += "</ul>"
        return html

    @staticmethod
    def render_detail(bug):
        if not bug:
            return "<h2>Bug not found</h2>"
        return (
            f"<h2>{bug['title']}</h2>"
            f"<p>{bug['description']}</p>"
            f"<p>Severity: {bug['severity']} | Status: {bug['status']}</p>"
        )

    @staticmethod
    def render_form():
        return """
        <form method="POST">
            Title: <input name="title"><br>
            Description: <textarea name="description"></textarea><br>
            Severity: <select name="severity">
                <option>Critical</option>
                <option>Major</option>
                <option>Minor</option>
            </select><br>
            <button type="submit">Submit</button>
        </form>
        """
```

### Controller (`controllers.py`)

```python
class BugController:
    def __init__(self, model, view):
        self.model = model
        self.view = view

    def list_bugs(self):
        bugs = self.model.get_all()
        return self.view.render_list(bugs)

    def show_bug(self, bug_id):
        bug = self.model.get_by_id(bug_id)
        return self.view.render_detail(bug)

    def create_bug(self, title, description, severity):
        bug = self.model.create(title, description, severity)
        return self.view.render_detail(bug)

    def show_create_form(self):
        return self.view.render_form()
```

### Application (`app.py`)

```python
class Application:
    def __init__(self, controller):
        self.controller = controller

    def handle_request(self, method, path, params=None):
        if path == "/" and method == "GET":
            return self.controller.list_bugs()
        elif path == "/create" and method == "GET":
            return self.controller.show_create_form()
        elif path == "/create" and method == "POST":
            return self.controller.create_bug(
                params["title"], params["description"], params["severity"]
            )
        elif path.startswith("/bug/") and method == "GET":
            bug_id = int(path.split("/")[-1])
            return self.controller.show_bug(bug_id)
        return "<h1>404 Not Found</h1>"
```

---

## MVC vs Similar Patterns

| Pattern | Description |
|---------|-------------|
| **MVC** | Controller handles input, Model is business logic, View is output. |
| **MVP** | Presenter handles all UI logic; View is passive. |
| **MVVM** | ViewModel exposes data bindings; View observes changes automatically. |
| **MTV** | Django's variant: Model-Template-View (Template = View, View = Controller). |

---

## Python Web Frameworks Using MVC

| Framework | MVC Mapping |
|-----------|------------|
| **Django** | Model = Model, Template = View, View = Controller (officially MTV) |
| **Flask** | Flexible — developer chooses structure |
| **Pyramid** | Explicit MVC support |
| **TurboGears** | Full-stack MVC |

---

## Summary

| Component | Role | Changes |
|-----------|------|---------|
| **Model** | Business logic, data, rules | Least frequently |
| **View** | Presentation, UI rendering | Most frequently |
| **Controller** | Mediates between Model and View | Moderately |

MVC's core strength is **separation of concerns** — it enables parallel development, independent testing, and long-term maintainability.
