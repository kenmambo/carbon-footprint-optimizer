"""
Carbon footprint calculation engine.

This module contains the core calculation logic for computing carbon footprints
based on user input data and emission factors.
"""

from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import numpy as np
from ..models.schemas import (
    CarbonFootprintEntry, EmissionResult, FootprintSummary,
    TransportationData, EnergyConsumptionData, DietaryData, ConsumptionData,
    TransportMode, EnergySource, FoodCategory, ConsumptionCategory
)
from ..models.emission_factors import EmissionFactors


class CarbonFootprintCalculator:
    """Main calculator for carbon footprint analysis."""
    
    def __init__(self, country: str = "US"):
        """Initialize calculator with regional settings."""
        self.country = country
        self.emission_factors = EmissionFactors()
    
    def calculate_transportation_emissions(self, transport_data: List[TransportationData]) -> List[EmissionResult]:
        """Calculate emissions from transportation data."""
        results = []
        
        for transport in transport_data:
            # Get base emission factor
            emission_factor = self.emission_factors.get_transport_factor(transport.mode, self.country)
            
            # Calculate weekly emissions
            weekly_km = transport.distance_km * transport.frequency_per_week
            weekly_emissions = weekly_km * emission_factor
            
            # Adjust for carpooling/passenger sharing
            if transport.passengers > 1:
                weekly_emissions /= transport.passengers
            
            # Convert to annual emissions
            annual_emissions = weekly_emissions * 52
            
            # Special handling for aviation (radiative forcing)
            if transport.mode in [TransportMode.PLANE_DOMESTIC, TransportMode.PLANE_INTERNATIONAL]:
                rf_multiplier = self.emission_factors.TRANSPORTATION[transport.mode]["radiative_forcing_multiplier"]
                annual_emissions *= rf_multiplier
            
            # Custom efficiency calculation if provided
            if transport.fuel_efficiency is not None:
                transport_info = self.emission_factors.TRANSPORTATION[transport.mode]
                if "fuel_factor_per_liter" in transport_info:
                    # Fuel-based calculation
                    fuel_consumption_l = (weekly_km * transport.fuel_efficiency) / 100
                    fuel_emissions = fuel_consumption_l * transport_info["fuel_factor_per_liter"]
                    annual_emissions = fuel_emissions * 52 / transport.passengers
            
            result = EmissionResult(
                category="Transportation",
                subcategory=transport.mode.value,
                co2_equivalent_kg=annual_emissions,
                percentage_of_total=0.0,  # Will be calculated later
                emission_factor_used=f"{emission_factor:.3f} kg CO2e/km",
                calculation_details={
                    "weekly_km": weekly_km,
                    "emission_factor": emission_factor,
                    "passengers": transport.passengers,
                    "annual_km": weekly_km * 52
                }
            )
            results.append(result)
        
        return results
    
    def calculate_energy_emissions(self, energy_data: List[EnergyConsumptionData]) -> List[EmissionResult]:
        """Calculate emissions from energy consumption."""
        results = []
        
        for energy in energy_data:
            # Get emission factor
            emission_factor = self.emission_factors.get_energy_factor(energy.source, self.country)
            
            # Calculate monthly emissions
            monthly_emissions = energy.monthly_consumption * emission_factor
            
            # Adjust for green energy percentage
            if energy.green_energy_percentage > 0:
                green_reduction = (energy.green_energy_percentage / 100) * 0.95  # 95% reduction for green energy
                monthly_emissions *= (1 - green_reduction)
            
            # Adjust for number of occupants
            per_person_emissions = monthly_emissions / energy.occupants
            
            # Convert to annual emissions
            annual_emissions = per_person_emissions * 12
            
            result = EmissionResult(
                category="Energy",
                subcategory=energy.source.value,
                co2_equivalent_kg=annual_emissions,
                percentage_of_total=0.0,
                emission_factor_used=f"{emission_factor:.3f} kg CO2e/kWh",
                calculation_details={
                    "monthly_consumption": energy.monthly_consumption,
                    "emission_factor": emission_factor,
                    "occupants": energy.occupants,
                    "green_energy_reduction": energy.green_energy_percentage
                }
            )
            results.append(result)
        
        return results
    
    def calculate_dietary_emissions(self, dietary_data: List[DietaryData]) -> List[EmissionResult]:
        """Calculate emissions from dietary consumption."""
        results = []
        
        for diet in dietary_data:
            # Get emission factor with local/organic adjustments
            is_local = diet.local_percentage > 50
            is_organic = diet.organic_percentage > 50
            emission_factor = self.emission_factors.get_food_factor(
                diet.category, is_local, is_organic, self.country
            )
            
            # Calculate weekly consumption in kg
            weekly_kg = (diet.weekly_servings * diet.serving_size_g) / 1000
            
            # Calculate weekly emissions
            weekly_emissions = weekly_kg * emission_factor
            
            # Apply local/organic percentage adjustments more precisely
            if diet.local_percentage > 0 and diet.local_percentage <= 50:
                local_factor = self.emission_factors.FOOD[diet.category].get("local_reduction_factor", 1.0)
                local_adjustment = 1 - (diet.local_percentage / 100) * (1 - local_factor)
                weekly_emissions *= local_adjustment
            
            if diet.organic_percentage > 0 and diet.organic_percentage <= 50:
                organic_factor = self.emission_factors.FOOD[diet.category].get("organic_factor", 1.0)
                organic_adjustment = 1 + (diet.organic_percentage / 100) * (organic_factor - 1)
                weekly_emissions *= organic_adjustment
            
            # Convert to annual emissions
            annual_emissions = weekly_emissions * 52
            
            result = EmissionResult(
                category="Food",
                subcategory=diet.category.value,
                co2_equivalent_kg=annual_emissions,
                percentage_of_total=0.0,
                emission_factor_used=f"{emission_factor:.3f} kg CO2e/kg",
                calculation_details={
                    "weekly_kg": weekly_kg,
                    "emission_factor": emission_factor,
                    "local_percentage": diet.local_percentage,
                    "organic_percentage": diet.organic_percentage,
                    "annual_kg": weekly_kg * 52
                }
            )
            results.append(result)
        
        return results
    
    def calculate_consumption_emissions(self, consumption_data: List[ConsumptionData]) -> List[EmissionResult]:
        """Calculate emissions from consumer goods consumption."""
        results = []
        
        for consumption in consumption_data:
            # Get emission factor
            is_second_hand = consumption.second_hand_percentage > 50
            emission_factor = self.emission_factors.get_consumption_factor(
                consumption.category, is_second_hand
            )
            
            # Calculate monthly emissions
            monthly_emissions = consumption.monthly_spending_usd * emission_factor
            
            # Apply second-hand percentage adjustment more precisely
            if consumption.second_hand_percentage > 0 and consumption.second_hand_percentage <= 50:
                second_hand_factor = self.emission_factors.CONSUMPTION[consumption.category].get("second_hand_factor", 0.2)
                second_hand_adjustment = 1 - (consumption.second_hand_percentage / 100) * (1 - second_hand_factor)
                monthly_emissions *= second_hand_adjustment
            
            # Convert to annual emissions
            annual_emissions = monthly_emissions * 12
            
            result = EmissionResult(
                category="Consumption",
                subcategory=consumption.category.value,
                co2_equivalent_kg=annual_emissions,
                percentage_of_total=0.0,
                emission_factor_used=f"{emission_factor:.3f} kg CO2e/USD",
                calculation_details={
                    "monthly_spending": consumption.monthly_spending_usd,
                    "emission_factor": emission_factor,
                    "second_hand_percentage": consumption.second_hand_percentage,
                    "items_per_month": consumption.items_purchased
                }
            )
            results.append(result)
        
        return results
    
    def calculate_footprint(self, entry: CarbonFootprintEntry, 
                          period_days: int = 365) -> FootprintSummary:
        """Calculate complete carbon footprint summary."""
        # Calculate emissions for each category
        transport_results = self.calculate_transportation_emissions(entry.transportation)
        energy_results = self.calculate_energy_emissions(entry.energy_consumption)
        dietary_results = self.calculate_dietary_emissions(entry.dietary)
        consumption_results = self.calculate_consumption_emissions(entry.consumption)
        
        # Combine all results
        all_results = transport_results + energy_results + dietary_results + consumption_results
        
        # Calculate total emissions
        total_emissions = sum(result.co2_equivalent_kg for result in all_results)
        
        # Calculate percentages
        for result in all_results:
            result.percentage_of_total = (result.co2_equivalent_kg / total_emissions * 100) if total_emissions > 0 else 0
        
        # Calculate percentiles
        global_percentile = self._calculate_global_percentile(total_emissions / 1000)  # Convert to tons
        country_percentile = self._calculate_country_percentile(total_emissions / 1000)
        
        # Create summary
        period_start = entry.entry_date - timedelta(days=period_days)
        summary = FootprintSummary(
            user_id=entry.user_id,
            period_start=period_start,
            period_end=entry.entry_date,
            total_co2_kg=total_emissions,
            total_co2_tons=total_emissions / 1000,
            emissions_by_category=all_results,
            global_percentile=global_percentile,
            country_percentile=country_percentile
        )
        
        return summary
    
    def _calculate_global_percentile(self, annual_tons: float) -> float:
        """Calculate percentile compared to global average."""
        global_avg = self.emission_factors.GLOBAL_AVERAGES["annual_per_capita_tons"]
        # Simple percentile calculation - in real implementation, use historical data
        return min(100, max(0, 50 + (annual_tons - global_avg) / global_avg * 30))
    
    def _calculate_country_percentile(self, annual_tons: float) -> float:
        """Calculate percentile compared to country average."""
        # Country-specific averages (simplified)
        country_averages = {
            "US": 16.0, "EU": 8.0, "UK": 8.5, "CA": 15.6, "AU": 17.1,
            "JP": 8.7, "CN": 7.4, "IN": 1.9
        }
        country_avg = country_averages.get(self.country, 4.8)  # Default to global average
        return min(100, max(0, 50 + (annual_tons - country_avg) / country_avg * 30))
    
    def calculate_category_breakdown(self, summary: FootprintSummary) -> Dict[str, float]:
        """Calculate emissions breakdown by major categories."""
        breakdown = {"Transportation": 0, "Energy": 0, "Food": 0, "Consumption": 0}
        
        for result in summary.emissions_by_category:
            breakdown[result.category] += result.co2_equivalent_kg
        
        return breakdown
    
    def calculate_trends(self, summaries: List[FootprintSummary]) -> Dict[str, List[Tuple[datetime, float]]]:
        """Calculate emission trends over time."""
        if len(summaries) < 2:
            return {}
        
        # Sort by date
        sorted_summaries = sorted(summaries, key=lambda x: x.calculation_date)
        
        trends = {
            "total": [(s.calculation_date, s.total_co2_tons) for s in sorted_summaries],
            "transportation": [],
            "energy": [],
            "food": [],
            "consumption": []
        }
        
        for summary in sorted_summaries:
            breakdown = self.calculate_category_breakdown(summary)
            trends["transportation"].append((summary.calculation_date, breakdown["Transportation"] / 1000))
            trends["energy"].append((summary.calculation_date, breakdown["Energy"] / 1000))
            trends["food"].append((summary.calculation_date, breakdown["Food"] / 1000))
            trends["consumption"].append((summary.calculation_date, breakdown["Consumption"] / 1000))
        
        return trends