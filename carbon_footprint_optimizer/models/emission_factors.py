"""
Emission factors database for carbon footprint calculations.

This module contains comprehensive emission factors from various authoritative sources
including EPA, IPCC, and other environmental organizations.
"""

from typing import Dict, Any
from .schemas import TransportMode, EnergySource, FoodCategory, ConsumptionCategory


class EmissionFactors:
    """
    Centralized emission factors database.
    
    All emission factors are in kg CO2 equivalent unless otherwise specified.
    Sources: EPA, DEFRA, IPCC, and other environmental agencies.
    """
    
    # Transportation emission factors (kg CO2e per km)
    TRANSPORTATION: Dict[TransportMode, Dict[str, Any]] = {
        TransportMode.CAR_GASOLINE: {
            "emission_factor_per_km": 0.192,  # kg CO2e/km (average car)
            "fuel_factor_per_liter": 2.31,  # kg CO2e/L gasoline
            "average_efficiency_l_per_100km": 8.3,
            "source": "EPA 2023"
        },
        TransportMode.CAR_DIESEL: {
            "emission_factor_per_km": 0.171,  # kg CO2e/km
            "fuel_factor_per_liter": 2.68,  # kg CO2e/L diesel
            "average_efficiency_l_per_100km": 6.4,
            "source": "EPA 2023"
        },
        TransportMode.CAR_ELECTRIC: {
            "emission_factor_per_km": 0.053,  # kg CO2e/km (average grid)
            "efficiency_kwh_per_100km": 20.0,
            "grid_intensity_kg_co2_per_kwh": 0.265,  # US average
            "source": "EPA eGRID 2023"
        },
        TransportMode.CAR_HYBRID: {
            "emission_factor_per_km": 0.109,  # kg CO2e/km
            "fuel_factor_per_liter": 2.31,
            "average_efficiency_l_per_100km": 4.7,
            "source": "EPA 2023"
        },
        TransportMode.BUS: {
            "emission_factor_per_km": 0.089,  # kg CO2e/km per passenger
            "average_occupancy": 12.4,
            "total_emissions_per_km": 1.1,
            "source": "Transit Cooperative Research Program"
        },
        TransportMode.TRAIN: {
            "emission_factor_per_km": 0.041,  # kg CO2e/km per passenger
            "electric_factor": 0.028,
            "diesel_factor": 0.085,
            "source": "International Energy Agency"
        },
        TransportMode.PLANE_DOMESTIC: {
            "emission_factor_per_km": 0.255,  # kg CO2e/km per passenger
            "radiative_forcing_multiplier": 1.9,  # For high-altitude effects
            "source": "IPCC Aviation Guidelines"
        },
        TransportMode.PLANE_INTERNATIONAL: {
            "emission_factor_per_km": 0.195,  # kg CO2e/km per passenger (more efficient)
            "radiative_forcing_multiplier": 1.9,
            "source": "IPCC Aviation Guidelines"
        },
        TransportMode.MOTORCYCLE: {
            "emission_factor_per_km": 0.113,  # kg CO2e/km
            "fuel_factor_per_liter": 2.31,
            "average_efficiency_l_per_100km": 4.9,
            "source": "EPA 2023"
        },
        TransportMode.BICYCLE: {
            "emission_factor_per_km": 0.005,  # Minimal emissions from manufacturing
            "manufacturing_impact_kg_co2": 96,  # Lifecycle emissions
            "lifespan_km": 19200,  # Average bicycle lifespan
            "source": "Lifecycle Assessment Studies"
        },
        TransportMode.WALKING: {
            "emission_factor_per_km": 0.0,  # No direct emissions
            "source": "Zero emissions transport"
        }
    }
    
    # Energy consumption emission factors
    ENERGY: Dict[EnergySource, Dict[str, Any]] = {
        EnergySource.GRID_ELECTRICITY: {
            "emission_factor_per_kwh": 0.265,  # kg CO2e/kWh (US average)
            "regional_factors": {
                "US": 0.265,
                "EU": 0.198,
                "UK": 0.186,
                "CA": 0.120,  # Canada
                "AU": 0.410,  # Australia
                "CN": 0.555,  # China
                "IN": 0.650   # India
            },
            "source": "EPA eGRID 2023, IEA Statistics"
        },
        EnergySource.SOLAR: {
            "emission_factor_per_kwh": 0.018,  # Lifecycle emissions
            "manufacturing_impact": 0.015,
            "installation_impact": 0.003,
            "source": "IPCC Lifecycle Assessment"
        },
        EnergySource.WIND: {
            "emission_factor_per_kwh": 0.013,  # Lifecycle emissions
            "manufacturing_impact": 0.010,
            "installation_impact": 0.003,
            "source": "IPCC Lifecycle Assessment"
        },
        EnergySource.NATURAL_GAS: {
            "emission_factor_per_kwh": 0.181,  # kg CO2e/kWh
            "emission_factor_per_m3": 1.83,   # kg CO2e/m³
            "heating_value_kwh_per_m3": 10.1,
            "source": "EPA Natural Gas Factors"
        },
        EnergySource.HEATING_OIL: {
            "emission_factor_per_liter": 2.52,  # kg CO2e/L
            "heating_value_kwh_per_liter": 9.6,
            "emission_factor_per_kwh": 0.263,
            "source": "EPA Fuel Factors"
        },
        EnergySource.COAL: {
            "emission_factor_per_kwh": 0.340,  # kg CO2e/kWh
            "anthracite": 0.360,
            "bituminous": 0.335,
            "lignite": 0.364,
            "source": "EPA Coal Factors"
        },
        EnergySource.BIOMASS: {
            "emission_factor_per_kwh": 0.039,  # Net emissions considering carbon cycle
            "wood_pellets": 0.039,
            "wood_chips": 0.025,
            "biogas": 0.200,
            "source": "IPCC Biomass Guidelines"
        }
    }
    
    # Food emission factors (kg CO2e per kg of food)
    FOOD: Dict[FoodCategory, Dict[str, Any]] = {
        FoodCategory.BEEF: {
            "emission_factor_per_kg": 60.0,  # kg CO2e/kg
            "land_use_factor": 164.0,  # Including land use change
            "local_reduction_factor": 0.85,  # 15% reduction if local
            "organic_factor": 1.1,  # 10% increase for organic
            "source": "FAO Livestock Guidelines, Poore & Nemecek 2018"
        },
        FoodCategory.PORK: {
            "emission_factor_per_kg": 7.2,
            "land_use_factor": 7.6,
            "local_reduction_factor": 0.90,
            "organic_factor": 1.05,
            "source": "FAO Livestock Guidelines"
        },
        FoodCategory.CHICKEN: {
            "emission_factor_per_kg": 6.1,
            "land_use_factor": 7.5,
            "local_reduction_factor": 0.92,
            "organic_factor": 1.08,
            "source": "FAO Livestock Guidelines"
        },
        FoodCategory.FISH: {
            "emission_factor_per_kg": 5.4,  # Average of wild and farmed
            "wild_caught": 2.9,
            "farmed": 8.0,
            "local_reduction_factor": 0.80,  # Significant transport impact
            "source": "Marine Fish Lifecycle Studies"
        },
        FoodCategory.DAIRY: {
            "emission_factor_per_kg": 3.2,  # Milk equivalent
            "cheese_factor": 9.8,
            "butter_factor": 23.8,
            "yogurt_factor": 2.2,
            "local_reduction_factor": 0.88,
            "organic_factor": 1.12,
            "source": "FAO Dairy Guidelines"
        },
        FoodCategory.VEGETABLES: {
            "emission_factor_per_kg": 0.4,
            "greenhouse_factor": 2.3,  # Greenhouse grown
            "root_vegetables": 0.3,
            "leafy_greens": 0.5,
            "local_reduction_factor": 0.70,  # High transport impact
            "organic_factor": 0.95,
            "source": "Agricultural Lifecycle Studies"
        },
        FoodCategory.FRUITS: {
            "emission_factor_per_kg": 0.6,
            "tropical_fruits": 1.2,  # Higher transport emissions
            "local_seasonal": 0.3,
            "greenhouse": 3.5,
            "local_reduction_factor": 0.65,
            "organic_factor": 0.98,
            "source": "Fruit Production Lifecycle Studies"
        },
        FoodCategory.GRAINS: {
            "emission_factor_per_kg": 0.8,
            "rice": 2.7,  # Higher due to methane
            "wheat": 0.6,
            "corn": 1.1,
            "local_reduction_factor": 0.85,
            "organic_factor": 0.90,
            "source": "Cereal Production Studies"
        },
        FoodCategory.PROCESSED_FOOD: {
            "emission_factor_per_kg": 3.5,  # Average processed food
            "packaging_factor": 1.8,
            "ultra_processed": 5.2,
            "minimally_processed": 2.1,
            "local_reduction_factor": 0.75,
            "source": "Food Processing Industry Studies"
        }
    }
    
    # Consumer goods emission factors (kg CO2e per USD spent)
    CONSUMPTION: Dict[ConsumptionCategory, Dict[str, Any]] = {
        ConsumptionCategory.CLOTHING: {
            "emission_factor_per_usd": 0.45,  # kg CO2e/USD
            "fast_fashion_multiplier": 1.8,
            "sustainable_fashion_multiplier": 0.6,
            "second_hand_factor": 0.1,
            "textile_type_factors": {
                "cotton": 1.2,
                "polyester": 1.5,
                "wool": 2.1,
                "linen": 0.8
            },
            "source": "Textile Industry Lifecycle Studies"
        },
        ConsumptionCategory.ELECTRONICS: {
            "emission_factor_per_usd": 0.65,
            "smartphone_kg_co2": 70,
            "laptop_kg_co2": 350,
            "tv_kg_co2": 450,
            "manufacturing_percentage": 85,  # 85% of emissions from manufacturing
            "second_hand_factor": 0.15,
            "source": "Electronics Industry LCA Studies"
        },
        ConsumptionCategory.FURNITURE: {
            "emission_factor_per_usd": 0.38,
            "wood_furniture_multiplier": 0.7,
            "metal_furniture_multiplier": 1.4,
            "plastic_furniture_multiplier": 1.8,
            "second_hand_factor": 0.2,
            "source": "Furniture Industry Studies"
        },
        ConsumptionCategory.BOOKS_MEDIA: {
            "emission_factor_per_usd": 0.28,
            "physical_book_kg": 1.2,
            "ebook_factor": 0.05,
            "digital_media_factor": 0.1,
            "second_hand_factor": 0.1,
            "source": "Publishing Industry Studies"
        },
        ConsumptionCategory.COSMETICS: {
            "emission_factor_per_usd": 0.52,
            "packaging_percentage": 40,
            "organic_cosmetics_factor": 0.8,
            "luxury_cosmetics_factor": 1.6,
            "source": "Cosmetics Industry LCA"
        },
        ConsumptionCategory.CLEANING_SUPPLIES: {
            "emission_factor_per_usd": 0.41,
            "concentrated_products_factor": 0.7,
            "eco_friendly_factor": 0.6,
            "packaging_percentage": 35,
            "source": "Chemical Industry Studies"
        }
    }
    
    # Regional adjustment factors
    REGIONAL_FACTORS: Dict[str, Dict[str, float]] = {
        "US": {"electricity_grid": 1.0, "transport": 1.0, "food": 1.0},
        "EU": {"electricity_grid": 0.75, "transport": 0.85, "food": 0.90},
        "UK": {"electricity_grid": 0.70, "transport": 0.80, "food": 0.88},
        "CA": {"electricity_grid": 0.45, "transport": 1.05, "food": 0.95},
        "AU": {"electricity_grid": 1.55, "transport": 1.10, "food": 1.15},
        "JP": {"electricity_grid": 0.90, "transport": 0.75, "food": 1.20},
        "CN": {"electricity_grid": 2.10, "transport": 0.90, "food": 0.85},
        "IN": {"electricity_grid": 2.45, "transport": 0.70, "food": 0.75}
    }
    
    # Global averages for comparison
    GLOBAL_AVERAGES: Dict[str, float] = {
        "annual_per_capita_tons": 4.8,  # Global average
        "transport_percentage": 16.2,
        "energy_percentage": 73.2,
        "food_percentage": 26.0,
        "consumption_percentage": 12.0,
        "developed_country_average": 16.0,  # tons CO2e per year
        "target_2030": 2.3,  # Paris Agreement target per capita
        "target_2050": 1.0   # Net-zero target per capita
    }
    
    @classmethod
    def get_transport_factor(cls, mode: TransportMode, country: str = "US") -> float:
        """Get emission factor for transportation mode with regional adjustment."""
        base_factor = cls.TRANSPORTATION[mode]["emission_factor_per_km"]
        regional_multiplier = cls.REGIONAL_FACTORS.get(country, {"transport": 1.0})["transport"]
        return base_factor * regional_multiplier
    
    @classmethod
    def get_energy_factor(cls, source: EnergySource, country: str = "US") -> float:
        """Get emission factor for energy source with regional adjustment."""
        if source == EnergySource.GRID_ELECTRICITY:
            return cls.ENERGY[source]["regional_factors"].get(country, 0.265)
        
        base_factor = cls.ENERGY[source]["emission_factor_per_kwh"]
        regional_multiplier = cls.REGIONAL_FACTORS.get(country, {"electricity_grid": 1.0})["electricity_grid"]
        return base_factor * regional_multiplier
    
    @classmethod
    def get_food_factor(cls, category: FoodCategory, is_local: bool = False, 
                       is_organic: bool = False, country: str = "US") -> float:
        """Get emission factor for food with adjustments for local/organic."""
        food_data = cls.FOOD[category]
        base_factor = food_data["emission_factor_per_kg"]
        
        # Apply local reduction
        if is_local:
            base_factor *= food_data.get("local_reduction_factor", 1.0)
        
        # Apply organic factor
        if is_organic:
            base_factor *= food_data.get("organic_factor", 1.0)
        
        # Apply regional adjustment
        regional_multiplier = cls.REGIONAL_FACTORS.get(country, {"food": 1.0})["food"]
        return base_factor * regional_multiplier
    
    @classmethod
    def get_consumption_factor(cls, category: ConsumptionCategory, 
                             is_second_hand: bool = False) -> float:
        """Get emission factor for consumption category."""
        consumption_data = cls.CONSUMPTION[category]
        base_factor = consumption_data["emission_factor_per_usd"]
        
        if is_second_hand:
            base_factor *= consumption_data.get("second_hand_factor", 0.2)
        
        return base_factor