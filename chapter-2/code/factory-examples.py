"""
Factory Pattern — Playground
=============================
Run any section independently. All code is self-contained.
"""


# ==============================================================================
# 1. FACTORY — Basic Dictionary Approach
# ==============================================================================

def demo_static_factory():
    print("=" * 60)
    print("1. STATIC FACTORY (Dictionary Mapping)")
    print("=" * 60)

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

    class Text(HTMLFormEntity):
        def __init__(self, id, name):
            super().__init__(id, name)
            self.type = "text"

        def render(self):
            return '<input id="{}" name="{}" type="text" />'.format(self.id, self.name)

    class Checkbox(HTMLFormEntity):
        def __init__(self, id, name):
            super().__init__(id, name)
            self.type = "checkbox"

        def render(self):
            return '<input id="{}" name="{}" type="checkbox" />'.format(self.id, self.name)

    class HTMLForm:
        _elements = {
            "button": Button,
            "text": Text,
            "checkbox": Checkbox,
        }

        def __init__(self, id, name, action, method):
            self.id = id
            self.name = name
            self.action = action
            self.method = method
            self.elements = []

        def add_entity(self, entity_type, id, name):
            if entity_type in self._elements:
                self.elements.append(self._elements[entity_type](id, name))
            else:
                raise ValueError(f"Unknown element type: {entity_type}")

        def render(self):
            rendered = "\n  ".join(e.render() for e in self.elements)
            return (
                '<form id="{0}" name="{1}" action="{2}" method="{3}">\n'
                "  {4}\n"
                "</form>"
            ).format(self.id, self.name, self.action, self.method, rendered)

    form = HTMLForm("login", "LoginForm", "/login", "POST")
    form.add_entity("text", "username", "Username")
    form.add_entity("text", "password", "Password")
    form.add_entity("checkbox", "remember", "Remember me")
    form.add_entity("button", "submit", "Log in")

    print(form.render())


# ==============================================================================
# 2. FACTORY — Simple Registry Pattern
# ==============================================================================

def demo_registry_factory():
    print("\n" + "=" * 60)
    print("2. REGISTRY-BASED FACTORY")
    print("=" * 60)

    class FormElement:
        """Base class with a registry for self-registering subclasses."""
        _registry = {}

        def __init_subclass__(cls, **kwargs):
            super().__init_subclass__(**kwargs)
            # Auto-register subclasses by lowercase name
            FormElement._registry[cls.__name__.lower()] = cls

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

    class Form:
        def __init__(self, action, method):
            self.action = action
            self.method = method
            self.elements = []

        def add_element(self, element_type, id, name):
            if element_type in FormElement._registry:
                self.elements.append(FormElement._registry[element_type](id, name))
            else:
                raise ValueError(f"Unknown element type: {element_type}")

        def render(self):
            rendered = "\n  ".join(e.render() for e in self.elements)
            return (
                f'<form action="{self.action}" method="{self.method}">\n'
                f"  {rendered}\n"
                f"</form>"
            )

    print(f"Registered elements: {list(FormElement._registry.keys())}")

    form = Form("/signup", "POST")
    form.add_element("text", "email", "Email")
    form.add_element("text", "password", "Password")
    form.add_element("checkbox", "terms", "Accept Terms")
    form.add_element("button", "submit", "Sign Up")

    print(form.render())


# ==============================================================================
# 3. FACTORY — Dynamic importlib Example (self-contained)
# ==============================================================================

