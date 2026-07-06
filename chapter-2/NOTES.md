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