"""
Recommendation engine for carbon footprint optimization.

This module implements machine learning and optimization algorithms to provide
personalized recommendations for reducing carbon footprint.
"""

from typing import List, Dict, Tuple, Optional
from datetime import datetime
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
from scipy.optimize import minimize
import logging

from ..models.schemas import (
    FootprintSummary, RecommendationAction, OptimizationResult, 
    CarbonFootprintEntry, TransportMode, EnergySource, FoodCategory, ConsumptionCategory
)
from ..models.emission_factors import EmissionFactors

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """AI-powered recommendation engine for carbon footprint optimization."""
    
    def __init__(self, country: str = "US"):
        """Initialize the recommendation engine."""
        self.country = country
        self.emission_factors = EmissionFactors()
        self.scaler = StandardScaler()
        self.impact_model = RandomForestRegressor(n_estimators=100, random_state=42)
        self._initialize_recommendation_database()
    
    def _initialize_recommendation_database(self) -> None:
        """Initialize the database of potential recommendations."""
        self.recommendation_templates = {
            "transportation": [
                {
                    "action": "Switch to electric vehicle",
                    "description": "Replace gasoline car with electric vehicle for daily commuting",
                    "potential_reduction_factor": 0.75,  # 75% reduction in transport emissions
                    "difficulty_level": 4,
                    "cost_impact": "cost",
                    "implementation_time_days": 30,
                    "prerequisites": ["car_owner", "daily_driving"]
                },
                {
                    "action": "Use public transportation",
                    "description": "Replace car trips with public transit 3+ times per week",
                    "potential_reduction_factor": 0.60,
                    "difficulty_level": 2,
                    "cost_impact": "savings",
                    "implementation_time_days": 7,
                    "prerequisites": ["urban_area"]
                },
                {
                    "action": "Work from home more frequently",
                    "description": "Increase remote work to 2-3 days per week",
                    "potential_reduction_factor": 0.40,
                    "difficulty_level": 2,
                    "cost_impact": "savings",
                    "implementation_time_days": 14,
                    "prerequisites": ["office_commute"]
                },
                {
                    "action": "Combine trips and plan routes",
                    "description": "Optimize driving routes and combine errands into single trips",
                    "potential_reduction_factor": 0.15,
                    "difficulty_level": 1,
                    "cost_impact": "savings",
                    "implementation_time_days": 1,
                    "prerequisites": ["car_owner"]
                },
                {
                    "action": "Use bicycle for short trips",
                    "description": "Replace car with bicycle for trips under 5km",
                    "potential_reduction_factor": 0.30,
                    "difficulty_level": 2,
                    "cost_impact": "savings",
                    "implementation_time_days": 7,
                    "prerequisites": ["urban_area", "short_trips"]
                },
                {
                    "action": "Reduce air travel",
                    "description": "Substitute domestic flights with train travel or video meetings",
                    "potential_reduction_factor": 0.80,
                    "difficulty_level": 3,
                    "cost_impact": "neutral",
                    "implementation_time_days": 1,
                    "prerequisites": ["frequent_flyer"]
                }
            ],
            "energy": [
                {
                    "action": "Install solar panels",
                    "description": "Install rooftop solar to cover 80% of electricity needs",
                    "potential_reduction_factor": 0.80,
                    "difficulty_level": 5,
                    "cost_impact": "cost",
                    "implementation_time_days": 90,
                    "prerequisites": ["homeowner", "suitable_roof"]
                },
                {
                    "action": "Switch to green energy provider",
                    "description": "Choose 100% renewable energy from utility provider",
                    "potential_reduction_factor": 0.90,
                    "difficulty_level": 1,
                    "cost_impact": "neutral",
                    "implementation_time_days": 1,
                    "prerequisites": ["green_energy_available"]
                },
                {
                    "action": "Improve home insulation",
                    "description": "Upgrade insulation to reduce heating/cooling energy by 25%",
                    "potential_reduction_factor": 0.25,
                    "difficulty_level": 4,
                    "cost_impact": "cost",
                    "implementation_time_days": 14,
                    "prerequisites": ["homeowner"]
                },
                {
                    "action": "Install smart thermostat",
                    "description": "Use programmable thermostat to optimize heating/cooling",
                    "potential_reduction_factor": 0.12,
                    "difficulty_level": 2,
                    "cost_impact": "cost",
                    "implementation_time_days": 1,
                    "prerequisites": ["heating_cooling"]
                },
                {
                    "action": "Replace with LED lighting",
                    "description": "Replace all incandescent bulbs with LED alternatives",
                    "potential_reduction_factor": 0.08,
                    "difficulty_level": 1,
                    "cost_impact": "cost",
                    "implementation_time_days": 1,
                    "prerequisites": []
                },
                {
                    "action": "Use energy-efficient appliances",
                    "description": "Replace old appliances with ENERGY STAR certified models",
                    "potential_reduction_factor": 0.20,
                    "difficulty_level": 3,
                    "cost_impact": "cost",
                    "implementation_time_days": 30,
                    "prerequisites": ["old_appliances"]
                }
            ],
            "food": [
                {
                    "action": "Reduce meat consumption",
                    "description": "Replace beef meals with plant-based alternatives 3 times per week",
                    "potential_reduction_factor": 0.45,
                    "difficulty_level": 2,
                    "cost_impact": "savings",
                    "implementation_time_days": 7,
                    "prerequisites": ["meat_eater"]
                },
                {
                    "action": "Choose local and seasonal food",
                    "description": "Buy 70% of food from local farmers markets and seasonal produce",
                    "potential_reduction_factor": 0.25,
                    "difficulty_level": 2,
                    "cost_impact": "neutral",
                    "implementation_time_days": 7,
                    "prerequisites": ["local_markets_available"]
                },
                {
                    "action": "Reduce food waste",
                    "description": "Plan meals and use leftovers to reduce food waste by 50%",
                    "potential_reduction_factor": 0.20,
                    "difficulty_level": 1,
                    "cost_impact": "savings",
                    "implementation_time_days": 3,
                    "prerequisites": []
                },
                {
                    "action": "Start home gardening",
                    "description": "Grow 20% of vegetables and herbs at home",
                    "potential_reduction_factor": 0.15,
                    "difficulty_level": 3,
                    "cost_impact": "savings",
                    "implementation_time_days": 30,
                    "prerequisites": ["garden_space"]
                },
                {
                    "action": "Choose organic and regenerative foods",
                    "description": "Select organic and regeneratively farmed products when possible",
                    "potential_reduction_factor": 0.10,
                    "difficulty_level": 2,
                    "cost_impact": "cost",
                    "implementation_time_days": 1,
                    "prerequisites": []
                }
            ],
            "consumption": [
                {
                    "action": "Buy second-hand clothing",
                    "description": "Purchase 80% of clothing from thrift stores and consignment shops",
                    "potential_reduction_factor": 0.75,
                    "difficulty_level": 2,
                    "cost_impact": "savings",
                    "implementation_time_days": 1,
                    "prerequisites": []
                },
                {
                    "action": "Extend device lifespans",
                    "description": "Use smartphones and laptops for 5+ years instead of upgrading frequently",
                    "potential_reduction_factor": 0.60,
                    "difficulty_level": 1,
                    "cost_impact": "savings",
                    "implementation_time_days": 1,
                    "prerequisites": ["frequent_upgrader"]
                },
                {
                    "action": "Choose quality over quantity",
                    "description": "Buy fewer, higher-quality items that last longer",
                    "potential_reduction_factor": 0.40,
                    "difficulty_level": 2,
                    "cost_impact": "neutral",
                    "implementation_time_days": 1,
                    "prerequisites": []
                },
                {
                    "action": "Repair instead of replace",
                    "description": "Repair items when possible instead of buying new",
                    "potential_reduction_factor": 0.30,
                    "difficulty_level": 2,
                    "cost_impact": "savings",
                    "implementation_time_days": 1,
                    "prerequisites": []
                },
                {
                    "action": "Share and borrow items",
                    "description": "Use sharing economy for tools, equipment, and occasional-use items",
                    "potential_reduction_factor": 0.25,
                    "difficulty_level": 2,
                    "cost_impact": "savings",
                    "implementation_time_days": 1,
                    "prerequisites": ["urban_area"]
                }
            ]
        }
    
    def generate_recommendations(self, footprint: FootprintSummary, 
                               user_profile: Optional[Dict] = None) -> OptimizationResult:
        """Generate personalized recommendations based on carbon footprint analysis."""
        logger.info(f"Generating recommendations for user {footprint.user_id}")
        
        # Analyze current footprint
        category_breakdown = self._calculate_category_breakdown(footprint)
        high_impact_categories = self._identify_high_impact_categories(category_breakdown)
        
        # Generate category-specific recommendations
        all_recommendations = []
        for category in high_impact_categories:
            category_recs = self._generate_category_recommendations(
                category, category_breakdown[category], footprint, user_profile
            )
            all_recommendations.extend(category_recs)
        
        # Score and rank recommendations
        scored_recommendations = self._score_recommendations(all_recommendations, footprint)
        
        # Select optimal combination
        optimized_recommendations = self._optimize_recommendation_portfolio(scored_recommendations, footprint)
        
        # Separate into quick wins and long-term goals
        quick_wins = [rec for rec in optimized_recommendations if rec.difficulty_level <= 2 and rec.implementation_time_days <= 7]
        long_term_goals = [rec for rec in optimized_recommendations if rec.difficulty_level >= 3 or rec.implementation_time_days > 30]
        
        # Calculate projected footprint reduction
        total_reduction = sum(rec.potential_reduction_kg_year for rec in optimized_recommendations)
        optimized_footprint = max(0, footprint.total_co2_kg - total_reduction)
        total_reduction_percentage = (total_reduction / footprint.total_co2_kg * 100) if footprint.total_co2_kg > 0 else 0
        
        return OptimizationResult(
            user_id=footprint.user_id,
            current_footprint=footprint,
            recommendations=optimized_recommendations,
            optimized_footprint_projection=optimized_footprint,
            total_potential_reduction_percentage=total_reduction_percentage,
            quick_wins=quick_wins[:5],  # Top 5 quick wins
            long_term_goals=long_term_goals[:5]  # Top 5 long-term goals
        )
    
    def _calculate_category_breakdown(self, footprint: FootprintSummary) -> Dict[str, float]:
        """Calculate emissions breakdown by category."""
        breakdown = {"transportation": 0, "energy": 0, "food": 0, "consumption": 0}
        
        for result in footprint.emissions_by_category:
            category_key = result.category.lower()
            if category_key in breakdown:
                breakdown[category_key] += result.co2_equivalent_kg
        
        return breakdown
    
    def _identify_high_impact_categories(self, breakdown: Dict[str, float]) -> List[str]:
        """Identify categories with highest emissions for targeted recommendations."""
        total_emissions = sum(breakdown.values())
        
        # Categories contributing more than 15% of total emissions
        high_impact = []
        for category, emissions in breakdown.items():
            if emissions / total_emissions > 0.15:
                high_impact.append(category)
        
        # Always include top 2 categories
        sorted_categories = sorted(breakdown.items(), key=lambda x: x[1], reverse=True)
        for category, _ in sorted_categories[:2]:
            if category not in high_impact:
                high_impact.append(category)
        
        return high_impact
    
    def _generate_category_recommendations(self, category: str, emissions: float, 
                                         footprint: FootprintSummary, 
                                         user_profile: Optional[Dict]) -> List[RecommendationAction]:
        """Generate recommendations for a specific category."""
        recommendations = []
        templates = self.recommendation_templates.get(category, [])
        
        for template in templates:
            # Check if prerequisites are met
            if not self._check_prerequisites(template["prerequisites"], user_profile, footprint):
                continue
            
            # Calculate potential reduction
            potential_reduction = emissions * template["potential_reduction_factor"]
            reduction_percentage = (potential_reduction / footprint.total_co2_kg * 100) if footprint.total_co2_kg > 0 else 0
            
            # Calculate confidence score based on various factors
            confidence_score = self._calculate_confidence_score(template, user_profile, footprint)
            
            recommendation = RecommendationAction(
                category=category.title(),
                action=template["action"],
                description=template["description"],
                potential_reduction_kg_year=potential_reduction,
                potential_reduction_percentage=reduction_percentage,
                difficulty_level=template["difficulty_level"],
                cost_impact=template["cost_impact"],
                implementation_time_days=template["implementation_time_days"],
                confidence_score=confidence_score
            )
            
            recommendations.append(recommendation)
        
        return recommendations
    
    def _check_prerequisites(self, prerequisites: List[str], user_profile: Optional[Dict], 
                           footprint: FootprintSummary) -> bool:
        """Check if user meets prerequisites for a recommendation."""
        if not prerequisites:
            return True
        
        # Simple prerequisite checking - in real implementation, this would be more sophisticated
        if user_profile:
            for prereq in prerequisites:
                if prereq == "homeowner" and not user_profile.get("owns_home", False):
                    return False
                elif prereq == "car_owner" and not user_profile.get("owns_car", False):
                    return False
                elif prereq == "urban_area" and user_profile.get("area_type") != "urban":
                    return False
        
        # Check footprint-based prerequisites
        category_breakdown = self._calculate_category_breakdown(footprint)
        
        for prereq in prerequisites:
            if prereq == "meat_eater" and category_breakdown.get("food", 0) < 500:  # Low food emissions suggest vegetarian
                return False
            elif prereq == "frequent_flyer" and not self._has_flight_emissions(footprint):
                return False
            elif prereq == "frequent_upgrader" and category_breakdown.get("consumption", 0) < 1000:
                return False
        
        return True
    
    def _has_flight_emissions(self, footprint: FootprintSummary) -> bool:
        """Check if user has significant flight emissions."""
        for result in footprint.emissions_by_category:
            if "plane" in result.subcategory.lower() and result.co2_equivalent_kg > 500:
                return True
        return False
    
    def _calculate_confidence_score(self, template: Dict, user_profile: Optional[Dict], 
                                  footprint: FootprintSummary) -> float:
        """Calculate confidence score for a recommendation."""
        base_confidence = 0.7
        
        # Adjust based on footprint size in relevant category
        category = template.get("category", "").lower()
        category_breakdown = self._calculate_category_breakdown(footprint)
        category_emissions = category_breakdown.get(category, 0)
        
        if category_emissions > 2000:  # High emissions in category
            base_confidence += 0.2
        elif category_emissions < 500:  # Low emissions in category
            base_confidence -= 0.2
        
        # Adjust based on difficulty and user profile
        if user_profile and template["difficulty_level"] <= 2:
            base_confidence += 0.1
        
        # Adjust based on cost impact
        if template["cost_impact"] == "savings":
            base_confidence += 0.1
        elif template["cost_impact"] == "cost":
            base_confidence -= 0.05
        
        return max(0.1, min(1.0, base_confidence))
    
    def _score_recommendations(self, recommendations: List[RecommendationAction], 
                             footprint: FootprintSummary) -> List[RecommendationAction]:
        """Score recommendations based on impact, feasibility, and other factors."""
        for rec in recommendations:
            # Calculate composite score
            impact_score = rec.potential_reduction_percentage / 100  # 0-1 scale
            feasibility_score = (6 - rec.difficulty_level) / 5  # 0-1 scale (easier = higher score)
            speed_score = max(0, (365 - rec.implementation_time_days) / 365)  # 0-1 scale
            
            # Cost benefit score
            cost_score = {"savings": 1.0, "neutral": 0.5, "cost": 0.2}[rec.cost_impact]
            
            # Weighted composite score
            composite_score = (
                impact_score * 0.4 +
                feasibility_score * 0.3 +
                speed_score * 0.2 +
                cost_score * 0.1
            ) * rec.confidence_score
            
            # Store score in description for sorting (hack for demo)
            rec._score = composite_score
        
        # Sort by score
        return sorted(recommendations, key=lambda x: x._score, reverse=True)
    
    def _optimize_recommendation_portfolio(self, recommendations: List[RecommendationAction], 
                                         footprint: FootprintSummary) -> List[RecommendationAction]:
        """Select optimal combination of recommendations using optimization."""
        if not recommendations:
            return []
        
        # Simple greedy optimization - select top recommendations avoiding conflicts
        selected = []
        total_reduction = 0
        
        # Group recommendations by category to avoid over-optimization in one area
        category_groups = {}
        for rec in recommendations:
            if rec.category not in category_groups:
                category_groups[rec.category] = []
            category_groups[rec.category].append(rec)
        
        # Select top recommendations from each category
        max_per_category = 3
        for category, category_recs in category_groups.items():
            category_selected = 0
            for rec in category_recs:
                if category_selected < max_per_category and len(selected) < 15:
                    selected.append(rec)
                    total_reduction += rec.potential_reduction_kg_year
                    category_selected += 1
                    
                    # Stop if we've achieved significant reduction
                    if total_reduction / footprint.total_co2_kg > 0.7:  # 70% reduction
                        break
        
        return selected[:10]  # Return top 10 recommendations
    
    def simulate_behavior_change(self, footprint: FootprintSummary, 
                               implemented_actions: List[str], 
                               time_horizon_months: int = 12) -> Dict[str, float]:
        """Simulate the impact of implemented behavior changes over time."""
        # This is a simplified simulation - in reality, would use more complex models
        baseline_emissions = footprint.total_co2_kg
        
        # Simple decay function for behavior change persistence
        def persistence_factor(months: int) -> float:
            return 0.9 ** (months / 6)  # 90% retention every 6 months
        
        monthly_reductions = []
        for month in range(time_horizon_months):
            month_reduction = 0
            for action in implemented_actions:
                # Find action in recommendation templates
                action_found = False
                for category_templates in self.recommendation_templates.values():
                    for template in category_templates:
                        if template["action"] == action:
                            monthly_reduction = template["potential_reduction_factor"] * baseline_emissions / 12
                            monthly_reduction *= persistence_factor(month)
                            month_reduction += monthly_reduction
                            action_found = True
                            break
                    if action_found:
                        break
            
            monthly_reductions.append(month_reduction)
        
        return {
            "monthly_reductions": monthly_reductions,
            "total_reduction_year": sum(monthly_reductions),
            "percentage_reduction": sum(monthly_reductions) / baseline_emissions * 100 if baseline_emissions > 0 else 0
        }