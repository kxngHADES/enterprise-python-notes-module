# The Factory Pattern

The Factory pattern is a **creational pattern** that provides a way to instantiate objects **dynamically** based on runtime input. Instead of hardcoding which class to create, a factory method decides which class to instantiate and returns the appropriate object.

## Why Use Factory?

- You **don't know in advance** which concrete class will be needed (e.g., user input determines the class).
- You want to **segregate object creation logic** from business logic.
- You want to add new classes **without modifying existing code** (Open/Closed Principle).
- You want to centralize object creation to avoid duplication.

---

## Static Factory (Dictionary Mapping)

The simplest approach: maintain a dictionary that maps identifiers to classes, and use a factory method to look up and instantiate the right one.

### Example: HTML Form Components

```python
from abc import ABC, abstractmethod


class HTMLFormEntity(ABC):
    def __init__(self, id, name):
        self.id = id
        self.name = name

    @abstractmethod
    def render(self):
        pass


class Button(HTMLFormEntity):
    def __init__(self, id, name):
        super().__init__(id, name)
        self.type = "button"

    def render(self):
        html = '<input id="{idx}" name="{name}" type="{itype}" />'
        return html.format(idx=self.id, name=self.name, itype=self.type)


class Text(HTMLFormEntity):
    def __init__(self, id, name):
        super().__init__(id, name)
        self.type = "text"

    def render(self):
        html = '<input id="{idx}" name="{name}" type="{itype}" />'
        return html.format(idx=self.id, name=self.name, itype=self.type)


class HTMLForm(HTMLFormEntity):
    __elements = {
        "button": Button,
        "text": Text,
    }

    def __init__(self, id, name, action, method):
        super().__init__(id, name)
        self.action = action
        self.method = method
        self.elements = []

    def add_entity(self, entity_type, id, name):
        if entity_type in self.__elements:
            self.elements.append(self.__elements[entity_type](id, name))

    def render(self):
        rendered_elements = "\n  ".join(e.render() for e in self.elements)
        return (
            '<form id="{id}" name="{name}" '
            'action="{action}" method="{method}">\n  '
            "{elements}\n"
            "</form>"
        ).format(
            id=self.id, name=self.name,
            action=self.action, method=self.method,
            elements=rendered_elements,
        )
```

**How it works:**
1. `__elements` maps string identifiers to concrete classes.
2. `add_entity` is the **factory method** — it looks up the identifier and instantiates the matching class.
3. New element types require modifying the `__elements` dictionary.

**Drawback:** Every time you add a new element type, you must modify the `HTMLForm` class.

---

## Dynamic Factory (Using `importlib`)

Python's dynamic nature allows a more flexible approach. Instead of a hardcoded dictionary, we use `importlib.import_module` to load modules by name at runtime and `getattr` to retrieve the class.

### Project Structure

```
bugzot/
  __init__.py
  form_elements/
    __init__.py
    button.py
    text.py
    checkbox.py
  factory.py
```

### Element Modules

```python
# form_elements/button.py
from abc import ABC, abstractmethod

class HTMLFormEntity(ABC):
    def __init__(self, id, name):
        self.id = id
        self.name = name

    @abstractmethod
    def render(self):
        pass

class Button(HTMLFormEntity):
    def __init__(self, id, name):
        super().__init__(id, name)
        self.type = "button"

    def render(self):
        return '<input id="{}" name="{}" type="button" />'.format(self.id, self.name)
```

```python
# form_elements/text.py
from .button import HTMLFormEntity

class Text(HTMLFormEntity):
    def __init__(self, id, name):
        super().__init__(id, name)
        self.type = "text"

    def render(self):
        return '<input id="{}" name="{}" type="text" />'.format(self.id, self.name)
```

```python
# form_elements/checkbox.py
from .button import HTMLFormEntity

class Checkbox(HTMLFormEntity):
    def __init__(self, id, name):
        super().__init__(id, name)
        self.type = "checkbox"

    def render(self):
        return '<input id="{}" name="{}" type="checkbox" />'.format(self.id, self.name)
```

### Dynamic Factory Class

