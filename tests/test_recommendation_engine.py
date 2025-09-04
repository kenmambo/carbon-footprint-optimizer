"""Test the recommendation engine."""

import pytest
from unittest.mock import Mock

from carbon_footprint_optimizer.core.recommendation_engine import RecommendationEngine
from carbon_footprint_optimizer.models.schemas import (
    FootprintSummary, EmissionResult, RecommendationAction
)
from datetime import datetime


class TestRecommendationEngine:
    """Test the recommendation engine functionality."""
    
    def test_engine_initialization(self):
        """Test recommendation engine initializes correctly."""
        engine = RecommendationEngine("US")
        assert engine.country == "US"
        assert engine.recommendation_templates is not None
        assert len(engine.recommendation_templates) > 0
    
    def test_recommendation_templates_structure(self):
        """Test that recommendation templates have required structure."""
        engine = RecommendationEngine("US")
        
        for category, templates in engine.recommendation_templates.items():
            assert isinstance(templates, list)
            for template in templates:
                required_fields = [
                    "action", "description", "potential_reduction_factor",
                    "difficulty_level", "cost_impact", "implementation_time_days"
                ]
                for field in required_fields:
                    assert field in template
                
                # Validate value ranges
                assert 0 < template["potential_reduction_factor"] <= 1
                assert 1 <= template["difficulty_level"] <= 5
                assert template["cost_impact"] in ["savings", "neutral", "cost"]
                assert template["implementation_time_days"] > 0
    
    def test_category_breakdown_calculation(self):
        """Test category breakdown calculation."""
        engine = RecommendationEngine("US")
        
        # Create mock footprint summary
        emission_results = [
            EmissionResult(
                category="Transportation",
                subcategory="car_gasoline",
                co2_equivalent_kg=3000.0,
                percentage_of_total=50.0,
                emission_factor_used="0.192 kg CO2e/km",
                calculation_details={}
            ),
            EmissionResult(
                category="Energy",
                subcategory="grid_electricity",
                co2_equivalent_kg=2000.0,
                percentage_of_total=33.3,
                emission_factor_used="0.265 kg CO2e/kWh",
                calculation_details={}
            ),
            EmissionResult(
                category="Food",
                subcategory="beef",
                co2_equivalent_kg=1000.0,
                percentage_of_total=16.7,
                emission_factor_used="60.0 kg CO2e/kg",
                calculation_details={}
            )
        ]
        
        footprint = FootprintSummary(
            user_id="test-user",
            period_start=datetime.now(),
            period_end=datetime.now(),
            total_co2_kg=6000.0,
            total_co2_tons=6.0,
            emissions_by_category=emission_results
        )
        
        breakdown = engine._calculate_category_breakdown(footprint)
        
        assert breakdown["transportation"] == 3000.0
        assert breakdown["energy"] == 2000.0
        assert breakdown["food"] == 1000.0
        assert breakdown["consumption"] == 0.0
    
    def test_high_impact_category_identification(self):
        """Test identification of high-impact categories."""
        engine = RecommendationEngine("US")
        
        breakdown = {
            "transportation": 4000.0,  # 50% of total
            "energy": 3000.0,         # 37.5% of total
            "food": 800.0,            # 10% of total
            "consumption": 200.0       # 2.5% of total
        }
        
        high_impact = engine._identify_high_impact_categories(breakdown)
        
        # Should include transportation and energy (>15% each)
        assert "transportation" in high_impact
        assert "energy" in high_impact
        
        # Should include top 2 categories regardless
        assert len(high_impact) >= 2
    
    def test_prerequisite_checking(self):
        """Test prerequisite checking functionality."""
        engine = RecommendationEngine("US")
        
        # Mock user profile
        user_profile = {
            "owns_home": True,
            "owns_car": True,
            "area_type": "urban"
        }
        
        # Mock footprint (with flight emissions)
        emission_results = [
            EmissionResult(
                category="Transportation",
                subcategory="plane_domestic",
                co2_equivalent_kg=1000.0,
                percentage_of_total=20.0,
                emission_factor_used="0.255 kg CO2e/km",
                calculation_details={}
            )
        ]
        
        footprint = FootprintSummary(
            user_id="test-user",
            period_start=datetime.now(),
            period_end=datetime.now(),
            total_co2_kg=5000.0,
            total_co2_tons=5.0,
            emissions_by_category=emission_results
        )
        
        # Test various prerequisites
        assert engine._check_prerequisites(["homeowner"], user_profile, footprint) == True
        assert engine._check_prerequisites(["car_owner"], user_profile, footprint) == True
        assert engine._check_prerequisites(["urban_area"], user_profile, footprint) == True
        assert engine._check_prerequisites(["frequent_flyer"], user_profile, footprint) == True
        
        # Test non-met prerequisites
        user_profile_no_car = {"owns_car": False}
        assert engine._check_prerequisites(["car_owner"], user_profile_no_car, footprint) == False
    
    def test_confidence_score_calculation(self):
        """Test confidence score calculation."""
        engine = RecommendationEngine("US")
        
        template = {
            "difficulty_level": 2,
            "cost_impact": "savings"
        }
        
        user_profile = {"owns_home": True}
        
        # Mock footprint with high transportation emissions
        emission_results = [
            EmissionResult(
                category="Transportation",
                subcategory="car_gasoline",
                co2_equivalent_kg=3000.0,
                percentage_of_total=60.0,
                emission_factor_used="0.192 kg CO2e/km",
                calculation_details={}
            )
        ]
        
        footprint = FootprintSummary(
            user_id="test-user",
            period_start=datetime.now(),
            period_end=datetime.now(),
            total_co2_kg=5000.0,
            total_co2_tons=5.0,
            emissions_by_category=emission_results
        )
        
        score = engine._calculate_confidence_score(template, user_profile, footprint)
        
        assert 0.1 <= score <= 1.0
        # Should be relatively high due to easy difficulty and cost savings
        assert score >= 0.7
    
    def test_recommendation_generation(self):
        """Test complete recommendation generation."""
        engine = RecommendationEngine("US")
        
        # Create comprehensive footprint
        emission_results = [
            EmissionResult(
                category="Transportation",
                subcategory="car_gasoline",
                co2_equivalent_kg=4000.0,
                percentage_of_total=40.0,
                emission_factor_used="0.192 kg CO2e/km",
                calculation_details={}
            ),
            EmissionResult(
                category="Energy",
                subcategory="grid_electricity",
                co2_equivalent_kg=3000.0,
                percentage_of_total=30.0,
                emission_factor_used="0.265 kg CO2e/kWh",
                calculation_details={}
            ),
            EmissionResult(
                category="Food",
                subcategory="beef",
                co2_equivalent_kg=2000.0,
                percentage_of_total=20.0,
                emission_factor_used="60.0 kg CO2e/kg",
                calculation_details={}
            ),
            EmissionResult(
                category="Consumption",
                subcategory="clothing",
                co2_equivalent_kg=1000.0,
                percentage_of_total=10.0,
                emission_factor_used="0.45 kg CO2e/USD",
                calculation_details={}
            )
        ]
        
        footprint = FootprintSummary(
            user_id="test-user",
            period_start=datetime.now(),
            period_end=datetime.now(),
            total_co2_kg=10000.0,
            total_co2_tons=10.0,
            emissions_by_category=emission_results
        )
        
        user_profile = {
            "owns_home": True,
            "owns_car": True,
            "area_type": "urban",
            "household_size": 2,
            "country": "US"
        }
        
        optimization_result = engine.generate_recommendations(footprint, user_profile)
        
        assert optimization_result.user_id == "test-user"
        assert optimization_result.current_footprint == footprint
        assert len(optimization_result.recommendations) > 0
        assert len(optimization_result.quick_wins) >= 0
        assert len(optimization_result.long_term_goals) >= 0
        
        # Check that potential reduction is calculated
        assert optimization_result.total_potential_reduction_percentage > 0
        assert optimization_result.optimized_footprint_projection < footprint.total_co2_kg
        
        # Verify recommendation structure
        for rec in optimization_result.recommendations:
            assert isinstance(rec, RecommendationAction)
            assert rec.potential_reduction_kg_year > 0
            assert rec.potential_reduction_percentage > 0
            assert 1 <= rec.difficulty_level <= 5
            assert rec.cost_impact in ["savings", "neutral", "cost"]
            assert rec.implementation_time_days > 0
            assert 0.1 <= rec.confidence_score <= 1.0
    
    def test_recommendation_scoring_and_ranking(self):
        """Test that recommendations are properly scored and ranked."""
        engine = RecommendationEngine("US")
        
        # Create test recommendations with different characteristics
        recommendations = [
            RecommendationAction(
                category="Transportation",
                action="High impact, easy",
                description="Test",
                potential_reduction_kg_year=1000.0,
                potential_reduction_percentage=10.0,
                difficulty_level=1,
                cost_impact="savings",
                implementation_time_days=1,
                confidence_score=0.9
            ),
            RecommendationAction(
                category="Energy",
                action="Low impact, hard",
                description="Test",
                potential_reduction_kg_year=100.0,
                potential_reduction_percentage=1.0,
                difficulty_level=5,
                cost_impact="cost",
                implementation_time_days=90,
                confidence_score=0.5
            ),
            RecommendationAction(
                category="Food",
                action="Medium impact, medium difficulty",
                description="Test",
                potential_reduction_kg_year=500.0,
                potential_reduction_percentage=5.0,
                difficulty_level=3,
                cost_impact="neutral",
                implementation_time_days=14,
                confidence_score=0.7
            )
        ]
        
        # Mock footprint for scoring
        footprint = FootprintSummary(
            user_id="test-user",
            period_start=datetime.now(),
            period_end=datetime.now(),
            total_co2_kg=10000.0,
            total_co2_tons=10.0,
            emissions_by_category=[]
        )
        
        scored_recommendations = engine._score_recommendations(recommendations, footprint)
        
        # High impact, easy recommendation should be ranked first
        assert scored_recommendations[0].action == "High impact, easy"
        
        # Low impact, hard recommendation should be ranked last
        assert scored_recommendations[-1].action == "Low impact, hard"
    
    def test_behavior_change_simulation(self):
        """Test behavior change simulation."""
        engine = RecommendationEngine("US")
        
        footprint = FootprintSummary(
            user_id="test-user",
            period_start=datetime.now(),
            period_end=datetime.now(),
            total_co2_kg=10000.0,
            total_co2_tons=10.0,
            emissions_by_category=[]
        )
        
        implemented_actions = ["Use public transportation", "Reduce meat consumption"]
        
        simulation_result = engine.simulate_behavior_change(
            footprint, implemented_actions, time_horizon_months=12
        )
        
        assert "monthly_reductions" in simulation_result
        assert "total_reduction_year" in simulation_result
        assert "percentage_reduction" in simulation_result
        
        assert len(simulation_result["monthly_reductions"]) == 12
        assert simulation_result["total_reduction_year"] > 0
        assert simulation_result["percentage_reduction"] > 0
        
        # Check that reduction decreases over time (persistence factor)
        monthly_reductions = simulation_result["monthly_reductions"]
        if len(monthly_reductions) > 6:
            assert monthly_reductions[0] >= monthly_reductions[6]  # Some decay over time