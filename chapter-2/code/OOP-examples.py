"""
Object-Oriented Python — Playground
====================================
Run any section independently. All code is self-contained.
"""

# ==============================================================================
# 1. ENCAPSULATION (Name Mangling)
# ==============================================================================

def demo_encapsulation():
    print("=" * 60)
    print("1. ENCAPSULATION (Name Mangling)")
    print("=" * 60)

    class PyOOP:
        __name = None

        def __init__(self, name):
            self.__name = name

        def get_name(self):
            return self.__name

    pobj = PyOOP('Joe')

    # Public access via getter
    print(f"Using getter: {pobj.get_name()}")  # Joe

    # Direct access fails
    try:
        print(pobj.__name)
    except AttributeError as e:
        print(f"Direct access fails: {e}")

    # But name mangling is NOT true private — you can still access it:
    print(f"Via mangled name: {pobj._PyOOP__name}")  # Joe


# ==============================================================================
# 2. COMPOSITION
# ==============================================================================

def demo_composition():
    print("\n" + "=" * 60)
    print("2. COMPOSITION")
    print("=" * 60)

    class MessageHandler:
        __message_type = ['Error', 'Information', 'Warning', 'Debug']

        def __init__(self, date_format):
            self.date_format = date_format

        def new_message(self, message, message_code, message_type='Information'):
            if message_type not in self.__message_type:
                raise Exception(f"Unable to handle message type: {message_type}")
            return "[{}] {}: {}".format(message_type, message_code, message)

    class WatchDog:
        def __init__(self, message_handler, debug=False):
            # Composition: WatchDog HAS-A MessageHandler
            self.message_handler = message_handler
            self.debug = debug

        def new_message(self, message, message_code, message_type):
            try:
                return self.message_handler.new_message(message, message_code, message_type)
            except Exception as e:
                print(f"Error: {e}")
                return None

    message_handler = MessageHandler('%Y-%m-%d')
    watchdog = WatchDog(message_handler)

    print(watchdog.new_message("Server started", "INF001", "Information"))
    print(watchdog.new_message("Disk full", "ERR001", "Error"))


# ==============================================================================
# 3. INHERITANCE
# ==============================================================================

def demo_inheritance():
    print("\n" + "=" * 60)
    print("3. INHERITANCE")
    print("=" * 60)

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

    class Bug(Request):  # Bug IS-A Request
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

    bug = Bug("Login fails", "User cannot log in with valid credentials",
              "v2.1", "Critical", False)

    print("Bug data:", bug.get_bug())
    print("Request data (inherited):", bug.get_request())
    print(f"isinstance(bug, Request): {isinstance(bug, Request)}")
    print(f"isinstance(bug, object):  {isinstance(bug, object)}")


# ==============================================================================
# 4. MULTIPLE INHERITANCE
# ==============================================================================

def demo_multiple_inheritance():
    print("\n" + "=" * 60)
    print("4. MULTIPLE INHERITANCE")
    print("=" * 60)

    class A:
        def __init__(self):
            print("  Class A")

    class B:
        def __init__(self):
            print("  Class B")

    class C(A, B):
        def __init__(self):
            print("  Class C")
            super().__init__()

    print("Creating C() with super() only in C:")
    obj = C()
    # Output: Class C, then Class A
    # super() in C resolves to A (first inherited class)

    print("\nMRO of C:", [c.__name__ for c in C.__mro__])


def demo_mro_full_chain():
    print("\n" + "-" * 40)
    print("Full MRO chain (super() in all classes):")

    class A:
        def __init__(self):
            print("  Class A")
            super().__init__()

    class B:
        def __init__(self):
            print("  Class B")
            super().__init__()

    class C(A, B):
        def __init__(self):
            print("  Class C")
            super().__init__()

    print("Creating C() with super() in ALL classes:")
    obj = C()
    # Output: Class C, Class A, Class B


# ==============================================================================
# 5. MIXINS
# ==============================================================================

