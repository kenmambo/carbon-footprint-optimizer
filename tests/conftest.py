"""Test configuration and fixtures."""

import pytest
import os
import tempfile
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from carbon_footprint_optimizer.api.main import app
from carbon_footprint_optimizer.models.database import Base, DatabaseManager
from carbon_footprint_optimizer.utils.data_service import DataService


@pytest.fixture(scope="session")
def test_database():
    """Create a test database."""
    # Create temporary database file
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    database_url = f"sqlite:///{db_path}"
    
    # Create test database manager
    test_db_manager = DatabaseManager(database_url)
    test_db_manager.create_tables()
    
    yield test_db_manager
    
    # Cleanup
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def test_data_service(test_database):
    """Create a test data service."""
    data_service = DataService()
    data_service.db_manager = test_database
    return data_service


@pytest.fixture
def test_client():
    """Create a test client for the FastAPI application."""
    return TestClient(app)


@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "user_id": "test-user-123",
        "name": "Test User",
        "email": "test@example.com",
        "country": "US",
        "household_size": 2,
        "income_bracket": "middle"
    }


@pytest.fixture
def sample_footprint_data():
    """Sample carbon footprint data for testing."""
    return {
        "user_id": "test-user-123",
        "transportation": [
            {
                "mode": "car_gasoline",
                "distance_km": 25.0,
                "frequency_per_week": 10.0,
                "passengers": 1
            },
            {
                "mode": "plane_domestic",
                "distance_km": 500.0,
                "frequency_per_week": 0.2,
                "passengers": 1
            }
        ],
        "energy_consumption": [
            {
                "source": "grid_electricity",
                "monthly_consumption": 800.0,
                "home_size_sqm": 100.0,
                "occupants": 2,
                "green_energy_percentage": 0
            },
            {
                "source": "natural_gas",
                "monthly_consumption": 300.0,
                "occupants": 2,
                "green_energy_percentage": 0
            }
        ],
        "dietary": [
            {
                "category": "beef",
                "weekly_servings": 3.0,
                "serving_size_g": 150.0,
                "local_percentage": 20.0,
                "organic_percentage": 0.0
            },
            {
                "category": "chicken",
                "weekly_servings": 4.0,
                "serving_size_g": 200.0,
                "local_percentage": 30.0,
                "organic_percentage": 10.0
            },
            {
                "category": "vegetables",
                "weekly_servings": 14.0,
                "serving_size_g": 100.0,
                "local_percentage": 60.0,
                "organic_percentage": 40.0
            }
        ],
        "consumption": [
            {
                "category": "clothing",
                "monthly_spending_usd": 100.0,
                "items_purchased": 2,
                "second_hand_percentage": 25.0
            },
            {
                "category": "electronics",
                "monthly_spending_usd": 50.0,
                "items_purchased": 1,
                "second_hand_percentage": 0.0
            }
        ]
    }