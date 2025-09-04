"""
Database models and ORM setup for carbon footprint tracking.

This module defines SQLAlchemy models for persisting carbon footprint data
and user information.
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy import create_engine
from datetime import datetime
import uuid

Base = declarative_base()


class User(Base):
    """User profile information."""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    country = Column(String(10), default="US")
    household_size = Column(Integer, default=1)
    income_bracket = Column(String(50))
    area_type = Column(String(20))  # urban, suburban, rural
    owns_home = Column(Boolean, default=False)
    owns_car = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    footprint_entries = relationship("FootprintEntry", back_populates="user")
    recommendations = relationship("UserRecommendation", back_populates="user")


class FootprintEntry(Base):
    """Carbon footprint entry for a specific time period."""
    __tablename__ = "footprint_entries"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    entry_date = Column(DateTime, default=datetime.utcnow)
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)
    total_co2_kg = Column(Float, nullable=False)
    notes = Column(Text)
    raw_data = Column(JSON)  # Store the complete input data as JSON
    
    # Relationships
    user = relationship("User", back_populates="footprint_entries")
    emission_results = relationship("EmissionResult", back_populates="footprint_entry")
    recommendations = relationship("UserRecommendation", back_populates="footprint_entry")


class EmissionResult(Base):
    """Individual emission calculation results."""
    __tablename__ = "emission_results"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    footprint_entry_id = Column(String, ForeignKey("footprint_entries.id"), nullable=False)
    category = Column(String(50), nullable=False)
    subcategory = Column(String(100), nullable=False)
    co2_equivalent_kg = Column(Float, nullable=False)
    percentage_of_total = Column(Float, nullable=False)
    emission_factor_used = Column(String(100))
    calculation_details = Column(JSON)
    
    # Relationships
    footprint_entry = relationship("FootprintEntry", back_populates="emission_results")


class RecommendationTemplate(Base):
    """Template for recommendations."""
    __tablename__ = "recommendation_templates"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    category = Column(String(50), nullable=False)
    action = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    potential_reduction_factor = Column(Float, nullable=False)
    difficulty_level = Column(Integer, nullable=False)
    cost_impact = Column(String(20), nullable=False)  # savings, neutral, cost
    implementation_time_days = Column(Integer, nullable=False)
    prerequisites = Column(JSON)  # Store as JSON array
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user_recommendations = relationship("UserRecommendation", back_populates="template")


class UserRecommendation(Base):
    """User-specific recommendations and their status."""
    __tablename__ = "user_recommendations"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    footprint_entry_id = Column(String, ForeignKey("footprint_entries.id"), nullable=False)
    template_id = Column(String, ForeignKey("recommendation_templates.id"), nullable=False)
    
    # Personalized values
    potential_reduction_kg_year = Column(Float, nullable=False)
    potential_reduction_percentage = Column(Float, nullable=False)
    confidence_score = Column(Float, nullable=False)
    priority_score = Column(Float, nullable=False)
    
    # Status tracking
    status = Column(String(20), default="pending")  # pending, accepted, rejected, implemented
    accepted_at = Column(DateTime)
    implemented_at = Column(DateTime)
    effectiveness_rating = Column(Integer)  # 1-5 user rating of effectiveness
    notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="recommendations")
    footprint_entry = relationship("FootprintEntry", back_populates="recommendations")
    template = relationship("RecommendationTemplate", back_populates="user_recommendations")


class BehaviorTracking(Base):
    """Track user behavior changes and their impact."""
    __tablename__ = "behavior_tracking"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    recommendation_id = Column(String, ForeignKey("user_recommendations.id"))
    
    behavior_type = Column(String(100), nullable=False)
    target_value = Column(Float)  # Target reduction or change
    actual_value = Column(Float)  # Measured actual change
    measurement_date = Column(DateTime, nullable=False)
    measurement_period_days = Column(Integer, default=30)
    
    # Calculated impact
    estimated_reduction_kg = Column(Float)
    actual_reduction_kg = Column(Float)
    
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)


class GlobalStatistics(Base):
    """Global and regional statistics for comparison."""
    __tablename__ = "global_statistics"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    region = Column(String(10), nullable=False)  # Country code or "GLOBAL"
    year = Column(Integer, nullable=False)
    
    # Per capita averages
    avg_total_co2_tons = Column(Float, nullable=False)
    avg_transport_co2_tons = Column(Float)
    avg_energy_co2_tons = Column(Float)
    avg_food_co2_tons = Column(Float)
    avg_consumption_co2_tons = Column(Float)
    
    # Distribution percentiles
    percentile_25 = Column(Float)
    percentile_50 = Column(Float)  # Median
    percentile_75 = Column(Float)
    percentile_90 = Column(Float)
    percentile_95 = Column(Float)
    
    source = Column(String(100))
    last_updated = Column(DateTime, default=datetime.utcnow)


class DatabaseManager:
    """Database connection and session management."""
    
    def __init__(self, database_url: str = "sqlite:///carbon_footprint.db"):
        """Initialize database connection."""
        self.engine = create_engine(database_url, echo=False)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
    def create_tables(self):
        """Create all database tables."""
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self):
        """Get database session."""
        return self.SessionLocal()
    
    def close_session(self, session):
        """Close database session."""
        session.close()


# Global database instance
db_manager = DatabaseManager()