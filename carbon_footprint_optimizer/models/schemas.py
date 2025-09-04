"""
Data models for carbon footprint tracking and analysis.

This module contains Pydantic models for representing different types of emissions data
and user input for carbon footprint calculations.
"""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Union
from pydantic import BaseModel, Field, validator


class TransportMode(str, Enum):
    """Transportation modes for emission calculations."""
    CAR_GASOLINE = "car_gasoline"
    CAR_DIESEL = "car_diesel"
    CAR_ELECTRIC = "car_electric"
    CAR_HYBRID = "car_hybrid"
    BUS = "bus"
    TRAIN = "train"
    PLANE_DOMESTIC = "plane_domestic"
    PLANE_INTERNATIONAL = "plane_international"
    MOTORCYCLE = "motorcycle"
    BICYCLE = "bicycle"
    WALKING = "walking"


class EnergySource(str, Enum):
    """Energy sources for home energy consumption."""
    GRID_ELECTRICITY = "grid_electricity"
    SOLAR = "solar"
    WIND = "wind"
    NATURAL_GAS = "natural_gas"
    HEATING_OIL = "heating_oil"
    COAL = "coal"
    BIOMASS = "biomass"


class FoodCategory(str, Enum):
    """Food categories for dietary emission calculations."""
    BEEF = "beef"
    PORK = "pork"
    CHICKEN = "chicken"
    FISH = "fish"
    DAIRY = "dairy"
    VEGETABLES = "vegetables"
    FRUITS = "fruits"
    GRAINS = "grains"
    PROCESSED_FOOD = "processed_food"


class ConsumptionCategory(str, Enum):
    """Categories for consumer goods emissions."""
    CLOTHING = "clothing"
    ELECTRONICS = "electronics"
    FURNITURE = "furniture"
    BOOKS_MEDIA = "books_media"
    COSMETICS = "cosmetics"
    CLEANING_SUPPLIES = "cleaning_supplies"


class TransportationData(BaseModel):
    """Transportation emission data input."""
    mode: TransportMode
    distance_km: float = Field(gt=0, description="Distance traveled in kilometers")
    frequency_per_week: float = Field(ge=0, description="Times per week")
    passengers: int = Field(ge=1, default=1, description="Number of passengers")
    fuel_efficiency: Optional[float] = Field(None, description="L/100km or kWh/100km")
    
    @validator('frequency_per_week')
    def validate_frequency(cls, v):
        if v > 50:  # More than 7 trips per day seems unrealistic
            raise ValueError('Frequency per week seems unrealistically high')
        return v


class EnergyConsumptionData(BaseModel):
    """Home energy consumption data."""
    source: EnergySource
    monthly_consumption: float = Field(gt=0, description="Monthly consumption in kWh or cubic meters")
    home_size_sqm: Optional[float] = Field(None, gt=0, description="Home size in square meters")
    occupants: int = Field(ge=1, default=1, description="Number of occupants")
    green_energy_percentage: float = Field(ge=0, le=100, default=0, description="Percentage of green energy")


class DietaryData(BaseModel):
    """Dietary consumption data."""
    category: FoodCategory
    weekly_servings: float = Field(ge=0, description="Number of servings per week")
    serving_size_g: float = Field(gt=0, description="Average serving size in grams")
    local_percentage: float = Field(ge=0, le=100, default=50, description="Percentage locally sourced")
    organic_percentage: float = Field(ge=0, le=100, default=0, description="Percentage organic")


class ConsumptionData(BaseModel):
    """Consumer goods consumption data."""
    category: ConsumptionCategory
    monthly_spending_usd: float = Field(ge=0, description="Monthly spending in USD")
    items_purchased: int = Field(ge=0, description="Number of items purchased monthly")
    second_hand_percentage: float = Field(ge=0, le=100, default=0, description="Percentage bought second-hand")


class UserProfile(BaseModel):
    """User profile information."""
    user_id: str
    name: str
    email: str
    country: str = Field(default="US", description="Country code for regional emission factors")
    household_size: int = Field(ge=1, default=1)
    income_bracket: Optional[str] = Field(None, description="Income bracket for context")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class CarbonFootprintEntry(BaseModel):
    """Complete carbon footprint entry for a specific time period."""
    user_id: str
    entry_date: datetime = Field(default_factory=datetime.utcnow)
    transportation: List[TransportationData] = Field(default_factory=list)
    energy_consumption: List[EnergyConsumptionData] = Field(default_factory=list)
    dietary: List[DietaryData] = Field(default_factory=list)
    consumption: List[ConsumptionData] = Field(default_factory=list)
    notes: Optional[str] = Field(None, description="Additional notes or context")


class EmissionResult(BaseModel):
    """Result of carbon footprint calculation."""
    category: str
    subcategory: str
    co2_equivalent_kg: float
    percentage_of_total: float
    emission_factor_used: str
    calculation_details: Dict[str, Union[str, float]]


class FootprintSummary(BaseModel):
    """Summary of carbon footprint calculation."""
    user_id: str
    calculation_date: datetime = Field(default_factory=datetime.utcnow)
    period_start: datetime
    period_end: datetime
    total_co2_kg: float
    total_co2_tons: float
    emissions_by_category: List[EmissionResult]
    global_percentile: Optional[float] = Field(None, description="Percentile compared to global average")
    country_percentile: Optional[float] = Field(None, description="Percentile compared to country average")
    
    @property
    def daily_average_kg(self) -> float:
        """Calculate daily average emissions."""
        days = (self.period_end - self.period_start).days
        return self.total_co2_kg / max(days, 1)
    
    @property
    def annual_projection_tons(self) -> float:
        """Project annual emissions based on current data."""
        return self.daily_average_kg * 365 / 1000


class RecommendationAction(BaseModel):
    """Individual recommendation for reducing carbon footprint."""
    category: str
    action: str
    description: str
    potential_reduction_kg_year: float
    potential_reduction_percentage: float
    difficulty_level: int = Field(ge=1, le=5, description="Difficulty from 1 (easy) to 5 (hard)")
    cost_impact: str = Field(description="Cost impact: savings, neutral, or cost")
    implementation_time_days: int = Field(description="Days to implement")
    confidence_score: float = Field(ge=0, le=1, description="Confidence in the recommendation")


class OptimizationResult(BaseModel):
    """Result of carbon footprint optimization analysis."""
    user_id: str
    analysis_date: datetime = Field(default_factory=datetime.utcnow)
    current_footprint: FootprintSummary
    recommendations: List[RecommendationAction]
    optimized_footprint_projection: float = Field(description="Projected footprint after all recommendations")
    total_potential_reduction_percentage: float
    quick_wins: List[RecommendationAction] = Field(description="Easy, high-impact recommendations")
    long_term_goals: List[RecommendationAction] = Field(description="Harder but significant recommendations")