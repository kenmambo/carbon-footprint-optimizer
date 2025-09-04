"""
Example scenarios and demo data for the Carbon Footprint Optimizer.

This module contains realistic user profiles and carbon footprint data
for demonstrations, testing, and onboarding.
"""

from typing import Dict, List, Any
from carbon_footprint_optimizer.models.schemas import (
    UserProfile, CarbonFootprintEntry, TransportationData, EnergyConsumptionData,
    DietaryData, ConsumptionData, TransportMode, EnergySource, 
    FoodCategory, ConsumptionCategory
)
from datetime import datetime, timedelta


class ExampleScenarios:
    """Collection of example user scenarios for demonstrations."""
    
    @staticmethod
    def get_urban_professional() -> Dict[str, Any]:
        """Urban professional with moderate environmental awareness."""
        user_profile = UserProfile(
            user_id="urban-prof-001",
            name="Sarah Chen",
            email="sarah.chen@example.com",
            country="US",
            household_size=1,
            income_bracket="upper-middle"
        )
        
        footprint_data = CarbonFootprintEntry(
            user_id=user_profile.user_id,
            transportation=[
                TransportationData(
                    mode=TransportMode.CAR_HYBRID,
                    distance_km=15.0,
                    frequency_per_week=10.0,
                    passengers=1
                ),
                TransportationData(
                    mode=TransportMode.BUS,
                    distance_km=8.0,
                    frequency_per_week=6.0,
                    passengers=1
                ),
                TransportationData(
                    mode=TransportMode.PLANE_DOMESTIC,
                    distance_km=800.0,
                    frequency_per_week=0.5,
                    passengers=1
                )
            ],
            energy_consumption=[
                EnergyConsumptionData(
                    source=EnergySource.GRID_ELECTRICITY,
                    monthly_consumption=450.0,
                    home_size_sqm=75.0,
                    occupants=1,
                    green_energy_percentage=30.0
                ),
                EnergyConsumptionData(
                    source=EnergySource.NATURAL_GAS,
                    monthly_consumption=150.0,
                    occupants=1,
                    green_energy_percentage=0.0
                )
            ],
            dietary=[
                DietaryData(
                    category=FoodCategory.CHICKEN,
                    weekly_servings=4.0,
                    serving_size_g=150.0,
                    local_percentage=40.0,
                    organic_percentage=20.0
                ),
                DietaryData(
                    category=FoodCategory.FISH,
                    weekly_servings=2.0,
                    serving_size_g=120.0,
                    local_percentage=20.0,
                    organic_percentage=10.0
                ),
                DietaryData(
                    category=FoodCategory.VEGETABLES,
                    weekly_servings=14.0,
                    serving_size_g=100.0,
                    local_percentage=70.0,
                    organic_percentage=50.0
                ),
                DietaryData(
                    category=FoodCategory.FRUITS,
                    weekly_servings=10.0,
                    serving_size_g=80.0,
                    local_percentage=60.0,
                    organic_percentage=40.0
                ),
                DietaryData(
                    category=FoodCategory.GRAINS,
                    weekly_servings=14.0,
                    serving_size_g=75.0,
                    local_percentage=30.0,
                    organic_percentage=60.0
                ),
                DietaryData(
                    category=FoodCategory.DAIRY,
                    weekly_servings=7.0,
                    serving_size_g=200.0,
                    local_percentage=50.0,
                    organic_percentage=30.0
                )
            ],
            consumption=[
                ConsumptionData(
                    category=ConsumptionCategory.CLOTHING,
                    monthly_spending_usd=150.0,
                    items_purchased=3,
                    second_hand_percentage=30.0
                ),
                ConsumptionData(
                    category=ConsumptionCategory.ELECTRONICS,
                    monthly_spending_usd=80.0,
                    items_purchased=1,
                    second_hand_percentage=10.0
                ),
                ConsumptionData(
                    category=ConsumptionCategory.BOOKS_MEDIA,
                    monthly_spending_usd=25.0,
                    items_purchased=2,
                    second_hand_percentage=70.0
                )
            ]
        )
        
        return {
            "profile": user_profile,
            "footprint": footprint_data,
            "description": "Urban professional with hybrid car, some sustainable choices, moderate air travel"
        }
    
    @staticmethod
    def get_suburban_family() -> Dict[str, Any]:
        """Suburban family with traditional lifestyle."""
        user_profile = UserProfile(
            user_id="suburban-family-001",
            name="Mike Johnson",
            email="mike.johnson@example.com",
            country="US",
            household_size=4,
            income_bracket="middle"
        )
        
        footprint_data = CarbonFootprintEntry(
            user_id=user_profile.user_id,
            transportation=[
                TransportationData(
                    mode=TransportMode.CAR_GASOLINE,
                    distance_km=25.0,
                    frequency_per_week=14.0,
                    passengers=1.5  # Sometimes carpooling
                ),
                TransportationData(
                    mode=TransportMode.CAR_GASOLINE,
                    distance_km=12.0,
                    frequency_per_week=8.0,
                    passengers=1
                ),
                TransportationData(
                    mode=TransportMode.PLANE_DOMESTIC,
                    distance_km=1200.0,
                    frequency_per_week=0.2,
                    passengers=4  # Family vacation
                )
            ],
            energy_consumption=[
                EnergyConsumptionData(
                    source=EnergySource.GRID_ELECTRICITY,
                    monthly_consumption=1200.0,
                    home_size_sqm=180.0,
                    occupants=4,
                    green_energy_percentage=0.0
                ),
                EnergyConsumptionData(
                    source=EnergySource.NATURAL_GAS,
                    monthly_consumption=400.0,
                    occupants=4,
                    green_energy_percentage=0.0
                )
            ],
            dietary=[
                DietaryData(
                    category=FoodCategory.BEEF,
                    weekly_servings=6.0,
                    serving_size_g=150.0,
                    local_percentage=10.0,
                    organic_percentage=0.0
                ),
                DietaryData(
                    category=FoodCategory.CHICKEN,
                    weekly_servings=8.0,
                    serving_size_g=150.0,
                    local_percentage=20.0,
                    organic_percentage=5.0
                ),
                DietaryData(
                    category=FoodCategory.PORK,
                    weekly_servings=3.0,
                    serving_size_g=120.0,
                    local_percentage=15.0,
                    organic_percentage=0.0
                ),
                DietaryData(
                    category=FoodCategory.DAIRY,
                    weekly_servings=21.0,
                    serving_size_g=200.0,
                    local_percentage=30.0,
                    organic_percentage=10.0
                ),
                DietaryData(
                    category=FoodCategory.VEGETABLES,
                    weekly_servings=20.0,
                    serving_size_g=100.0,
                    local_percentage=40.0,
                    organic_percentage=20.0
                ),
                DietaryData(
                    category=FoodCategory.PROCESSED_FOOD,
                    weekly_servings=14.0,
                    serving_size_g=150.0,
                    local_percentage=10.0,
                    organic_percentage=5.0
                )
            ],
            consumption=[
                ConsumptionData(
                    category=ConsumptionCategory.CLOTHING,
                    monthly_spending_usd=300.0,
                    items_purchased=8,
                    second_hand_percentage=20.0
                ),
                ConsumptionData(
                    category=ConsumptionCategory.ELECTRONICS,
                    monthly_spending_usd=150.0,
                    items_purchased=2,
                    second_hand_percentage=5.0
                ),
                ConsumptionData(
                    category=ConsumptionCategory.FURNITURE,
                    monthly_spending_usd=100.0,
                    items_purchased=1,
                    second_hand_percentage=40.0
                )
            ]
        )
        
        return {
            "profile": user_profile,
            "footprint": footprint_data,
            "description": "Suburban family with traditional American lifestyle, high meat consumption, SUV"
        }
    
    @staticmethod
    def get_eco_conscious_student() -> Dict[str, Any]:
        """Environmentally conscious student with low-impact lifestyle."""
        user_profile = UserProfile(
            user_id="eco-student-001",
            name="Emma Rodriguez",
            email="emma.rodriguez@example.com",
            country="US",
            household_size=1,
            income_bracket="low"
        )
        
        footprint_data = CarbonFootprintEntry(
            user_id=user_profile.user_id,
            transportation=[
                TransportationData(
                    mode=TransportMode.BICYCLE,
                    distance_km=8.0,
                    frequency_per_week=10.0,
                    passengers=1
                ),
                TransportationData(
                    mode=TransportMode.BUS,
                    distance_km=15.0,
                    frequency_per_week=4.0,
                    passengers=1
                ),
                TransportationData(
                    mode=TransportMode.TRAIN,
                    distance_km=300.0,
                    frequency_per_week=0.1,
                    passengers=1
                )
            ],
            energy_consumption=[
                EnergyConsumptionData(
                    source=EnergySource.GRID_ELECTRICITY,
                    monthly_consumption=200.0,
                    home_size_sqm=35.0,
                    occupants=1,
                    green_energy_percentage=80.0
                )
            ],
            dietary=[
                DietaryData(
                    category=FoodCategory.CHICKEN,
                    weekly_servings=1.0,
                    serving_size_g=100.0,
                    local_percentage=80.0,
                    organic_percentage=70.0
                ),
                DietaryData(
                    category=FoodCategory.VEGETABLES,
                    weekly_servings=21.0,
                    serving_size_g=120.0,
                    local_percentage=90.0,
                    organic_percentage=80.0
                ),
                DietaryData(
                    category=FoodCategory.FRUITS,
                    weekly_servings=14.0,
                    serving_size_g=100.0,
                    local_percentage=85.0,
                    organic_percentage=75.0
                ),
                DietaryData(
                    category=FoodCategory.GRAINS,
                    weekly_servings=14.0,
                    serving_size_g=80.0,
                    local_percentage=60.0,
                    organic_percentage=90.0
                ),
                DietaryData(
                    category=FoodCategory.DAIRY,
                    weekly_servings=3.0,
                    serving_size_g=150.0,
                    local_percentage=70.0,
                    organic_percentage=80.0
                )
            ],
            consumption=[
                ConsumptionData(
                    category=ConsumptionCategory.CLOTHING,
                    monthly_spending_usd=40.0,
                    items_purchased=2,
                    second_hand_percentage=90.0
                ),
                ConsumptionData(
                    category=ConsumptionCategory.ELECTRONICS,
                    monthly_spending_usd=20.0,
                    items_purchased=0,
                    second_hand_percentage=80.0
                ),
                ConsumptionData(
                    category=ConsumptionCategory.BOOKS_MEDIA,
                    monthly_spending_usd=15.0,
                    items_purchased=3,
                    second_hand_percentage=95.0
                )
            ]
        )
        
        return {
            "profile": user_profile,
            "footprint": footprint_data,
            "description": "Eco-conscious student with plant-based diet, cycling, minimal consumption"
        }
    
    @staticmethod
    def get_high_impact_executive() -> Dict[str, Any]:
        """Business executive with high-impact lifestyle."""
        user_profile = UserProfile(
            user_id="exec-001",
            name="Robert Williams",
            email="robert.williams@example.com",
            country="US",
            household_size=3,
            income_bracket="high"
        )
        
        footprint_data = CarbonFootprintEntry(
            user_id=user_profile.user_id,
            transportation=[
                TransportationData(
                    mode=TransportMode.CAR_GASOLINE,
                    distance_km=30.0,
                    frequency_per_week=10.0,
                    passengers=1
                ),
                TransportationData(
                    mode=TransportMode.PLANE_INTERNATIONAL,
                    distance_km=2500.0,
                    frequency_per_week=0.8,
                    passengers=1
                ),
                TransportationData(
                    mode=TransportMode.PLANE_DOMESTIC,
                    distance_km=800.0,
                    frequency_per_week=1.0,
                    passengers=1
                )
            ],
            energy_consumption=[
                EnergyConsumptionData(
                    source=EnergySource.GRID_ELECTRICITY,
                    monthly_consumption=2000.0,
                    home_size_sqm=300.0,
                    occupants=3,
                    green_energy_percentage=10.0
                ),
                EnergyConsumptionData(
                    source=EnergySource.NATURAL_GAS,
                    monthly_consumption=600.0,
                    occupants=3,
                    green_energy_percentage=0.0
                )
            ],
            dietary=[
                DietaryData(
                    category=FoodCategory.BEEF,
                    weekly_servings=5.0,
                    serving_size_g=200.0,
                    local_percentage=5.0,
                    organic_percentage=0.0
                ),
                DietaryData(
                    category=FoodCategory.FISH,
                    weekly_servings=4.0,
                    serving_size_g=150.0,
                    local_percentage=10.0,
                    organic_percentage=5.0
                ),
                DietaryData(
                    category=FoodCategory.DAIRY,
                    weekly_servings=14.0,
                    serving_size_g=200.0,
                    local_percentage=20.0,
                    organic_percentage=10.0
                ),
                DietaryData(
                    category=FoodCategory.PROCESSED_FOOD,
                    weekly_servings=10.0,
                    serving_size_g=200.0,
                    local_percentage=5.0,
                    organic_percentage=0.0
                )
            ],
            consumption=[
                ConsumptionData(
                    category=ConsumptionCategory.CLOTHING,
                    monthly_spending_usd=500.0,
                    items_purchased=5,
                    second_hand_percentage=0.0
                ),
                ConsumptionData(
                    category=ConsumptionCategory.ELECTRONICS,
                    monthly_spending_usd=300.0,
                    items_purchased=2,
                    second_hand_percentage=0.0
                ),
                ConsumptionData(
                    category=ConsumptionCategory.FURNITURE,
                    monthly_spending_usd=200.0,
                    items_purchased=1,
                    second_hand_percentage=10.0
                )
            ]
        )
        
        return {
            "profile": user_profile,
            "footprint": footprint_data,
            "description": "Business executive with frequent flying, luxury consumption, large home"
        }
    
    @staticmethod
    def get_rural_family() -> Dict[str, Any]:
        """Rural family with traditional lifestyle."""
        user_profile = UserProfile(
            user_id="rural-family-001",
            name="Linda Thompson",
            email="linda.thompson@example.com",
            country="US",
            household_size=5,
            income_bracket="middle"
        )
        
        footprint_data = CarbonFootprintEntry(
            user_id=user_profile.user_id,
            transportation=[
                TransportationData(
                    mode=TransportMode.CAR_GASOLINE,
                    distance_km=40.0,
                    frequency_per_week=14.0,
                    passengers=1.2
                ),
                TransportationData(
                    mode=TransportMode.CAR_DIESEL,
                    distance_km=60.0,
                    frequency_per_week=3.0,
                    passengers=1
                )
            ],
            energy_consumption=[
                EnergyConsumptionData(
                    source=EnergySource.GRID_ELECTRICITY,
                    monthly_consumption=800.0,
                    home_size_sqm=200.0,
                    occupants=5,
                    green_energy_percentage=0.0
                ),
                EnergyConsumptionData(
                    source=EnergySource.HEATING_OIL,
                    monthly_consumption=300.0,
                    occupants=5,
                    green_energy_percentage=0.0
                )
            ],
            dietary=[
                DietaryData(
                    category=FoodCategory.BEEF,
                    weekly_servings=8.0,
                    serving_size_g=180.0,
                    local_percentage=60.0,
                    organic_percentage=20.0
                ),
                DietaryData(
                    category=FoodCategory.PORK,
                    weekly_servings=5.0,
                    serving_size_g=150.0,
                    local_percentage=70.0,
                    organic_percentage=15.0
                ),
                DietaryData(
                    category=FoodCategory.DAIRY,
                    weekly_servings=28.0,
                    serving_size_g=200.0,
                    local_percentage=80.0,
                    organic_percentage=30.0
                ),
                DietaryData(
                    category=FoodCategory.VEGETABLES,
                    weekly_servings=25.0,
                    serving_size_g=120.0,
                    local_percentage=90.0,
                    organic_percentage=50.0
                )
            ],
            consumption=[
                ConsumptionData(
                    category=ConsumptionCategory.CLOTHING,
                    monthly_spending_usd=200.0,
                    items_purchased=6,
                    second_hand_percentage=50.0
                ),
                ConsumptionData(
                    category=ConsumptionCategory.FURNITURE,
                    monthly_spending_usd=80.0,
                    items_purchased=1,
                    second_hand_percentage=60.0
                )
            ]
        )
        
        return {
            "profile": user_profile,
            "footprint": footprint_data,
            "description": "Rural family with long commutes, local food, heating oil"
        }
    
    @staticmethod
    def get_all_scenarios() -> List[Dict[str, Any]]:
        """Get all example scenarios."""
        return [
            ExampleScenarios.get_urban_professional(),
            ExampleScenarios.get_suburban_family(),
            ExampleScenarios.get_eco_conscious_student(),
            ExampleScenarios.get_high_impact_executive(),
            ExampleScenarios.get_rural_family()
        ]
    
    @staticmethod
    def get_scenario_comparison() -> Dict[str, Any]:
        """Get comparison data for all scenarios."""
        scenarios = ExampleScenarios.get_all_scenarios()
        
        comparison = {
            "scenarios": [],
            "summary": {
                "lowest_footprint": None,
                "highest_footprint": None,
                "average_footprint": 0,
                "range_tons": 0
            }
        }
        
        footprints = []
        
        for scenario in scenarios:
            # This would normally involve calculating the footprint
            # For demo purposes, we'll use estimated values
            estimated_footprint = {
                "urban-prof-001": 8.5,
                "suburban-family-001": 16.2,
                "eco-student-001": 2.8,
                "exec-001": 35.6,
                "rural-family-001": 12.4
            }
            
            user_id = scenario["profile"].user_id
            footprint_tons = estimated_footprint.get(user_id, 10.0)
            footprints.append(footprint_tons)
            
            comparison["scenarios"].append({
                "name": scenario["profile"].name,
                "description": scenario["description"],
                "footprint_tons": footprint_tons,
                "user_id": user_id
            })
        
        # Calculate summary statistics
        comparison["summary"]["lowest_footprint"] = min(footprints)
        comparison["summary"]["highest_footprint"] = max(footprints)
        comparison["summary"]["average_footprint"] = sum(footprints) / len(footprints)
        comparison["summary"]["range_tons"] = max(footprints) - min(footprints)
        
        return comparison


def create_demo_database():
    """Create demo database with example scenarios."""
    from carbon_footprint_optimizer.utils.data_service import data_service
    from carbon_footprint_optimizer.core.calculator import CarbonFootprintCalculator
    
    calculator = CarbonFootprintCalculator()
    scenarios = ExampleScenarios.get_all_scenarios()
    
    created_users = []
    
    for scenario in scenarios:
        try:
            # Create user
            user_id = data_service.create_user(scenario["profile"])
            created_users.append(user_id)
            
            # Calculate and save footprint
            summary = calculator.calculate_footprint(scenario["footprint"])
            data_service.save_footprint_entry(scenario["footprint"], summary)
            
            print(f"Created demo user: {scenario['profile'].name} ({user_id})")
            print(f"  Footprint: {summary.total_co2_tons:.2f} tons CO2e/year")
            
        except Exception as e:
            print(f"Error creating demo user {scenario['profile'].name}: {e}")
    
    return created_users


if __name__ == "__main__":
    # Run this to create demo data
    print("Creating demo database...")
    users = create_demo_database()
    print(f"\nDemo database created with {len(users)} users:")
    for user_id in users:
        print(f"  - {user_id}")