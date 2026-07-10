# Writing testable code

## [The importance of testing](The_Importance_of_Testing.md)

![Testing Hierarchy](figures/testing_heirarchy.png)

- Testing answers: do components work correctly? Does the flow work? Are edge cases handled?
- **Benefits:** early bug detection, increased reliability, robustness, reduced maintenance costs

### [The different kinds of testing](The_Importance_of_Testing.md#the-different-kinds-of-testing)

- Testing happens at multiple levels in the development lifecycle

#### [Unit testing](The_Importance_of_Testing.md#unit-testing)

- Tests **individual components** in isolation (a single function, method, or class)
- Starts early in development; easily automated; runs quickly
- Dependencies are **mocked/stubbed** — only the component itself is tested
- Limited: cannot catch issues in component interactions

#### [Integration testing](The_Importance_of_Testing.md#integration-testing)

- Tests **interfaces between components** and interactions with external services (DB, APIs)
- Starts after unit testing; focuses on data flow between components
- Catches issues that unit tests miss (e.g., mismatched interfaces, serialization errors)
- Part of the testing pyramid: Unit → Integration → System → Acceptance


## [Building an application with testing in mind](Building_an_Application_with_Testing_in_Mind.md)

### [Writing Testable Code — Guidelines](Building_an_Application_with_Testing_in_Mind.md#writing-testable-code--guidelines)

- **Single responsibility:** each component should do one thing (`encrypt_password` should only hash, not also generate salt)
- **Avoid non-determinism:** random salt inside `encrypt_password` makes output unpredictable; inject salt as a parameter instead
- **Avoid global state:** global config/db objects couple tests together; use dependency injection
- **Avoid logic in constructors:** constructors should only set up object state, not do work (network calls, file I/O)

### [Test-driven development (TDD)](Building_an_Application_with_Testing_in_Mind.md#test-driven-development-tdd)

- **Red → Green → Refactor** cycle: write a failing test first, then implement, then clean up
- Benefits: fewer defects, forces modular design, provides living documentation
- Constant refactoring keeps duplication low as tests accumulate


## [Writing unit tests](Writing_Unit_Tests.md)

### [Writing unit tests with Python unittest](Writing_Unit_Tests.md#writing-unit-tests-with-python-unittest)

- Built-in `unittest` module — no extra install needed
- **Object-oriented:** tests extend `unittest.TestCase`, methods start with `test_`
- Assertions: `assertEqual()`, `assertTrue()`, `assertRaises()`, etc.
- **Test fixtures:** `setUp()` / `tearDown()` for per-test environment
- **Test suites:** aggregate multiple test cases; results reported together
- **Built-in test runner:** `unittest.main()` or `python -m unittest`

### [Writing unit tests with pytest](Writing_Unit_Tests.md#writing-unit-tests-with-pytest)

- Third-party framework: `pip install pytest`
- **Improved assertions:** descriptive diff output on failure (vs bare `assertEqual`)
- **Fixtures with scope:** `@pytest.fixture(scope='module')` — reusable across tests
- **Flexible style:** write tests as functions (no class required) or in classes
- Automatic test discovery: files matching `test_*.py` or `*_test.py`

#### [Setting up pytest](Writing_Unit_Tests.md#setting-up-pytest)

```bash
pip install pytest       # Install
mkdir -p tests/          # Test directory
pytest tests/            # Run all tests
```

### [Writing our first test with pytest](Writing_Unit_Tests.md#writing-our-first-test-with-pytest)

```python
@pytest.fixture(scope='module')
def create_user():
    user = User(username='joe', email='joe@gmail.com', password='Hello123')
    return user

def test_user_creation(create_user):
    assert create_user.email == 'joe@gmail.com'
    assert create_user.username == 'joe'
```

- Fixture name passed as parameter → pytest injects the return value
- `scope='module'` → fixture created once per module, shared across tests
- Cleanup after `yield` (or automatically when scope ends)

### [Writing functional tests with pytest](Writing_Unit_Tests.md#writing-functional-tests-with-pytest)

- **Flask test client:** `app.test_client()` — simulates HTTP requests
- **Temp database:** `tempfile.mkstemp()` for isolated SQLite per test
- **TESTING flag:** `app.config['TESTING'] = True` disables error catching
- **Yield fixture:** setup before `yield`, cleanup after (close + unlink temp DB)

```python
@pytest.fixture(scope='module')
def test_client():
    db_fd, app.config['DATABASE'] = tempfile.mkstemp()
    app.config['TESTING'] = True
    client = app.test_client()
    with app.app_context():
        db.create_all()
    yield client
    os.close(db_fd)
    os.unlink(app.config['DATABASE'])
```