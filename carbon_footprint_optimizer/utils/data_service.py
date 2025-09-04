"""
Data access layer for carbon footprint tracking system.

This module provides high-level functions for database operations,
data persistence, and retrieval.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc, func, and_

from ..models.database import (
    db_manager, User, FootprintEntry, EmissionResult, 
    RecommendationTemplate, UserRecommendation, BehaviorTracking,
    GlobalStatistics
)
from ..models.schemas import (
    UserProfile, CarbonFootprintEntry, FootprintSummary,
    EmissionResult as EmissionResultSchema, RecommendationAction,
    OptimizationResult
)
import json
import logging

logger = logging.getLogger(__name__)


class DataService:
    """High-level data service for carbon footprint tracking."""
    
    def __init__(self):
        """Initialize data service."""
        self.db_manager = db_manager
        self.db_manager.create_tables()
    
    # User management
    def create_user(self, user_profile: UserProfile) -> str:
        """Create a new user and return user ID."""
        session = self.db_manager.get_session()
        try:
            # Check if user already exists
            existing_user = session.query(User).filter(User.email == user_profile.email).first()
            if existing_user:
                raise ValueError(f"User with email {user_profile.email} already exists")
            
            db_user = User(
                name=user_profile.name,
                email=user_profile.email,
                country=user_profile.country,
                household_size=user_profile.household_size,
                income_bracket=user_profile.income_bracket
            )
            
            session.add(db_user)
            session.commit()
            session.refresh(db_user)
            
            logger.info(f"Created user {db_user.id} ({user_profile.email})")
            return db_user.id
            
        except Exception as e:
            session.rollback()
            logger.error(f"Error creating user: {e}")
            raise
        finally:
            self.db_manager.close_session(session)
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Get user by ID."""
        session = self.db_manager.get_session()
        try:
            return session.query(User).filter(User.id == user_id).first()
        finally:
            self.db_manager.close_session(session)
    
    def update_user_profile(self, user_id: str, updates: Dict[str, Any]) -> bool:
        """Update user profile."""
        session = self.db_manager.get_session()
        try:
            user = session.query(User).filter(User.id == user_id).first()
            if not user:
                return False
            
            for key, value in updates.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            
            user.updated_at = datetime.utcnow()
            session.commit()
            
            logger.info(f"Updated user {user_id} profile")
            return True
            
        except Exception as e:
            session.rollback()
            logger.error(f"Error updating user profile: {e}")
            raise
        finally:
            self.db_manager.close_session(session)
    
    # Footprint data management
    def save_footprint_entry(self, entry: CarbonFootprintEntry, 
                           summary: FootprintSummary) -> str:
        """Save carbon footprint entry and return entry ID."""
        session = self.db_manager.get_session()
        try:
            # Create footprint entry
            db_entry = FootprintEntry(
                user_id=entry.user_id,
                entry_date=entry.entry_date,
                period_start=summary.period_start,
                period_end=summary.period_end,
                total_co2_kg=summary.total_co2_kg,
                notes=entry.notes,
                raw_data=entry.dict()  # Store complete input data
            )
            
            session.add(db_entry)
            session.flush()  # Get the ID
            
            # Save emission results
            for result in summary.emissions_by_category:
                db_result = EmissionResult(
                    footprint_entry_id=db_entry.id,
                    category=result.category,
                    subcategory=result.subcategory,
                    co2_equivalent_kg=result.co2_equivalent_kg,
                    percentage_of_total=result.percentage_of_total,
                    emission_factor_used=result.emission_factor_used,
                    calculation_details=result.calculation_details
                )
                session.add(db_result)
            
            session.commit()
            session.refresh(db_entry)
            
            logger.info(f"Saved footprint entry {db_entry.id} for user {entry.user_id}")
            return db_entry.id
            
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving footprint entry: {e}")
            raise
        finally:
            self.db_manager.close_session(session)
    
    def get_user_footprint_history(self, user_id: str, 
                                 limit: int = 50) -> List[FootprintSummary]:
        """Get user's footprint history."""
        session = self.db_manager.get_session()
        try:
            entries = session.query(FootprintEntry).filter(
                FootprintEntry.user_id == user_id
            ).order_by(desc(FootprintEntry.entry_date)).limit(limit).all()
            
            summaries = []
            for entry in entries:
                emission_results = []
                for result in entry.emission_results:
                    emission_results.append(EmissionResultSchema(
                        category=result.category,
                        subcategory=result.subcategory,
                        co2_equivalent_kg=result.co2_equivalent_kg,
                        percentage_of_total=result.percentage_of_total,
                        emission_factor_used=result.emission_factor_used,
                        calculation_details=result.calculation_details
                    ))
                
                summary = FootprintSummary(
                    user_id=entry.user_id,
                    calculation_date=entry.entry_date,
                    period_start=entry.period_start,
                    period_end=entry.period_end,
                    total_co2_kg=entry.total_co2_kg,
                    total_co2_tons=entry.total_co2_kg / 1000,
                    emissions_by_category=emission_results
                )
                summaries.append(summary)
            
            return summaries
            
        finally:
            self.db_manager.close_session(session)
    
    def get_latest_footprint(self, user_id: str) -> Optional[FootprintSummary]:
        """Get user's most recent footprint."""
        history = self.get_user_footprint_history(user_id, limit=1)
        return history[0] if history else None
    
    # Recommendation management
    def save_recommendations(self, optimization_result: OptimizationResult) -> None:
        """Save optimization results and recommendations."""
        session = self.db_manager.get_session()
        try:
            # Get the footprint entry ID (assuming it's the latest)
            footprint_entry = session.query(FootprintEntry).filter(
                FootprintEntry.user_id == optimization_result.user_id
            ).order_by(desc(FootprintEntry.entry_date)).first()
            
            if not footprint_entry:
                raise ValueError(f"No footprint entry found for user {optimization_result.user_id}")
            
            # Save each recommendation
            for rec in optimization_result.recommendations:
                # First, ensure the template exists
                template = session.query(RecommendationTemplate).filter(
                    and_(
                        RecommendationTemplate.category == rec.category,
                        RecommendationTemplate.action == rec.action
                    )
                ).first()
                
                if not template:
                    # Create template if it doesn't exist
                    template = RecommendationTemplate(
                        category=rec.category,
                        action=rec.action,
                        description=rec.description,
                        potential_reduction_factor=rec.potential_reduction_percentage / 100,
                        difficulty_level=rec.difficulty_level,
                        cost_impact=rec.cost_impact,
                        implementation_time_days=rec.implementation_time_days,
                        prerequisites=[]
                    )
                    session.add(template)
                    session.flush()
                
                # Create user recommendation
                user_rec = UserRecommendation(
                    user_id=optimization_result.user_id,
                    footprint_entry_id=footprint_entry.id,
                    template_id=template.id,
                    potential_reduction_kg_year=rec.potential_reduction_kg_year,
                    potential_reduction_percentage=rec.potential_reduction_percentage,
                    confidence_score=rec.confidence_score,
                    priority_score=getattr(rec, '_score', 0.5),
                    status="pending"
                )
                session.add(user_rec)
            
            session.commit()
            logger.info(f"Saved {len(optimization_result.recommendations)} recommendations for user {optimization_result.user_id}")
            
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving recommendations: {e}")
            raise
        finally:
            self.db_manager.close_session(session)
    
    def get_user_recommendations(self, user_id: str, 
                               status: Optional[str] = None) -> List[RecommendationAction]:
        """Get user's recommendations."""
        session = self.db_manager.get_session()
        try:
            query = session.query(UserRecommendation).join(RecommendationTemplate).filter(
                UserRecommendation.user_id == user_id
            )
            
            if status:
                query = query.filter(UserRecommendation.status == status)
            
            recommendations = query.order_by(desc(UserRecommendation.priority_score)).all()
            
            result = []
            for rec in recommendations:
                action = RecommendationAction(
                    category=rec.template.category,
                    action=rec.template.action,
                    description=rec.template.description,
                    potential_reduction_kg_year=rec.potential_reduction_kg_year,
                    potential_reduction_percentage=rec.potential_reduction_percentage,
                    difficulty_level=rec.template.difficulty_level,
                    cost_impact=rec.template.cost_impact,
                    implementation_time_days=rec.template.implementation_time_days,
                    confidence_score=rec.confidence_score
                )
                result.append(action)
            
            return result
            
        finally:
            self.db_manager.close_session(session)
    
    def update_recommendation_status(self, user_id: str, action: str, 
                                   new_status: str, notes: Optional[str] = None) -> bool:
        """Update recommendation status."""
        session = self.db_manager.get_session()
        try:
            recommendation = session.query(UserRecommendation).join(RecommendationTemplate).filter(
                and_(
                    UserRecommendation.user_id == user_id,
                    RecommendationTemplate.action == action
                )
            ).first()
            
            if not recommendation:
                return False
            
            recommendation.status = new_status
            recommendation.updated_at = datetime.utcnow()
            
            if new_status == "accepted":
                recommendation.accepted_at = datetime.utcnow()
            elif new_status == "implemented":
                recommendation.implemented_at = datetime.utcnow()
            
            if notes:
                recommendation.notes = notes
            
            session.commit()
            logger.info(f"Updated recommendation status for user {user_id}: {action} -> {new_status}")
            return True
            
        except Exception as e:
            session.rollback()
            logger.error(f"Error updating recommendation status: {e}")
            raise
        finally:
            self.db_manager.close_session(session)
    
    # Analytics and insights
    def get_user_progress_analytics(self, user_id: str) -> Dict[str, Any]:
        """Get user progress analytics."""
        session = self.db_manager.get_session()
        try:
            # Get footprint trend (last 12 months)
            twelve_months_ago = datetime.utcnow() - timedelta(days=365)
            footprint_history = session.query(FootprintEntry).filter(
                and_(
                    FootprintEntry.user_id == user_id,
                    FootprintEntry.entry_date >= twelve_months_ago
                )
            ).order_by(asc(FootprintEntry.entry_date)).all()
            
            # Get recommendation statistics
            total_recommendations = session.query(UserRecommendation).filter(
                UserRecommendation.user_id == user_id
            ).count()
            
            implemented_recommendations = session.query(UserRecommendation).filter(
                and_(
                    UserRecommendation.user_id == user_id,
                    UserRecommendation.status == "implemented"
                )
            ).count()
            
            # Calculate trends
            trend_data = []
            for entry in footprint_history:
                trend_data.append({
                    "date": entry.entry_date.isoformat(),
                    "total_co2_tons": entry.total_co2_kg / 1000
                })
            
            # Calculate percentage improvement
            improvement_percentage = 0
            if len(footprint_history) >= 2:
                first_entry = footprint_history[0]
                latest_entry = footprint_history[-1]
                improvement_percentage = (
                    (first_entry.total_co2_kg - latest_entry.total_co2_kg) / 
                    first_entry.total_co2_kg * 100
                )
            
            return {
                "footprint_trend": trend_data,
                "total_recommendations": total_recommendations,
                "implemented_recommendations": implemented_recommendations,
                "implementation_rate": (implemented_recommendations / total_recommendations * 100) if total_recommendations > 0 else 0,
                "improvement_percentage": improvement_percentage,
                "latest_footprint_tons": footprint_history[-1].total_co2_kg / 1000 if footprint_history else 0
            }
            
        finally:
            self.db_manager.close_session(session)
    
    def get_global_comparison_data(self, user_id: str) -> Dict[str, Any]:
        """Get data for comparing user with global averages."""
        session = self.db_manager.get_session()
        try:
            user = session.query(User).filter(User.id == user_id).first()
            if not user:
                return {}
            
            # Get latest footprint
            latest_footprint = session.query(FootprintEntry).filter(
                FootprintEntry.user_id == user_id
            ).order_by(desc(FootprintEntry.entry_date)).first()
            
            if not latest_footprint:
                return {}
            
            # Get global statistics
            global_stats = session.query(GlobalStatistics).filter(
                GlobalStatistics.region == "GLOBAL"
            ).order_by(desc(GlobalStatistics.year)).first()
            
            country_stats = session.query(GlobalStatistics).filter(
                GlobalStatistics.region == user.country
            ).order_by(desc(GlobalStatistics.year)).first()
            
            user_tons = latest_footprint.total_co2_kg / 1000
            
            comparison = {
                "user_footprint_tons": user_tons,
                "global_average_tons": global_stats.avg_total_co2_tons if global_stats else 4.8,
                "country_average_tons": country_stats.avg_total_co2_tons if country_stats else 4.8,
                "vs_global_percentage": 0,
                "vs_country_percentage": 0,
                "target_2030_tons": 2.3,
                "target_2050_tons": 1.0
            }
            
            if global_stats:
                comparison["vs_global_percentage"] = (
                    (user_tons - global_stats.avg_total_co2_tons) / 
                    global_stats.avg_total_co2_tons * 100
                )
            
            if country_stats:
                comparison["vs_country_percentage"] = (
                    (user_tons - country_stats.avg_total_co2_tons) / 
                    country_stats.avg_total_co2_tons * 100
                )
            
            return comparison
            
        finally:
            self.db_manager.close_session(session)
    
    # Behavior tracking
    def track_behavior_change(self, user_id: str, behavior_type: str, 
                            actual_value: float, measurement_date: datetime,
                            recommendation_id: Optional[str] = None) -> str:
        """Track behavior change implementation."""
        session = self.db_manager.get_session()
        try:
            tracking = BehaviorTracking(
                user_id=user_id,
                recommendation_id=recommendation_id,
                behavior_type=behavior_type,
                actual_value=actual_value,
                measurement_date=measurement_date
            )
            
            session.add(tracking)
            session.commit()
            session.refresh(tracking)
            
            logger.info(f"Tracked behavior change for user {user_id}: {behavior_type}")
            return tracking.id
            
        except Exception as e:
            session.rollback()
            logger.error(f"Error tracking behavior change: {e}")
            raise
        finally:
            self.db_manager.close_session(session)


# Global data service instance
data_service = DataService()