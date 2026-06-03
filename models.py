from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class DreamAnalyses(Base):
    __tablename__ = "dream_analyses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    dream_id = Column(Integer)
    dream_summary = Column(String, nullable=True)
    key_symbols = Column(String, nullable=True)
    archetypes_identified = Column(String, nullable=True)
    shadow_persona_insights = Column(String, nullable=True)
    unconscious_message = Column(String, nullable=True)
    growth_opportunities = Column(String, nullable=True)
    reflection_questions = Column(String, nullable=True)
    recurring_patterns_noted = Column(String, nullable=True)
    model_version = Column(String, nullable=True)
    generated_at_dt = Column(DateTime, server_default=text_sql("now()"))


class DreamArchetypeOccurrences(Base):
    __tablename__ = "dream_archetype_occurrences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    dream_id = Column(Integer)
    archetype_name = Column(String)
    color_tag = Column(String, nullable=True)
    explanation = Column(String, nullable=True)
    confidence = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))


class DreamEntries(Base):
    __tablename__ = "dream_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    raw_text = Column(String)
    voice_transcript = Column(String, nullable=True)
    entry_mode = Column(String)
    mood_tags = Column(String, nullable=True)
    emotion_scores = Column(String, nullable=True)
    context_notes = Column(String, nullable=True)
    analysis_status = Column(String)
    recorded_at_dt = Column(DateTime, server_default=text_sql("now()"))


class DreamStreaks(Base):
    __tablename__ = "dream_streaks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    current_streak_days = Column(Integer)
    longest_streak_days = Column(Integer)
    last_entry_date = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, server_default=text_sql("now()"))


class DreamSymbolOccurrences(Base):
    __tablename__ = "dream_symbol_occurrences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    dream_id = Column(Integer)
    symbol_id = Column(Integer)
    confidence = Column(Float, nullable=True)
    context_snippet = Column(String, nullable=True)
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))


class JungianSymbols(Base):
    __tablename__ = "jungian_symbols"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    category = Column(String)
    jungian_meaning = Column(String)
    associated_archetypes = Column(String, nullable=True)
    example_dream_contexts = Column(String, nullable=True)
    related_symbol_ids = Column(String, nullable=True)
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Reports(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    report_type = Column(String)
    content = Column(String, nullable=True)
    archetype_shifts = Column(String, nullable=True)
    emotional_trends = Column(String, nullable=True)
    shadow_highlights = Column(String, nullable=True)
    growth_edge = Column(String, nullable=True)
    period_start_dt = Column(DateTime, server_default=text_sql("now()"))
    period_end_dt = Column(DateTime, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, server_default=text_sql("now()"))


class UnconsciousProfiles(Base):
    __tablename__ = "unconscious_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    dominant_archetypes = Column(String, nullable=True)
    symbol_clusters = Column(String, nullable=True)
    shadow_themes = Column(String, nullable=True)
    emotional_arc = Column(String, nullable=True)
    individuation_stage = Column(String, nullable=True)
    profile_narrative = Column(String, nullable=True)
    total_dreams_analyzed = Column(Integer)
    updated_at_dt = Column(DateTime, server_default=text_sql("now()"))


class UserSettings(Base):
    __tablename__ = "user_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String, nullable=True)
    biometric_lock_enabled = Column(Integer)
    reduce_motion_enabled = Column(Integer)
    notification_preferences = Column(String, nullable=True)
    subscription_tier = Column(String)
    onboarding_completed = Column(Integer)
    orientation_questionnaire_data = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