def demo_mixins():
    print("\n" + "=" * 60)
    print("5. MIXINS")
    print("=" * 60)

    import json

    class JSONMixin:
        """A mixin that adds JSON serialization capability."""
        def return_json(self, data):
            try:
                return json.dumps(data, indent=2)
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

    class Bug(Request, JSONMixin):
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
    print("JSON output from mixin:")
    print(bug.return_json(bug.get_bug()))


# ==============================================================================
# 6. ABSTRACT BASE CLASSES
# ==============================================================================

def demo_abc_no_enforcement():
    print("\n" + "=" * 60)
    print("6a. ABSTRACT BASE CLASSES — No enforcement (plain Python)")
    print("=" * 60)

    class AbstractUser:
        def return_data(self):
            pass

    class User(AbstractUser):
        def __init__(self, username):
            self.username = username
            self.user_data = {}

        def return_username(self):
            return self.username

    # Works fine — no enforcement
    user = User('joe')
    print(f"Username: {user.return_username()}")
    print("(No error — Python does not enforce abstraction by default)")


def demo_abc_with_enforcement():
    print("\n" + "=" * 60)
    print("6b. ABSTRACT BASE CLASSES — With abc enforcement")
    print("=" * 60)

    from abc import ABC, abstractmethod

    class AbstractUser(ABC):
        @abstractmethod
        def return_data(self):
            pass

    # Trying to instantiate the abstract class raises TypeError
    try:
        aUser = AbstractUser()
    except TypeError as e:
        print(f"Cannot instantiate abstract class: {e}")

    class User(AbstractUser):
        def __init__(self, username):
            self.username = username
            self.user_data = {}

        def return_username(self):
            return self.username

        def return_data(self):
            return self.user_data

    # This works — User implements all abstract methods
    user = User('joe')
    print(f"User data: {user.return_data()}")


# ==============================================================================
# 7. METACLASSES
# ==============================================================================

def demo_metaclass_basics():
    print("\n" + "=" * 60)
    print("7a. METACLASSES — Every class is an instance of type")
    print("=" * 60)

    class A:
        def __init__(self):
            print("Hello there from class A")

    print(f"isinstance(A, type): {isinstance(A, type)}")  # True
    print(f"type(A): {type(A)}")


def demo_metaclass_validation():
    print("\n" + "=" * 60)
    print("7b. METACLASSES — Validation at class creation time")
    print("=" * 60)

    class LoggerMeta(type):
        def __init__(cls, name, base, dct):
            for k in dct.keys():
                if k.startswith('HANDLER_'):
                    if not callable(dct[k]):
                        raise AttributeError(f"{k} is not callable")
            super().__init__(name, base, dct)

    def error_handler():
        print("    error")

    def warning_handler():
        print("    warning")

    # This will fail because HANDLER_INFO = 'info_handler' is a string, not callable
    try:
        class Log(metaclass=LoggerMeta):
            HANDLER_ERROR = error_handler
            HANDLER_WARN = warning_handler
            HANDLER_INFO = 'info_handler'  # <-- This triggers the error

            def __init__(self):
                print("    Logger class")

        log = Log()
    except AttributeError as e:
        print(f"Class creation failed: {e}")

    print("\nNow with all callable handlers:")
    class LogFixed(metaclass=LoggerMeta):
        HANDLER_ERROR = error_handler
        HANDLER_WARN = warning_handler

        def __init__(self):
            print("    LoggerFixed class created successfully")

    log = LogFixed()


# ==============================================================================
# RUN ALL DEMOS
# ==============================================================================

if __name__ == "__main__":
    demo_encapsulation()
    demo_composition()
    demo_inheritance()
    demo_multiple_inheritance()
    demo_mro_full_chain()
    demo_mixins()
    demo_abc_no_enforcement()
    demo_abc_with_enforcement()
    demo_metaclass_basics()
    demo_metaclass_validation()
