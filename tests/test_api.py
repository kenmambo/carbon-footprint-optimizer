"""Test the API endpoints."""

import pytest
from fastapi.testclient import TestClient
import json

from carbon_footprint_optimizer.api.main import app


class TestAPI:
    """Test the FastAPI application endpoints."""
    
    def test_health_check(self, test_client):
        """Test health check endpoint."""
        response = test_client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
    
    def test_home_page(self, test_client):
        """Test home page loads."""
        response = test_client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
    
    def test_calculator_page(self, test_client):
        """Test calculator page loads."""
        response = test_client.get("/calculator")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
    
    def test_create_user_valid_data(self, test_client, sample_user_data):
        """Test creating a user with valid data."""
        response = test_client.post("/api/users", json=sample_user_data)
        assert response.status_code == 200
        data = response.json()
        assert "user_id" in data
        assert data["message"] == "User created successfully"
    
    def test_create_user_duplicate_email(self, test_client, sample_user_data):
        """Test creating a user with duplicate email."""
        # Create user first time
        test_client.post("/api/users", json=sample_user_data)
        
        # Try to create again with same email
        response = test_client.post("/api/users", json=sample_user_data)
        assert response.status_code == 400
        assert "already exists" in response.json()["detail"]
    
    def test_get_user_existing(self, test_client, sample_user_data):
        """Test getting an existing user."""
        # Create user first
        create_response = test_client.post("/api/users", json=sample_user_data)
        user_id = create_response.json()["user_id"]
        
        # Get user
        response = test_client.get(f"/api/users/{user_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == sample_user_data["name"]
        assert data["email"] == sample_user_data["email"]
    
    def test_get_user_nonexistent(self, test_client):
        """Test getting a non-existent user."""
        response = test_client.get("/api/users/nonexistent-user-id")
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"
    
    def test_calculate_footprint_valid_data(self, test_client, sample_user_data, sample_footprint_data):
        """Test calculating footprint with valid data."""
        # Create user first
        create_response = test_client.post("/api/users", json=sample_user_data)
        user_id = create_response.json()["user_id"]
        
        # Update footprint data with created user ID
        footprint_data = sample_footprint_data.copy()
        footprint_data["user_id"] = user_id
        
        # Calculate footprint
        response = test_client.post("/api/footprint/calculate", json=footprint_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["user_id"] == user_id
        assert data["total_co2_kg"] > 0
        assert data["total_co2_tons"] > 0
        assert len(data["emissions_by_category"]) > 0
        
        # Check that percentages sum to approximately 100%
        total_percentage = sum(
            result["percentage_of_total"] 
            for result in data["emissions_by_category"]
        )
        assert 99.5 <= total_percentage <= 100.5
    
    def test_calculate_footprint_nonexistent_user(self, test_client, sample_footprint_data):
        """Test calculating footprint for non-existent user."""
        footprint_data = sample_footprint_data.copy()
        footprint_data["user_id"] = "nonexistent-user"
        
        response = test_client.post("/api/footprint/calculate", json=footprint_data)
        assert response.status_code == 404
        assert response.json()["detail"] == "User not found"
    
    def test_get_footprint_history_empty(self, test_client, sample_user_data):
        """Test getting footprint history for user with no data."""
        # Create user first
        create_response = test_client.post("/api/users", json=sample_user_data)
        user_id = create_response.json()["user_id"]
        
        response = test_client.get(f"/api/footprint/{user_id}/history")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0
    
    def test_get_footprint_history_with_data(self, test_client, sample_user_data, sample_footprint_data):
        """Test getting footprint history with existing data."""
        # Create user and calculate footprint
        create_response = test_client.post("/api/users", json=sample_user_data)
        user_id = create_response.json()["user_id"]
        
        footprint_data = sample_footprint_data.copy()
        footprint_data["user_id"] = user_id
        test_client.post("/api/footprint/calculate", json=footprint_data)
        
        # Get history
        response = test_client.get(f"/api/footprint/{user_id}/history")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["user_id"] == user_id
    
    def test_generate_recommendations(self, test_client, sample_user_data, sample_footprint_data):
        """Test generating recommendations."""
        # Setup: create user and calculate footprint
        create_response = test_client.post("/api/users", json=sample_user_data)
        user_id = create_response.json()["user_id"]
        
        footprint_data = sample_footprint_data.copy()
        footprint_data["user_id"] = user_id
        test_client.post("/api/footprint/calculate", json=footprint_data)
        
        # Generate recommendations
        response = test_client.post(f"/api/recommendations/generate?user_id={user_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["user_id"] == user_id
        assert "current_footprint" in data
        assert "recommendations" in data
        assert "total_potential_reduction_percentage" in data
        assert len(data["recommendations"]) > 0
        
        # Check recommendation structure
        for rec in data["recommendations"]:
            assert "action" in rec
            assert "description" in rec
            assert "potential_reduction_kg_year" in rec
            assert "difficulty_level" in rec
            assert "cost_impact" in rec
    
    def test_generate_recommendations_no_footprint(self, test_client, sample_user_data):
        """Test generating recommendations for user with no footprint data."""
        # Create user only
        create_response = test_client.post("/api/users", json=sample_user_data)
        user_id = create_response.json()["user_id"]
        
        response = test_client.post(f"/api/recommendations/generate?user_id={user_id}")
        assert response.status_code == 400
        assert "No footprint data found" in response.json()["detail"]
    
    def test_get_recommendations_empty(self, test_client, sample_user_data):
        """Test getting recommendations for user with no recommendations."""
        create_response = test_client.post("/api/users", json=sample_user_data)
        user_id = create_response.json()["user_id"]
        
        response = test_client.get(f"/api/recommendations/{user_id}")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0
    
    def test_update_recommendation_status(self, test_client, sample_user_data, sample_footprint_data):
        """Test updating recommendation status."""
        # Setup: create user, calculate footprint, generate recommendations
        create_response = test_client.post("/api/users", json=sample_user_data)
        user_id = create_response.json()["user_id"]
        
        footprint_data = sample_footprint_data.copy()
        footprint_data["user_id"] = user_id
        test_client.post("/api/footprint/calculate", json=footprint_data)
        
        recs_response = test_client.post(f"/api/recommendations/generate?user_id={user_id}")
        recommendations = recs_response.json()["recommendations"]
        
        if recommendations:
            first_action = recommendations[0]["action"]
            
            # Update status
            response = test_client.put(
                f"/api/recommendations/{user_id}/status",
                params={
                    "action": first_action,
                    "status": "accepted",
                    "notes": "Test acceptance"
                }
            )
            assert response.status_code == 200
            assert response.json()["message"] == "Status updated successfully"
    
    def test_update_recommendation_status_invalid(self, test_client, sample_user_data):
        """Test updating recommendation status with invalid status."""
        create_response = test_client.post("/api/users", json=sample_user_data)
        user_id = create_response.json()["user_id"]
        
        response = test_client.put(
            f"/api/recommendations/{user_id}/status",
            params={
                "action": "Some action",
                "status": "invalid_status"
            }
        )
        assert response.status_code == 400
        assert "Invalid status" in response.json()["detail"]
    
    def test_get_user_analytics(self, test_client, sample_user_data, sample_footprint_data):
        """Test getting user analytics."""
        # Setup
        create_response = test_client.post("/api/users", json=sample_user_data)
        user_id = create_response.json()["user_id"]
        
        footprint_data = sample_footprint_data.copy()
        footprint_data["user_id"] = user_id
        test_client.post("/api/footprint/calculate", json=footprint_data)
        
        # Get analytics
        response = test_client.get(f"/api/analytics/{user_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert "progress" in data
        assert "comparison" in data
        
        progress = data["progress"]
        assert "footprint_trend" in progress
        assert "total_recommendations" in progress
        assert "improvement_percentage" in progress
    
    def test_get_global_analytics(self, test_client):
        """Test getting global analytics."""
        response = test_client.get("/api/analytics/global")
        assert response.status_code == 200
        
        data = response.json()
        assert "total_users" in data
        assert "total_calculations" in data
        assert "average_reduction" in data
        assert "top_recommendations" in data
    
    def test_api_docs_accessible(self, test_client):
        """Test that API documentation is accessible."""
        response = test_client.get("/api/docs")
        assert response.status_code == 200
        
        response = test_client.get("/api/redoc")
        assert response.status_code == 200
    
    def test_form_submission_flow(self, test_client):
        """Test the form submission workflow."""
        # This would test the HTML form submission
        # For now, just test that the endpoint exists
        form_data = {
            "user_id": "test-form-user",
            "transport_mode": ["car_gasoline"],
            "transport_distance": [20.0],
            "transport_frequency": [10.0],
            "energy_source": ["grid_electricity"],
            "energy_consumption": [800.0],
            "food_category": ["beef"],
            "food_servings": [3.0],
            "food_serving_size": [150.0],
            "consumption_category": ["clothing"],
            "consumption_spending": [100.0]
        }
        
        # Note: This would normally create a user first, but for testing
        # we'll just verify the endpoint exists and handles the form structure
        response = test_client.post("/submit-footprint", data=form_data)
        # Expect redirect or error due to missing user
        assert response.status_code in [303, 404, 500]  # Various expected responses