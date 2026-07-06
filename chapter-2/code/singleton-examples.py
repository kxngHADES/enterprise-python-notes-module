"""
Singleton Pattern — Playground
===============================
Run any section independently. All code is self-contained.
"""


# ==============================================================================
# 1. Metaclass __init__ vs __call__
# ==============================================================================

def demo_metaclass_init_vs_call():
    print("=" * 60)
    print("1. METACLASS: __init__ vs __call__")
    print("=" * 60)

    class ExampleMeta(type):
        def __init__(cls, name, bases, dct):
            print("  [ExampleMeta.__init__]  Class definition parsed")
            return super().__init__(name, bases, dct)

        def __call__(cls, *args, **kwargs):
            print("  [ExampleMeta.__call__]  Instance creation requested")
            return super().__call__(*args, **kwargs)

    class Example(metaclass=ExampleMeta):
        def __init__(self):
            print("  [Example.__init__]      Instance initialized")

    print("\nNow creating an instance:")
    obj = Example()
    print(f"  obj = {obj}")


# ==============================================================================
# 2. Basic Singleton via Metaclass
# ==============================================================================

def demo_basic_singleton():
    print("\n" + "=" * 60)
    print("2. BASIC SINGLETON VIA METACLASS")
    print("=" * 60)

    class SingletonMeta(type):
        _instance_registry = {}

        def __call__(cls, *args, **kwargs):
            if cls not in cls._instance_registry:
                print(f"  [SingletonMeta] Creating new instance of {cls.__name__}")
                instance = super().__call__(*args, **kwargs)
                cls._instance_registry[cls] = instance
            else:
                print(f"  [SingletonMeta] Returning cached instance of {cls.__name__}")
            return cls._instance_registry[cls]

    class Database(metaclass=SingletonMeta):
        def __init__(self, hostname, port, username, password, dbname):
            print(f"  [Database.__init__] Initializing connection to {dbname}")
            self.hostname = hostname
            self.port = port
            self.username = username
            self.password = password
            self.dbname = dbname
            self.connected = False

        def connect(self):
            self.connected = True
            print(f"  Connected to {self.dbname} on {self.hostname}:{self.port}")

        def disconnect(self):
            self.connected = False
            print(f"  Disconnected from {self.dbname}")

        def query(self, sql):
            if not self.connected:
                raise RuntimeError("Database is not connected")
            return f"  Result of: {sql}"

    print("\nCreating db1...")
    db1 = Database("example.com", 5432, "joe", "changeme", "testdb")

    print("\nCreating db2 (should return same instance)...")
    db2 = Database("example.com", 5432, "joe", "changeme", "testdb")

    print(f"\n  db1 is db2: {db1 is db2}")
    print(f"  id(db1): {id(db1)}")
    print(f"  id(db2): {id(db2)}")

    # Prove it's the same object
    db1.connect()
    print(db2.query("SELECT * FROM bugs"))
    db1.disconnect()

    # db2 sees the same state
    print(f"\n  db2.connected (after db1.disconnect): {db2.connected}")


# ==============================================================================
# 3. Singleton with Count Tracking
# ==============================================================================

def demo_singleton_with_tracking():
    print("\n" + "=" * 60)
    print("3. SINGLETON WITH INSTANCE TRACKING")
    print("=" * 60)

    class TrackingSingletonMeta(type):
        _instance_registry = {}
        _creation_count = {}

        def __call__(cls, *args, **kwargs):
            if cls not in cls._instance_registry:
                instance = super().__call__(*args, **kwargs)
                cls._instance_registry[cls] = instance
                cls._creation_count[cls] = 0
            cls._creation_count[cls] += 1
            print(f"  Instance retrieved {cls._creation_count[cls]} time(s)")
            return cls._instance_registry[cls]

    class Logger(metaclass=TrackingSingletonMeta):
        def __init__(self, log_file="app.log"):
            self.log_file = log_file
            self.logs = []

        def write(self, message):
            self.logs.append(message)
            print(f"  [Logged to {self.log_file}]: {message}")

        def show_logs(self):
            return self.logs

    print("\nFirst access:")
    logger1 = Logger()

    print("\nSecond access:")
    logger2 = Logger()

    print("\nThird access:")
    logger3 = Logger()

    print(f"\n  Same instance?: {logger1 is logger2 is logger3}")

    logger1.write("Server started")
    logger2.write("User logged in")
    logger3.write("Database connected")

    print(f"\n  All logs: {logger1.show_logs()}")
    print(f"  Single instance has all messages: {logger1.show_logs() == logger3.show_logs()}")


