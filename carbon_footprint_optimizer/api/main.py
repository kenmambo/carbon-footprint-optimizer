"""
FastAPI web application for the carbon footprint optimizer.

This module provides the main web application with REST API endpoints
and web interface for the carbon footprint tracking system.
"""

from fastapi import FastAPI, HTTPException, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

from ..models.schemas import (
    UserProfile, CarbonFootprintEntry, FootprintSummary,
    RecommendationAction, OptimizationResult, TransportationData,
    EnergyConsumptionData, DietaryData, ConsumptionData
)
from ..core.calculator import CarbonFootprintCalculator
from ..core.recommendation_engine import RecommendationEngine
from ..utils.data_service import data_service

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Personal Carbon Footprint Optimizer",
    description="Data-driven carbon footprint tracking and optimization platform",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Initialize core components
calculator = CarbonFootprintCalculator()
recommendation_engine = RecommendationEngine()


# API Routes
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, user_id: str):
    """User dashboard."""
    try:
        user = data_service.get_user(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get user's latest footprint and analytics
        latest_footprint = data_service.get_latest_footprint(user_id)
        analytics = data_service.get_user_progress_analytics(user_id)
        recommendations = data_service.get_user_recommendations(user_id, status="pending")
        comparison = data_service.get_global_comparison_data(user_id)
        
        return templates.TemplateResponse("dashboard.html", {
            "request": request,
            "user": user,
            "footprint": latest_footprint,
            "analytics": analytics,
            "recommendations": recommendations[:5],  # Top 5 recommendations
            "comparison": comparison
        })
    
    except Exception as e:
        logger.error(f"Error loading dashboard: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/calculator", response_class=HTMLResponse)
async def calculator_page(request: Request):
    """Carbon footprint calculator page."""
    return templates.TemplateResponse("calculator.html", {"request": request})


# API Endpoints

@app.post("/api/users", response_model=Dict[str, str])
async def create_user(user_profile: UserProfile):
    """Create a new user."""
    try:
        user_id = data_service.create_user(user_profile)
        return {"user_id": user_id, "message": "User created successfully"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/users/{user_id}", response_model=Dict[str, Any])
async def get_user(user_id: str):
    """Get user information."""
    user = data_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "country": user.country,
        "household_size": user.household_size,
        "income_bracket": user.income_bracket,
        "created_at": user.created_at.isoformat()
    }


@app.post("/api/footprint/calculate", response_model=FootprintSummary)
async def calculate_footprint(entry: CarbonFootprintEntry):
    """Calculate carbon footprint from user input."""
    try:
        # Verify user exists
        user = data_service.get_user(entry.user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Calculate footprint
        summary = calculator.calculate_footprint(entry)
        
        # Save to database
        entry_id = data_service.save_footprint_entry(entry, summary)
        
        logger.info(f"Calculated footprint for user {entry.user_id}: {summary.total_co2_tons:.2f} tons CO2e")
        return summary
        
    except Exception as e:
        logger.error(f"Error calculating footprint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/footprint/{user_id}/history", response_model=List[FootprintSummary])
async def get_footprint_history(user_id: str, limit: int = 12):
    """Get user's footprint history."""
    user = data_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    history = data_service.get_user_footprint_history(user_id, limit)
    return history


@app.post("/api/recommendations/generate", response_model=OptimizationResult)
async def generate_recommendations(user_id: str):
    """Generate personalized recommendations for a user."""
    try:
        # Get user's latest footprint
        latest_footprint = data_service.get_latest_footprint(user_id)
        if not latest_footprint:
            raise HTTPException(status_code=400, detail="No footprint data found for user")
        
        # Get user profile for context
        user = data_service.get_user(user_id)
        user_profile = {
            "owns_home": user.owns_home,
            "owns_car": user.owns_car,
            "area_type": user.area_type,
            "household_size": user.household_size,
            "country": user.country
        } if user else None
        
        # Generate recommendations
        optimization_result = recommendation_engine.generate_recommendations(
            latest_footprint, user_profile
        )
        
        # Save recommendations
        data_service.save_recommendations(optimization_result)
        
        logger.info(f"Generated {len(optimization_result.recommendations)} recommendations for user {user_id}")
        return optimization_result
        
    except Exception as e:
        logger.error(f"Error generating recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/recommendations/{user_id}", response_model=List[RecommendationAction])
async def get_recommendations(user_id: str, status: Optional[str] = None):
    """Get user's recommendations."""
    user = data_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    recommendations = data_service.get_user_recommendations(user_id, status)
    return recommendations


@app.put("/api/recommendations/{user_id}/status")
async def update_recommendation_status(
    user_id: str, 
    action: str, 
    status: str, 
    notes: Optional[str] = None
):
    """Update recommendation status."""
    if status not in ["pending", "accepted", "rejected", "implemented"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    success = data_service.update_recommendation_status(user_id, action, status, notes)
    if not success:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    
    return {"message": "Status updated successfully"}


@app.get("/api/analytics/{user_id}", response_model=Dict[str, Any])
async def get_user_analytics(user_id: str):
    """Get user analytics and progress data."""
    user = data_service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    analytics = data_service.get_user_progress_analytics(user_id)
    comparison = data_service.get_global_comparison_data(user_id)
    
    return {
        "progress": analytics,
        "comparison": comparison
    }


@app.get("/api/analytics/global", response_model=Dict[str, Any])
async def get_global_analytics():
    """Get global analytics and statistics."""
    # This would be implemented with aggregated data
    # For now, return sample data
    return {
        "total_users": 1000,
        "total_calculations": 5000,
        "average_reduction": 15.2,
        "top_recommendations": [
            {"action": "Use public transportation", "adoption_rate": 45.2},
            {"action": "Reduce meat consumption", "adoption_rate": 38.7},
            {"action": "Switch to green energy", "adoption_rate": 32.1}
        ]
    }


# Form-based endpoints for web interface
@app.post("/submit-footprint")
async def submit_footprint_form(
    request: Request,
    user_id: str = Form(...),
    # Transportation data
    transport_mode: List[str] = Form([]),
    transport_distance: List[float] = Form([]),
    transport_frequency: List[float] = Form([]),
    # Energy data
    energy_source: List[str] = Form([]),
    energy_consumption: List[float] = Form([]),
    home_size: Optional[float] = Form(None),
    # Food data
    food_category: List[str] = Form([]),
    food_servings: List[float] = Form([]),
    food_serving_size: List[float] = Form([]),
    # Consumption data
    consumption_category: List[str] = Form([]),
    consumption_spending: List[float] = Form([])
):
    """Handle footprint calculation form submission."""
    try:
        # Build transportation data
        transportation_data = []
        for i, mode in enumerate(transport_mode):
            if i < len(transport_distance) and i < len(transport_frequency):
                transportation_data.append(TransportationData(
                    mode=mode,
                    distance_km=transport_distance[i],
                    frequency_per_week=transport_frequency[i]
                ))
        
        # Build energy data
        energy_data = []
        for i, source in enumerate(energy_source):
            if i < len(energy_consumption):
                energy_data.append(EnergyConsumptionData(
                    source=source,
                    monthly_consumption=energy_consumption[i],
                    home_size_sqm=home_size
                ))
        
        # Build dietary data
        dietary_data = []
        for i, category in enumerate(food_category):
            if i < len(food_servings) and i < len(food_serving_size):
                dietary_data.append(DietaryData(
                    category=category,
                    weekly_servings=food_servings[i],
                    serving_size_g=food_serving_size[i]
                ))
        
        # Build consumption data
        consumption_data = []
        for i, category in enumerate(consumption_category):
            if i < len(consumption_spending):
                consumption_data.append(ConsumptionData(
                    category=category,
                    monthly_spending_usd=consumption_spending[i],
                    items_purchased=1  # Default
                ))
        
        # Create footprint entry
        entry = CarbonFootprintEntry(
            user_id=user_id,
            transportation=transportation_data,
            energy_consumption=energy_data,
            dietary=dietary_data,
            consumption=consumption_data
        )
        
        # Calculate footprint
        summary = calculator.calculate_footprint(entry)
        
        # Save to database
        data_service.save_footprint_entry(entry, summary)
        
        # Redirect to results page
        return RedirectResponse(url=f"/results?user_id={user_id}", status_code=303)
        
    except Exception as e:
        logger.error(f"Error processing form: {e}")
        return templates.TemplateResponse("error.html", {
            "request": request, 
            "error": str(e)
        })


@app.get("/results", response_class=HTMLResponse)
async def results_page(request: Request, user_id: str):
    """Display calculation results."""
    try:
        latest_footprint = data_service.get_latest_footprint(user_id)
        if not latest_footprint:
            raise HTTPException(status_code=404, detail="No footprint data found")
        
        return templates.TemplateResponse("results.html", {
            "request": request,
            "footprint": latest_footprint,
            "user_id": user_id
        })
        
    except Exception as e:
        logger.error(f"Error loading results: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)