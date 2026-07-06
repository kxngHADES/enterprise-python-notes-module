# Object-Oriented Python

Object-oriented programming (OOP) organizes code around **objects**, their **properties**, and their **behavior** — rather than around methods/functions. An object represents a logical entity (e.g., animal, vehicle, furniture) and contains properties (attributes) and behaviors (methods).

A **class** is the basic building block that groups logically related entities into a single unit. When we need to work with this unit, we create an **instance** (object) and manipulate it through the public interfaces exposed by the object.

Python's OOP model differs significantly from C++ or Java, and these differences affect how design patterns are implemented.

---

## Basic OOP Principles

A language must support **encapsulation**, **polymorphism**, **composition**, and **inheritance** to be considered object-oriented. Python supports all of these, but does so differently due to its **loosely typed** nature.

---

### Encapsulation

Encapsulation restricts access to a class's members through **public interfaces** — we work with *what* an object does, not *how* it does it internally.

Python does **not** strictly enforce encapsulation — there are no `private`, `public`, or `protected` access modifiers. Instead, it uses **name mangling**: prefixing a property name with `__` (double underscores) makes it harder to access from outside the class.

```python
class PyOOP:
    __name = None

    def __init__(self, name):
        self.__name = name

    def get_name(self):
        return self.__name

pobj = PyOOP('Joe')
# print(pobj.__name)  # AttributeError: 'PyOOP' object has no attribute '__name'
print(pobj.get_name())  # 'Joe'
```

Note: Name mangling is a **convention**, not a security mechanism. The attribute is still accessible as `_PyOOP__name`:

```python
print(pobj._PyOOP__name)  # 'Joe' -- still accessible if you know the mangled name
```

---

### Composition

Composition expresses a **"has-a"** relationship between objects by making one object an attribute of another.

```python
class MessageHandler:
    __message_type = ['Error', 'Information', 'Warning', 'Debug']

    def __init__(self, date_format):
        self.date_format = date_format

    def new_message(self, message, message_code, message_type='Information'):
        if message_type not in self.__message_type:
            raise Exception("Unable to handle the message type")
        msg = "[{}] {}: {}".format(message_type, message_code, message)
        return msg


class WatchDog:
    def __init__(self, message_handler, debug=False):
        # Composition: message_handler is an attribute of WatchDog
        self.message_handler = message_handler
        self.debug = debug

    def new_message(self, message, message_code, message_type):
        try:
            msg = self.message_handler.new_message(message, message_code, message_type)
            return msg
        except Exception:
            print("Unable to handle the message type")
            return None


message_handler = MessageHandler('%Y-%m-%d')
watchdog = WatchDog(message_handler)

print(watchdog.new_message("Server started", "INF001", "Information"))
print(watchdog.new_message("Disk full", "ERR001", "Error"))
```

The `WatchDog` **has-a** `MessageHandler` — it delegates the messaging responsibility to its composed component.

> In short one class has an instance variable that holds a reference to an object of another class
> so this has this instead of this is part of this

---

### Inheritance

Inheritance creates **"is-a"** hierarchies from the most general (base class) to the most specific (child class). Python supports both **single** and **multiple** inheritance.

```python
class Request:
    def __init__(self, title, description, is_private=False):
        self.title = title
        self.description = description
        self.is_private = is_private

    def get_request(self):
        return {
            'title': self.title,
            'description': self.description,
            'is_private': self.is_private
        }


class Bug(Request):  # Bug is-a Request
    def __init__(self, title, description, affected_release, severity, is_private):
        self.affected_release = affected_release
        self.severity = severity
        super().__init__(title, description, is_private)

    def get_bug(self):
        return {
            'title': self.title,
            'description': self.description,
            'severity': self.severity,
            'affected_release': self.affected_release,
            'is_private': self.is_private
        }


bug = Bug("Login fails", "User cannot log in with valid credentials", "v2.1", "Critical", False)
print(bug.get_bug())
print(bug.get_request())  # Inherited from Request
```

**Key points:**
- `Bug` is the **child class** of `Request`
- `super().__init__()` calls the parent constructor
- All Python classes implicitly inherit from `object`

```python
print(isinstance(bug, Request))  # True
print(isinstance(bug, object))   # True
```
<br/>

> `super().__init__()` is just the constructor so the child has access to parents attributes
> We can create a child class without `super().__init__()` but we wont have access to the parent attributes

<br/>

```python
class Parent:
	def __init__(self):
		self.family_name = "Smith"

class Child(Parent):
	def __init__(self, first_name: str):
		# 1. Call the parent constructor to set up 'family_name'
		super().__init__() 
		# 2. Set up child-specific attributes
		self.first_name = first_name

kid = Child("Jane")
print(kid.first_name)    # Works: Jane
print(kid.family_name)   # Works: Smith (Inherited successfully)
```

