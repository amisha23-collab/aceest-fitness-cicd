"""
Pytest configuration and fixtures for ACEest Fitness application tests
"""

import pytest
import sys
import os

# Add app directory to Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.app import app as flask_app


@pytest.fixture
def app():
    """Create and configure a test instance of the Flask application"""
    flask_app.config.update({
        'TESTING': True,
    })
    
    yield flask_app


@pytest.fixture
def client(app):
    """Create a test client for the Flask application"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Create a test CLI runner for the Flask application"""
    return app.test_cli_runner()


@pytest.fixture(autouse=True)
def reset_app_state():
    """Reset application state before each test"""
    from app import app as app_module
    app_module.workouts = {"Warm-up": [], "Workout": [], "Cool-down": []}
    app_module.users = {}
    yield
    # Cleanup after test
    app_module.workouts = {"Warm-up": [], "Workout": [], "Cool-down": []}
    app_module.users = {}