def demo_dynamic_factory():
    print("\n" + "=" * 60)
    print("3. DYNAMIC FACTORY (Simulated importlib)")
    print("=" * 60)

    # We simulate modules by dynamically creating them in sys.modules
    import sys
    from importlib import import_module

    # Create simulated modules
    class Button:
        def __init__(self, id, name):
            self.id = id
            self.name = name
        def render(self):
            return f'<input id="{self.id}" name="{self.name}" type="button" />'

    class Text:
        def __init__(self, id, name):
            self.id = id
            self.name = name
        def render(self):
            return f'<input id="{self.id}" name="{self.name}" type="text" />'

    class Checkbox:
        def __init__(self, id, name):
            self.id = id
            self.name = name
        def render(self):
            return f'<input id="{self.id}" name="{self.name}" type="checkbox" />'

    class Submit:
        def __init__(self, id, name):
            self.id = id
            self.name = name
        def render(self):
            return '<input id="{}" name="{}" type="submit" value="{}" />'.format(
                self.id, self.name, self.name
            )

    # Add to a simulated package
    elements_pkg = type(sys)("elements")
    elements_pkg.button = type(sys)("button")
    elements_pkg.button.Button = Button
    elements_pkg.text = type(sys)("text")
    elements_pkg.text.Text = Text
    elements_pkg.checkbox = type(sys)("checkbox")
    elements_pkg.checkbox.Checkbox = Checkbox
    elements_pkg.submit = type(sys)("submit")
    elements_pkg.submit.Submit = Submit
    sys.modules["elements"] = elements_pkg
    sys.modules["elements.button"] = elements_pkg.button
    sys.modules["elements.text"] = elements_pkg.text
    sys.modules["elements.checkbox"] = elements_pkg.checkbox
    sys.modules["elements.submit"] = elements_pkg.submit

    class DynamicForm:
        def __init__(self, action, method):
            self.action = action
            self.method = method
            self.elements = []

        def add_element(self, element_type, id, name):
            module = import_module(f"elements.{element_type}")
            cls_name = element_type.capitalize()
            cls = getattr(module, cls_name)
            self.elements.append(cls(id, name))

        def render(self):
            rendered = "\n  ".join(e.render() for e in self.elements)
            return (
                f'<form action="{self.action}" method="{self.method}">\n'
                f"  {rendered}\n"
                f"</form>"
            )

    print(f"Available modules: {[k for k in sys.modules if k.startswith('elements.')]}")

    form = DynamicForm("/search", "GET")
    form.add_element("text", "query", "Search Query")
    form.add_element("submit", "search-btn", "Search")

    print(form.render())

    # Adding a new element type is as simple as creating a new module
    # No modification to DynamicForm needed!


# ==============================================================================
# 4. FACTORY — Real-World: Payment Processor
# ==============================================================================

