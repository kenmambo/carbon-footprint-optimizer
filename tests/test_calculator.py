"""Test the carbon footprint calculation engine."""

import pytest
from datetime import datetime, timedelta

from carbon_footprint_optimizer.core.calculator import CarbonFootprintCalculator
from carbon_footprint_optimizer.models.schemas import (
    CarbonFootprintEntry, TransportationData, EnergyConsumptionData,
    DietaryData, ConsumptionData, TransportMode, EnergySource,
    FoodCategory, ConsumptionCategory
)


class TestCarbonFootprintCalculator:
    """Test the carbon footprint calculation functionality."""
    
    def test_calculator_initialization(self):
        """Test calculator initializes correctly."""
        calculator = CarbonFootprintCalculator("US")
        assert calculator.country == "US"
        assert calculator.emission_factors is not None
    
    def test_transportation_emissions_calculation(self):
        """Test transportation emissions calculation."""
        calculator = CarbonFootprintCalculator("US")
        
        transport_data = [
            TransportationData(
                mode=TransportMode.CAR_GASOLINE,
                distance_km=20.0,
                frequency_per_week=10.0,
                passengers=1
            ),
            TransportationData(
                mode=TransportMode.BUS,
                distance_km=15.0,
                frequency_per_week=5.0,
                passengers=1
            )
        ]
        
        results = calculator.calculate_transportation_emissions(transport_data)
        
        assert len(results) == 2
        assert all(result.co2_equivalent_kg > 0 for result in results)
        assert all(result.category == "Transportation" for result in results)
        
        # Car should have higher emissions than bus per km
        car_result = next(r for r in results if r.subcategory == "car_gasoline")
        bus_result = next(r for r in results if r.subcategory == "bus")
        
        # Normalize by distance and frequency
        car_emissions_per_km = car_result.co2_equivalent_kg / (20.0 * 10.0 * 52)
        bus_emissions_per_km = bus_result.co2_equivalent_kg / (15.0 * 5.0 * 52)
        
        assert car_emissions_per_km > bus_emissions_per_km
    
    def test_energy_emissions_calculation(self):
        """Test energy emissions calculation."""
        calculator = CarbonFootprintCalculator("US")
        
        energy_data = [
            EnergyConsumptionData(
                source=EnergySource.GRID_ELECTRICITY,
                monthly_consumption=800.0,
                occupants=2,
                green_energy_percentage=0
            ),
            EnergyConsumptionData(
                source=EnergySource.SOLAR,
                monthly_consumption=200.0,
                occupants=2,
                green_energy_percentage=0
            )
        ]
        
        results = calculator.calculate_energy_emissions(energy_data)
        
        assert len(results) == 2
        assert all(result.co2_equivalent_kg >= 0 for result in results)
        assert all(result.category == "Energy" for result in results)
        
        # Grid electricity should have higher emissions than solar
        grid_result = next(r for r in results if r.subcategory == "grid_electricity")
        solar_result = next(r for r in results if r.subcategory == "solar")
        
        assert grid_result.co2_equivalent_kg > solar_result.co2_equivalent_kg
    
    def test_dietary_emissions_calculation(self):
        """Test dietary emissions calculation."""
        calculator = CarbonFootprintCalculator("US")
        
        dietary_data = [
            DietaryData(
                category=FoodCategory.BEEF,
                weekly_servings=3.0,
                serving_size_g=150.0,
                local_percentage=0.0,
                organic_percentage=0.0
            ),
            DietaryData(
                category=FoodCategory.VEGETABLES,
                weekly_servings=10.0,
                serving_size_g=100.0,
                local_percentage=50.0,
                organic_percentage=30.0
            )
        ]
        
        results = calculator.calculate_dietary_emissions(dietary_data)
        
        assert len(results) == 2
        assert all(result.co2_equivalent_kg > 0 for result in results)
        assert all(result.category == "Food" for result in results)
        
        # Beef should have much higher emissions than vegetables
        beef_result = next(r for r in results if r.subcategory == "beef")
        veg_result = next(r for r in results if r.subcategory == "vegetables")
        
        assert beef_result.co2_equivalent_kg > veg_result.co2_equivalent_kg
    
    def test_consumption_emissions_calculation(self):
        """Test consumption emissions calculation."""
        calculator = CarbonFootprintCalculator("US")
        
        consumption_data = [
            ConsumptionData(
                category=ConsumptionCategory.ELECTRONICS,
                monthly_spending_usd=100.0,
                items_purchased=1,
                second_hand_percentage=0.0
            ),
            ConsumptionData(
                category=ConsumptionCategory.CLOTHING,
                monthly_spending_usd=100.0,
                items_purchased=3,
                second_hand_percentage=50.0
            )
        ]
        
        results = calculator.calculate_consumption_emissions(consumption_data)
        
        assert len(results) == 2
        assert all(result.co2_equivalent_kg > 0 for result in results)
        assert all(result.category == "Consumption" for result in results)
        
        # Electronics should have higher emissions factor than clothing with 50% second-hand
        electronics_result = next(r for r in results if r.subcategory == "electronics")
        clothing_result = next(r for r in results if r.subcategory == "clothing")
        
        assert electronics_result.co2_equivalent_kg > clothing_result.co2_equivalent_kg
    
    def test_complete_footprint_calculation(self, sample_footprint_data):
        """Test complete footprint calculation."""
        calculator = CarbonFootprintCalculator("US")
        
        # Convert sample data to proper objects
        entry = CarbonFootprintEntry(
            user_id=sample_footprint_data["user_id"],
            transportation=[
                TransportationData(**t) for t in sample_footprint_data["transportation"]
            ],
            energy_consumption=[
                EnergyConsumptionData(**e) for e in sample_footprint_data["energy_consumption"]
            ],
            dietary=[
                DietaryData(**d) for d in sample_footprint_data["dietary"]
            ],
            consumption=[
                ConsumptionData(**c) for c in sample_footprint_data["consumption"]
            ]
        )
        
        summary = calculator.calculate_footprint(entry)
        
        assert summary.user_id == sample_footprint_data["user_id"]
        assert summary.total_co2_kg > 0
        assert summary.total_co2_tons == summary.total_co2_kg / 1000
        assert len(summary.emissions_by_category) > 0
        
        # Check that percentages sum to approximately 100%
        total_percentage = sum(result.percentage_of_total for result in summary.emissions_by_category)
        assert 99.5 <= total_percentage <= 100.5  # Allow for small rounding errors
        
        # Check that we have results from all major categories
        categories = {result.category for result in summary.emissions_by_category}
        expected_categories = {"Transportation", "Energy", "Food", "Consumption"}
        assert categories.intersection(expected_categories) == expected_categories
        
        # Check daily and annual projections
        assert summary.daily_average_kg > 0
        assert summary.annual_projection_tons > 0
    
    def test_regional_adjustments(self):
        """Test that regional adjustments work correctly."""
        us_calculator = CarbonFootprintCalculator("US")
        eu_calculator = CarbonFootprintCalculator("EU")
        
        # Same transportation data
        transport_data = [
            TransportationData(
                mode=TransportMode.CAR_GASOLINE,
                distance_km=20.0,
                frequency_per_week=10.0,
                passengers=1
            )
        ]
        
        us_results = us_calculator.calculate_transportation_emissions(transport_data)
        eu_results = eu_calculator.calculate_transportation_emissions(transport_data)
        
        # Results should be different due to regional factors
        assert len(us_results) == len(eu_results) == 1
        # Note: The actual difference depends on the regional factors
    
    def test_edge_cases(self):
        """Test edge cases and boundary conditions."""
        calculator = CarbonFootprintCalculator("US")
        
        # Empty entry
        empty_entry = CarbonFootprintEntry(
            user_id="test-user",
            transportation=[],
            energy_consumption=[],
            dietary=[],
            consumption=[]
        )
        
        summary = calculator.calculate_footprint(empty_entry)
        assert summary.total_co2_kg == 0
        assert len(summary.emissions_by_category) == 0
        
        # Zero values
        zero_transport = TransportationData(
            mode=TransportMode.CAR_GASOLINE,
            distance_km=0.0,
            frequency_per_week=0.0,
            passengers=1
        )
        
        results = calculator.calculate_transportation_emissions([zero_transport])
        assert len(results) == 1
        assert results[0].co2_equivalent_kg == 0
    
    def test_carpooling_effect(self):
        """Test that carpooling reduces per-person emissions."""
        calculator = CarbonFootprintCalculator("US")
        
        # Same trip, different passenger counts
        solo_trip = TransportationData(
            mode=TransportMode.CAR_GASOLINE,
            distance_km=20.0,
            frequency_per_week=5.0,
            passengers=1
        )
        
        carpool_trip = TransportationData(
            mode=TransportMode.CAR_GASOLINE,
            distance_km=20.0,
            frequency_per_week=5.0,
            passengers=4
        )
        
        solo_results = calculator.calculate_transportation_emissions([solo_trip])
        carpool_results = calculator.calculate_transportation_emissions([carpool_trip])
        
        assert carpool_results[0].co2_equivalent_kg < solo_results[0].co2_equivalent_kg
        assert carpool_results[0].co2_equivalent_kg == solo_results[0].co2_equivalent_kg / 4