# ==============================================================================
# 4. Thread-Safe Singleton
# ==============================================================================

def demo_thread_safe_singleton():
    print("\n" + "=" * 60)
    print("4. THREAD-SAFE SINGLETON")
    print("=" * 60)

    import threading
    import time

    class ThreadSafeSingletonMeta(type):
        _instance_registry = {}
        _lock = threading.Lock()

        def __call__(cls, *args, **kwargs):
            if cls not in cls._instance_registry:
                with cls._lock:
                    if cls not in cls._instance_registry:
                        instance = super().__call__(*args, **kwargs)
                        cls._instance_registry[cls] = instance
            return cls._instance_registry[cls]

    class Config(metaclass=ThreadSafeSingletonMeta):
        def __init__(self, env="development"):
            self.env = env
            self.settings = {"env": env}
            time.sleep(0.1)  # Simulate expensive setup

        def get(self, key, default=None):
            return self.settings.get(key, default)

    results = []

    def create_config(thread_id):
        cfg = Config("production")
        results.append((thread_id, id(cfg), cfg.get("env")))

    threads = []
    for i in range(5):
        t = threading.Thread(target=create_config, args=(i,))
        threads.append(t)

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    unique_ids = set(r[1] for r in results)
    print(f"  Thread-based results:")
    for r in results:
        print(f"    Thread {r[0]}: id={r[1]}, env={r[2]}")
    print(f"\n  Unique instance IDs: {unique_ids}")
    print(f"  All threads got same instance: {len(unique_ids) == 1}")

    # The env might not be "production" for all depending on timing
    # but the key point is they all have the SAME id


# ==============================================================================
# 5. Module-Level Singleton (Alternative)
# ==============================================================================

def demo_module_level_singleton():
    print("\n" + "=" * 60)
    print("5. MODULE-LEVEL SINGLETON (Alternative)")
    print("=" * 60)

    # Simulating the module-level pattern
    class _ConfigManager:
        def __init__(self):
            print("  [_ConfigManager] Instance created (once)")
            self._config = {}

        def load(self, key, value):
            self._config[key] = value

        def get(self, key):
            return self._config.get(key)

    # At module level, this runs only once
    config_manager = _ConfigManager()

    print("\n  Simulating multiple imports (all get same instance):")
    config_manager.load("debug", True)
    print(f"  First access: debug = {config_manager.get('debug')}")

    # Simulate another import getting the same instance
    another_ref = config_manager
    another_ref.load("timeout", 30)
    print(f"  Second access: timeout = {config_manager.get('timeout')}")
    print(f"  Same instance: {config_manager is another_ref}")


# ==============================================================================
# 6. Singleton Anti-Pattern Demonstration
# ==============================================================================

def demo_singleton_args_ignored():
    print("\n" + "=" * 60)
    print("6. SINGLETON CAVEAT: Arguments ignored after first call")
    print("=" * 60)

    class SingletonMeta(type):
        _instance_registry = {}

        def __call__(cls, *args, **kwargs):
            if cls not in cls._instance_registry:
                instance = super().__call__(*args, **kwargs)
                cls._instance_registry[cls] = instance
            return cls._instance_registry[cls]

    class Database(metaclass=SingletonMeta):
        def __init__(self, hostname, port, username, password, dbname):
            self.hostname = hostname
            self.port = port
            self.username = username
            self.password = password
            self.dbname = dbname
            print(f"  [DB] Configured for {dbname} @ {hostname}:{port}")

    print("\n  First creation:")
    db1 = Database("prod.example.com", 5432, "admin", "secret", "production")

    print("\n  Second creation (with different args):")
    db2 = Database("dev.example.com", 5432, "dev", "devpass", "development")

    print(f"\n  db1.dbname:    {db1.dbname}     (production)")
    print(f"  db2.dbname:    {db2.dbname}     (still production — args ignored!)")
    print(f"  Same instance: {db1 is db2}")
    print("\n  [CAUTION] The second set of arguments is silently ignored.")


# ==============================================================================
# RUN ALL DEMOS
# ==============================================================================

if __name__ == "__main__":
    demo_metaclass_init_vs_call()
    demo_basic_singleton()
    demo_singleton_with_tracking()
    demo_thread_safe_singleton()
    demo_module_level_singleton()
    demo_singleton_args_ignored()