> Sometime we use `super().method()` if a child class overrides a parent class method BUT we still want to run the parent classes is method of the overriden method

```python
class Employee:
	def __init__(self, name: str, salary: float):
		self.name = name
		self.salary = salary

	def get_pay_details(self) -> str:
		return f"{self.name} earns ${self.salary:.2f}"

class Manager(Employee):
	def __init__(self, name: str, salary: float, bonus: float):
		super().__init__(name, salary)
		self.bonus = bonus

	# Overriding the parent method
	def get_pay_details(self) -> str:
		# 1. Use super() to get the parent's standard string
		base_details = super().get_pay_details()
		# 2. Add Manager-specific logic to it
		return f"{base_details} plus a bonus of ${self.bonus:.2f}"

# Usage
mgr = Manager("Alice", 90000, 15000)
print(mgr.get_pay_details())
# Output: Alice earns $90000.00 plus a bonus of $15000.00
```
---

### Multiple Inheritance

Python allows a class to inherit from **multiple** parent classes.

```python
class A:
    def __init__(self):
        print("Class A")

class B:
    def __init__(self):
        print("Class B")

class C(A, B):
    def __init__(self):
        print("Class C")
        super().__init__()


obj = C()
# Output:
# Class C
# Class A
```

Without `super()`, only the derived class constructor runs. With `super().__init__()` in all classes, the **Method Resolution Order (MRO)** determines the call sequence.

```python
class Employee:
	"""Parent Class 1: Handles base corporate employee details."""
	def __init__(self, name: str, base_allowance: float, **kwargs):
		# pass remaining kwargs up the chain
		super().__init__(**kwargs)  
		self.name = name
		self.base_allowance = base_allowance

	def get_allowance_stub(self) -> str:
		return f"{self.name} receives a corporate allowance of ${self.base_allowance:.2f}"


class ServiceProvider:
	"""Parent Class 2: Handles hourly contractor billing details."""
	def __init__(self, hourly_rate: float, hours_worked: int, **kwargs):
		# pass remaining kwargs up the chain
		super().__init__(**kwargs)  
		self.hourly_rate = hourly_rate
		self.hours_worked = hours_worked

	def get_invoice_stub(self) -> str:
		billing = self.hourly_rate * self.hours_worked
		return f"Services billed: {self.hours_worked} hours @ ${self.hourly_rate:.2f}/hr (${billing:.2f})"


class Consultant(Employee, ServiceProvider):
	"""Child Class: Inherits from both Employee AND ServiceProvider."""
	def __init__(self, name: str, base_allowance: float, hourly_rate: float, hours_worked: int):
		# Forwarding arguments to both parent classes using kwargs
		super().__init__(
			name=name, 
			base_allowance=base_allowance, 
			hourly_rate=hourly_rate, 
			hours_worked=hours_worked
		)

	def calculate_total_payout(self) -> float:
		# Combines things inherited from both parents
		contract_pay = self.hourly_rate * self.hours_worked
		return contract_pay + self.base_allowance

	def generate_pay_slip(self) -> str:
		# Accessing methods directly from both parent classes
		line1 = self.get_allowance_stub()
		line2 = self.get_invoice_stub()
		total = self.calculate_total_payout()
		return f"--- PAY SLIP ---\n{line1}\n{line2}\nTotal Payout: ${total:.2f}\n----------------"


# Usage
consultant = Consultant(name="Alex", base_allowance=500.00, hourly_rate=75.00, hours_worked=40)
print(consultant.generate_pay_slip())
```

---

### Method Resolution Order (MRO)

MRO determines the order in which parent classes are searched when calling methods or accessing attributes.

```python
class A:
    def __init__(self):
        print("Class A")
        super().__init__()

class B:
    def __init__(self):
        print("Class B")
        super().__init__()

class C(A, B):
    def __init__(self):
        print("Class C")
        super().__init__()


obj = C()
# Output:
# Class C
# Class A
# Class B
```

The MRO follows the **C3 linearization algorithm** and can be inspected:

```python
print(C.__mro__)
# (<class 'C'>, <class 'A'>, <class 'B'>, <class 'object'>)
```

**Important**: When constructors take parameters, things get complicated because every `super().__init__()` call in the chain must accept compatible arguments. This can lead to tight coupling. The solution is to use **mixins**.

---

### Mixins

Mixins are **small, reusable classes** not meant to be instantiated independently. They provide specific extra functionality through multiple inheritance — like adding ingredients to a base recipe.