def demo_payment_factory():
    print("\n" + "=" * 60)
    print("4. REAL-WORLD: PAYMENT PROCESSOR FACTORY")
    print("=" * 60)

    from abc import ABC, abstractmethod

    class PaymentProcessor(ABC):
        @abstractmethod
        def pay(self, amount):
            pass

        @abstractmethod
        def refund(self, transaction_id):
            pass

    class CreditCard(PaymentProcessor):
        def __init__(self, card_number, expiry, cvv):
            self.card_number = card_number
            self.expiry = expiry
            self.cvv = cvv

        def pay(self, amount):
            print(f"  [CreditCard] Charging ${amount:.2f} to card {self.card_number[-4:]}")
            return f"CC-TXN-{hash(amount)}"

        def refund(self, transaction_id):
            print(f"  [CreditCard] Refunding transaction {transaction_id}")
            return True

    class PayPal(PaymentProcessor):
        def __init__(self, email):
            self.email = email

        def pay(self, amount):
            print(f"  [PayPal] Processing ${amount:.2f} from {self.email}")
            return f"PP-TXN-{hash(amount)}"

        def refund(self, transaction_id):
            print(f"  [PayPal] Refunding transaction {transaction_id}")
            return True

    class Bitcoin(PaymentProcessor):
        def __init__(self, wallet_address):
            self.wallet_address = wallet_address

        def pay(self, amount):
            print(f"  [Bitcoin] Sending ${amount:.2f} to {self.wallet_address[:12]}...")
            return f"BTC-TXN-{hash(amount)}"

        def refund(self, transaction_id):
            print(f"  [Bitcoin] Refunding transaction {transaction_id}")
            return True

    class PaymentFactory:
        _processors = {
            "credit_card": CreditCard,
            "paypal": PayPal,
            "bitcoin": Bitcoin,
        }

        @classmethod
        def create(cls, method, **kwargs):
            if method not in cls._processors:
                raise ValueError(f"Unsupported payment method: {method}")
            return cls._processors[method](**kwargs)

        @classmethod
        def register(cls, name, processor_class):
            """Allow adding new payment methods at runtime."""
            cls._processors[name] = processor_class

    # Usage
    print("Creating payment processors via factory:")

    card = PaymentFactory.create("credit_card",
                                  card_number="4111-1111-1111-1111",
                                  expiry="12/28",
                                  cvv="123")
    txn1 = card.pay(99.99)
    card.refund(txn1)

    print()

    paypal = PaymentFactory.create("paypal", email="user@example.com")
    txn2 = paypal.pay(49.99)

    print()

    btc = PaymentFactory.create("bitcoin", wallet_address="1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa")
    txn3 = btc.pay(0.005)

    print()

    # Register a new payment method at runtime
    class ApplePay(PaymentProcessor):
        def __init__(self, device_id):
            self.device_id = device_id

        def pay(self, amount):
            print(f"  [ApplePay] Processing ${amount:.2f} from device {self.device_id}")
            return f"AP-TXN-{hash(amount)}"

        def refund(self, transaction_id):
            print(f"  [ApplePay] Refunding {transaction_id}")
            return True

    PaymentFactory.register("apple_pay", ApplePay)
    apple = PaymentFactory.create("apple_pay", device_id="DEVICE-001")
    txn4 = apple.pay(129.99)

    print(f"\n  Supported methods: {list(PaymentFactory._processors.keys())}")


# ==============================================================================
# 5. FACTORY — With Validation and Error Handling
# ==============================================================================

def demo_factory_with_validation():
    print("\n" + "=" * 60)
    print("5. FACTORY WITH VALIDATION")
    print("=" * 60)

    class Shape:
        def draw(self):
            raise NotImplementedError

        @staticmethod
        def validate(**kwargs):
            """Override in subclasses to validate parameters."""
            return True

    class Circle(Shape):
        def __init__(self, radius):
            self.radius = radius

        def draw(self):
            area = 3.14159 * self.radius ** 2
            return f"  Drawing circle with radius={self.radius}, area={area:.2f}"

        @staticmethod
        def validate(**kwargs):
            if "radius" not in kwargs:
                raise ValueError("Circle requires 'radius'")
            if kwargs["radius"] <= 0:
                raise ValueError("Circle radius must be positive")

    class Rectangle(Shape):
        def __init__(self, width, height):
            self.width = width
            self.height = height

        def draw(self):
            return f"  Drawing rectangle {self.width}x{self.height}, area={self.width * self.height}"

        @staticmethod
        def validate(**kwargs):
            if "width" not in kwargs or "height" not in kwargs:
                raise ValueError("Rectangle requires 'width' and 'height'")
            if kwargs["width"] <= 0 or kwargs["height"] <= 0:
                raise ValueError("Rectangle dimensions must be positive")

    class Triangle(Shape):
        def __init__(self, base, height):
            self.base = base
            self.height = height

        def draw(self):
            area = 0.5 * self.base * self.height
            return f"  Drawing triangle base={self.base}, height={self.height}, area={area}"

        @staticmethod
        def validate(**kwargs):
            if "base" not in kwargs or "height" not in kwargs:
                raise ValueError("Triangle requires 'base' and 'height'")

    class ShapeFactory:
        _shapes = {
            "circle": Circle,
            "rectangle": Rectangle,
            "triangle": Triangle,
        }

        @classmethod
        def create(cls, shape_type, **kwargs):
            if shape_type not in cls._shapes:
                raise ValueError(f"Unknown shape: {shape_type}. "
                                 f"Available: {list(cls._shapes.keys())}")

            # Validate parameters before creating
            shape_class = cls._shapes[shape_type]
            shape_class.validate(**kwargs)

            return shape_class(**kwargs)

    # Valid shapes
    shapes_data = [
        ("circle", {"radius": 5}),
        ("rectangle", {"width": 10, "height": 4}),
        ("triangle", {"base": 6, "height": 3}),
    ]

    for shape_type, params in shapes_data:
        try:
            shape = ShapeFactory.create(shape_type, **params)
            print(shape.draw())
        except (ValueError, TypeError) as e:
            print(f"  Error creating {shape_type}: {e}")
        except Exception as e:
            print(f"  Unexpected error creating {shape_type}: {e}")

    # Invalid shape
    print()
    try:
        ShapeFactory.create("circle", radius=-1)
    except ValueError as e:
        print(f"  Correctly rejected invalid circle: {e}")

    # Unknown shape
    try:
        ShapeFactory.create("hexagon", side=5)
    except ValueError as e:
        print(f"  Correctly rejected unknown shape: {e}")


