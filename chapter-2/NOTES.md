# Design Patterns - Making a choice

## Design Patterns

- **Definition**: A way to organize a solution to a given problem, not about specific algorithms, but about code structure, class granularity, and object creation.
- **Origin**: Gained traction from *Design Patterns: Elements of Reusable Object-Oriented Software* (1994), still the de facto reference.
- **Elements of a design pattern**:
  - **Problem statement:** describes what to solve, scope, constraints, and component communication.
  - **Solution:** abstract design of class hierarchies, object creation, relationships, and communication; generic enough to apply to a class of problems.
  - **Consequences:** space/time trade-offs that must be justified; can impact reusability, flexibility, and reveal language implementation barriers.
- **Choice factors**: Pattern selection depends on developer interpretation, programming language constraints, project deadlines, etc. No single pattern fits every problem.


### Classification of Design Patterns

- **Three major categories** per *Design Patterns: Elements of Reusable Object-Oriented Software*:
  - **Creational patterns:** define how objects are created to decouple code from specific object presence; isolate creation logic. Examples: Singleton, Factory.
  - **Structural patterns:** describe how classes and objects compose into larger structures; focus on composing objects (not interfaces/implementations) to realize new functionality. Example: Proxy.
  - **Behavioral patterns:** describe algorithms, object responsibilities, and inter-object communication. Examples: Chain of Responsibility, Observer, Visitor.
- **Patterns can be combined**: A particular pattern may complement another; choice depends entirely on application demands.


### Defining the choice of design patterns

- **Characteristics to consider when choosing a design pattern (esp. in Python)**:
  - **Principle of least astonishment:** the pattern's behavior should not surprise the user.
  - **Reduced coupling:** minimize interdependence between components for easier maintenance.
  - **Focus on simplicity:** prefer a simple solution to the stated problem over a generalized one that adds unused functionality.
  - **Avoid duplication:** keep logic in one place so changes only need to be made at a single point.


### Object-oriented Python

- **OOP definition**: Organizing code around objects, their properties, and behavior — not around methods.
- **Class**: The basic building block that groups logically related entities into a single unit; instances are created as class objects and manipulated via public interfaces.
- **Python's OOP differs** from C++/Java, affecting how design patterns are implemented.

#### Basic OOP principles

A language must support encapsulation, polymorphism, composition, and inheritance to be considered OOP. Python supports these but does so differently due to its loosely typed nature.

##### Encapsulation

- Restricts access to class members through public interfaces; we work with *what* an object does, not *how* it does it.
- **Not strictly enforced in Python** — no `private`/`public`/`protected` access modifiers.
- Python uses **name mangling** (prefix `__` to a property name) to restrict direct access. Example:
  - `__name = None` → accessing `obj.__name` raises `AttributeError`.

##### Composition

- Expresses a **relationship** between objects by making one object an attribute of another.
- Python supports this naturally — objects can be built and assigned as attributes of other objects. Example: a `WatchDog` object has a `MessageHandler` object as an attribute.

##### Inheritance

- Creates **hierarchies** from the most general (base class) to the most specific (child class).
- Python supports **multiple** and **multilevel** inheritance (like C++), but **no access modifiers** on inheritance.
- Example: `class Bug(Request):` — `Bug` is the child of `Request`; the child constructor runs, then the parent constructor via `super().__init__()`.
- All Python classes implicitly inherit from `object`.

##### Multiple inheritance in Python

- A class can inherit from multiple parent classes: `class C(A, B):`
- Without `super()`, only the derived class constructor runs.
- With `super().__init__()` in all classes, the **method resolution order (MRO)** determines call sequence.

##### Method resolution order in multiple inheritance

- `super()` in the derived class resolves to the **first inherited class**.
- When **all classes** include `super().__init__()`, constructors are called in inheritance order (e.g., `C → A → B` for `class C(A, B)`).
- Becomes complex when constructors take parameters — tightly coupling all classes defeats inheritance's purpose. Use **mixins** instead.

##### Utilizing mixins

- Mixins are **small, reusable classes** not meant to be instantiated independently, but to provide specific extra functionality via multiple inheritance.
- They keep logic in one place and avoid code duplication.
- Example: `class Bug(Request, JSONMixin):` — the `Bug` class gains `return_json()` without rewriting it.
- Widely used in frameworks like Django.