```python
# factory.py
from importlib import import_module


class HTMLForm:
    def __init__(self, id, name, action, method):
        self.id = id
        self.name = name
        self.action = action
        self.method = method
        self.elements = []

    def add_entity(self, entity_type, id, name):
        # Dynamically import the module and get the class
        module_name = entity_type
        class_name = module_name.capitalize()
        module = import_module("." + module_name, package="bugzot.form_elements")
        cls = getattr(module, class_name)
        self.elements.append(cls(id, name))

    def render(self):
        rendered_elements = "\n  ".join(e.render() for e in self.elements)
        return (
            '<form id="{}" name="{}" action="{}" method="{}">\n  '
            "{}\n"
            "</form>"
        ).format(self.id, self.name, self.action, self.method, rendered_elements)
```

**How it works:**
1. `entity_type` is used as the **module name**.
2. `import_module` loads the module dynamically (e.g., `bugzot.form_elements.button`).
3. `getattr` retrieves the class (whose name is the capitalized module name, e.g., `Button`).
4. The class is instantiated and added to the elements list.

**Advantages:**
- Adding a new element type = just create a new module file — **no modification** to the factory.
- The factory is completely decoupled from the concrete classes.
- The class naming convention (`button` → `Button`) must be followed.

### Usage

```python
from bugzot.factory import HTMLForm

form = HTMLForm("login_form", "LoginForm", "/login", "POST")
form.add_entity("text", "username", "Username")
form.add_entity("text", "password", "Password")
form.add_entity("button", "submit", "Login")

print(form.render())
# Output:
# <form id="login_form" name="LoginForm" action="/login" method="POST">
#   <input id="username" name="Username" type="text" />
#   <input id="password" name="Password" type="text" />
#   <input id="submit" name="Login" type="button" />
# </form>
```

---

## Simplified Self-Contained Example

If you don't want the complexity of separate modules, here's a self-contained version using `importlib` with dummy modules:

```python
from importlib import import_module


# We'll simulate modules with a registry for self-contained examples
class FormElement:
    """Base class for form elements."""
    def render(self):
        raise NotImplementedError


class Button(FormElement):
    def __init__(self, id, name):
        self.id = id
        self.name = name

    def render(self):
        return f'<input id="{self.id}" name="{self.name}" type="button" />'


class Text(FormElement):
    def __init__(self, id, name):
        self.id = id
        self.name = name

    def render(self):
        return f'<input id="{self.id}" name="{self.name}" type="text" />'


class Checkbox(FormElement):
    def __init__(self, id, name):
        self.id = id
        self.name = name

    def render(self):
        return f'<input id="{self.id}" name="{self.name}" type="checkbox" />'


# Element registry (acts like a simple factory)
class Form:
    def __init__(self, action, method):
        self.action = action
        self.method = method
        self.elements = []

    def add_element(self, element_type, id, name):
        # Factory method using a registry
        registry = {
            "button": Button,
            "text": Text,
            "checkbox": Checkbox,
        }
        if element_type in registry:
            self.elements.append(registry[element_type](id, name))
        else:
            raise ValueError(f"Unknown element type: {element_type}")

    def render(self):
        rendered = "\n  ".join(e.render() for e in self.elements)
        return (
            f'<form action="{self.action}" method="{self.method}">\n'
            f"  {rendered}\n"
            f"</form>"
        )


# Usage
form = Form("/submit", "POST")
form.add_element("text", "name", "Full Name")
form.add_element("text", "email", "Email Address")
form.add_element("checkbox", "agree", "I agree")
form.add_element("button", "submit", "Submit")

print(form.render())
```

---

## Use Cases for Factory Pattern

| Scenario | Why Factory Helps |
|----------|------------------|
| **Plugin systems** | New plugins can be added without modifying the core application |
| **Database drivers** | Dynamically load the correct driver based on configuration |
| **UI components** | Render different widgets based on data types |
| **Parsers** | Select the right parser for different file formats (JSON, XML, CSV) |
| **Game development** | Spawn different enemy types based on level configuration |

---

## Benefits

- **Open/Closed Principle**: Add new types without modifying existing factory code.
- **Single Responsibility Principle**: Object creation is centralized in one place.
- **Code reuse**: The factory can be used throughout the application.
- **Testability**: Factories can be mocked or replaced in tests.

## Summary

| Concept | Detail |
|---------|--------|
| **What** | Dynamically instantiate classes based on runtime input |
| **Static approach** | Dictionary mapping identifiers to classes |
| **Dynamic approach** | `importlib.import_module` + `getattr` — no hardcoded mapping |
| **When to use** | Unknown class in advance; future extensibility needed |
| **Benefit** | Separates creation logic from business logic |
| **Trade-off** | Dynamic import can be harder to debug; naming conventions required |