```python
import json


class JSONMixin:
    """A mixin that adds JSON serialization capability."""
    def return_json(self, data):
        try:
            json_data = json.dumps(data, indent=2)
            return json_data
        except TypeError:
            print("Unable to parse the data into JSON")
            return None


class Request:
    def __init__(self, title, description, is_private=False):
        self.title = title
        self.description = description
        self.is_private = is_private

    def get_request(self):
        return {
            'title': self.title,
            'description': self.description,
            'is_private': self.is_private
        }


class Bug(Request, JSONMixin):  # Inherits from both Request and JSONMixin
    def __init__(self, title, description, affected_release, severity, is_private):
        self.affected_release = affected_release
        self.severity = severity
        super().__init__(title, description, is_private)

    def get_bug(self):
        return {
            'title': self.title,
            'description': self.description,
            'severity': self.severity,
            'affected_release': self.affected_release,
            'is_private': self.is_private
        }


bug = Bug("Login fails", "User cannot log in", "v2.1", "Critical", False)
print(bug.return_json(bug.get_bug()))
```

By simply inheriting `JSONMixin`, the `Bug` class gains the `return_json()` method without rewriting the logic. Mixins are widely used in frameworks like Django (e.g., `LoginRequiredMixin`, `PermissionRequiredMixin`).

---

### Abstract Base Classes

Abstract base classes contain **method declarations only** (no implementation). They serve as templates that **enforce** derived classes to provide implementations.

Python does **not** enforce abstraction by default:

```python
class AbstractUser:
    def return_data(self):
        pass

class User(AbstractUser):
    def __init__(self, username):
        self.username = username
        self.user_data = {}

    def return_username(self):
        return self.username

# This works fine even though return_data() is not implemented
user = User('joe')
print(user.return_username())  # 'joe'
```

To enforce abstraction, use the **`abc`** module:

```python
from abc import ABC, abstractmethod


class AbstractUser(ABC):
    @abstractmethod
    def return_data(self):
        pass


class User(AbstractUser):
    def __init__(self, username):
        self.username = username
        self.user_data = {}

    def return_username(self):
        return self.username

    def return_data(self):
        return self.user_data


# aUser = AbstractUser()  # TypeError! Can't instantiate abstract class
user = User('joe')
print(user.return_data())  # {}
```

**Key points:**
- Inherit from `ABC` (from the `abc` module)
- Decorate abstract methods with `@abstractmethod`
- Attempting to instantiate an abstract class raises `TypeError`
- Derived classes **must** implement all abstract methods

---

### Metaclasses

In Python, **everything is an object** — including classes themselves. A class is an instance of another class called **`type`**. Classes whose instances are classes are called **metaclasses**.

```python
class A:
    def __init__(self):
        print("Hello there from class A")

print(isinstance(A, type))  # True
```

Metaclasses control **how classes are created**. The `__init__` method of a metaclass receives the class object, its name, bases, and property dictionary, allowing you to validate or transform class definitions at creation time.

```python
class LoggerMeta(type):
    def __init__(cls, name, base, dct):
        for k in dct.keys():
            if k.startswith('HANDLER_'):
                if not callable(dct[k]):
                    raise AttributeError(f"{k} is not callable")
        super().__init__(name, base, dct)


def error_handler():
    print("error")

def warning_handler():
    print("warning")


class Log(metaclass=LoggerMeta):
    HANDLER_ERROR = error_handler
    HANDLER_WARN = warning_handler
    HANDLER_INFO = 'info_handler'  # This will raise AttributeError!

    def __init__(self):
        print("Logger class")

# Running this code raises:
# AttributeError: HANDLER_INFO is not callable
```

**How it works:**
1. `LoggerMeta` inherits from `type` (the base metaclass)
2. Its `__init__` iterates over the class dictionary
3. Any property starting with `HANDLER_` is checked to be callable
4. If not callable, `AttributeError` is raised **at class definition time**, preventing the class from being created

Metaclasses are powerful but rarely needed — most problems they solve can be handled with simpler approaches like decorators, class factories, or `__init_subclass__`.

---

## Summary

| Concept | Purpose | Python Specifics |
|---------|---------|-----------------|
| **Encapsulation** | Restrict access to internals | Name mangling (`__` prefix), no true private |
| **Composition** | "Has-a" relationships | Objects as attributes of other objects |
| **Inheritance** | "Is-a" hierarchies | Multiple + multilevel inheritance; no access modifiers |
| **MRO** | Method resolution order | C3 linearization; `super()` delegates to next in chain |
| **Mixins** | Reusable functionality | Small classes for multiple inheritance; not standalone |
| **ABCs** | Enforce method contracts | `abc.ABC` + `@abstractmethod` |
| **Metaclasses** | Control class creation | Inherit from `type`; `__init__` validates class at definition time |