#### Abstract base classes

- Contain **method declarations only** (no implementation); act as base classes that enforce derived classes to implement declared methods.
- Python **does not enforce** this by default — a derived class can omit implementation without error.
- The **`abc` module** (`ABC` class and `@abstractmethod` decorator) provides enforcement:
  - `class AbstractUser(ABC):` with `@abstractmethod` methods.
  - Instantiating the abstract class raises `TypeError`.
  - Derived classes **must** implement all abstract methods or they cannot be instantiated either.
- Provides a **template** that child classes must follow.

#### Metaclasses

- In Python, **everything is an object** — including classes. Classes are instances of the `type` class; `isinstance(A, type)` returns `True`.
- A **metaclass** is a class whose instances are classes (i.e., it inherits from `type`).
- Metaclasses control **how classes are created** — the `__init__` method of a metaclass receives the class object, its name, bases, and property dictionary.
- Example: `LoggerMeta(type)` validates class properties at definition time (e.g., ensuring `HANDLER_*` properties are callable), raising `AttributeError` if validation fails.
- Used for **advanced scenarios**: generating class properties dynamically, tracking instance counts, etc. Most problems solvable without metaclasses using simpler approaches.




## The Singleton Pattern

- **Purpose**: Ensures a class has only **one instance** throughout the application, controlling access to shared resources (e.g., database connections, log files, crash handlers).
- **Typical approach in other languages**: Make the constructor private + a static method to return the same instance.
- **Python approach**: Metaclasses — since Python has no private constructors, we use a metaclass with a `_instance_registry` dict and override `__call__` to return the cached instance.

### The `__call__` magic method

- `__init__` in a metaclass runs **when the class is defined** (interpreter finishes parsing the class body).
- `__call__` in a metaclass runs **when an instance of the class is created** (i.e., when you call `MyClass()`).
- This makes `__call__` the perfect hook for Singleton: before creating a new instance, check if one already exists in the registry; if so, return it instead.

## The Factory Pattern

- **Purpose**: Dynamically instantiate classes based on runtime input — defers object creation until an input is received.
- **Static approach**: A dictionary mapping keys to classes; a factory method checks the dict and instantiates the matching class (e.g., `HTMLForm.add_entity` maps `"button"` → `Button`).
- **Dynamic approach** (more Pythonic): Use `importlib.import_module` to load modules by name at runtime and `getattr` to retrieve the class — no hardcoded mapping needed.
- **Use cases**:
  - When you don't know in advance which class to instantiate.
  - When future changes should not require modifying the factory class.
- **Benefit**: Keeps object creation logic segregated from class implementation.



## Model-View-Controller Pattern

![MVC Flow Diagram](../images/MVC-figure1.png)

- **Overview**: User → Request → Controller → Model (business logic / data) → Controller → View → Response → User.
- **Purpose**: Separates presentation logic from business logic, reducing coupling at the macro scale.
- **Advantages**:
  - Clear separation of concerns (presentation vs. business logic).
  - Improved code reuse (multiple views can use the same model).
  - Better unit testing (decoupled components can be tested independently).
  - Improved development workflow (changes to view don't affect model and vice versa).
- **Used widely** in web frameworks (Django, Rails, Spring) and GUI applications.

### Controller

- Acts as an **intermediary** between Model and View.
- **Responsibilities**:
  - Intercept requests and decide which Model and View to invoke.
  - Execute the Model to run business logic / retrieve data.
  - Execute the View with data from the Model to generate the response.
  - Manipulate the Model based on user interaction with the View.

### Model

- Contains the **business logic** of the application — not just a database.
- **Responsibilities**:
  - Provide methods to access and modify data (DB, filesystem, etc.).
  - Decouple presentation logic from business logic.
  - Provide persistence for the application's data.
  - Provide a consistent interface for data access.
- Does **not** concern itself with how data is presented.

### View

- Responsible for **presenting data** to the user (presentation logic only).
- **Responsibilities**:
  - Display data stored / retrieved by the Model.
  - Provide an interface for the user to interact with / modify the Model.
  - Optionally cache the presentation state to accelerate display.
- Changes **frequently** based on UI/UX requirements, independent of the Model.