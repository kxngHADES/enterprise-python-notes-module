import time
import logging
from flask import Flask, g, request

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

@app.before_request
def before_request_handler():
    """Store the start time before each request."""
    g.start_time = time.time()

@app.teardown_request
def teardown_request_handler(exception=None):
    """Log the execution time after each request."""
    if hasattr(g, 'start_time'):
        execution_time = time.time() - g.start_time
        app.logger.info(
            f"Request URL: {request.url} took {execution_time:.4f}s"
        )

@app.route('/')
def index():
    return {"message": "Welcome!"}

@app.route('/slow')
def slow():
    import time as t
    t.sleep(0.5)
    return {"message": "Done slowly"}

if __name__ == '__main__':
    app.run(debug=True)