# ==============================================================================
# 6. FACTORY — Class Registration via Decorator
# ==============================================================================

def demo_decorator_registration():
    print("\n" + "=" * 60)
    print("6. FACTORY WITH DECORATOR REGISTRATION")
    print("=" * 60)

    class PluginFactory:
        _plugins = {}

        @classmethod
        def register(cls, name):
            """Decorator to register a plugin class."""
            def decorator(plugin_cls):
                cls._plugins[name] = plugin_cls
                return plugin_cls
            return decorator

        @classmethod
        def create(cls, name, **kwargs):
            if name not in cls._plugins:
                raise ValueError(f"Unknown plugin: {name}")
            return cls._plugins[name](**kwargs)

        @classmethod
        def list_plugins(cls):
            return list(cls._plugins.keys())

    # Register plugins using decorator — no hardcoded mapping
    @PluginFactory.register("json")
    class JSONExporter:
        def __init__(self, indent=2):
            self.indent = indent

        def export(self, data):
            import json
            return json.dumps(data, indent=self.indent)

    @PluginFactory.register("csv")
    class CSVExporter:
        def __init__(self, delimiter=","):
            self.delimiter = delimiter

        def export(self, data):
            import csv
            import io
            output = io.StringIO()
            if data:
                writer = csv.DictWriter(output, fieldnames=data[0].keys(),
                                        delimiter=self.delimiter)
                writer.writeheader()
                writer.writerows(data)
            return output.getvalue()

    @PluginFactory.register("xml")
    class XMLExporter:
        def __init__(self, root_name="root"):
            self.root_name = root_name

        def export(self, data):
            parts = [f"<{self.root_name}>"]
            for item in data:
                parts.append("  <item>")
                for key, value in item.items():
                    parts.append(f"    <{key}>{value}</{key}>")
                parts.append("  </item>")
            parts.append(f"</{self.root_name}>")
            return "\n".join(parts)

    print(f"Available plugins: {PluginFactory.list_plugins()}")

    sample_data = [
        {"name": "Alice", "age": 30, "role": "Admin"},
        {"name": "Bob", "age": 25, "role": "User"},
    ]

    for fmt in ["json", "csv", "xml"]:
        print(f"\n--- {fmt.upper()} Export ---")
        exporter = PluginFactory.create(fmt)
        print(exporter.export(sample_data))


# ==============================================================================
# RUN ALL DEMOS
# ==============================================================================

if __name__ == "__main__":
    demo_static_factory()
    demo_registry_factory()
    demo_dynamic_factory()
    demo_payment_factory()
    demo_factory_with_validation()
    demo_decorator_registration()
