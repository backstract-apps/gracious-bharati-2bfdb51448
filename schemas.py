from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class DreamAnalyses(BaseModel):
    dream_id: int
    dream_summary: Optional[str]=None
    key_symbols: Optional[str]=None
    archetypes_identified: Optional[str]=None
    shadow_persona_insights: Optional[str]=None
    unconscious_message: Optional[str]=None
    growth_opportunities: Optional[str]=None
    reflection_questions: Optional[str]=None
    recurring_patterns_noted: Optional[str]=None
    model_version: Optional[str]=None
    generated_at_dt: Any


class ReadDreamAnalyses(BaseModel):
    dream_id: int
    dream_summary: Optional[str]=None
    key_symbols: Optional[str]=None
    archetypes_identified: Optional[str]=None
    shadow_persona_insights: Optional[str]=None
    unconscious_message: Optional[str]=None
    growth_opportunities: Optional[str]=None
    reflection_questions: Optional[str]=None
    recurring_patterns_noted: Optional[str]=None
    model_version: Optional[str]=None
    generated_at_dt: Any
    class Config:
        from_attributes = True


class DreamArchetypeOccurrences(BaseModel):
    dream_id: int
    archetype_name: str
    color_tag: Optional[str]=None
    explanation: Optional[str]=None
    confidence: Optional[float]=None
    created_at_dt: Any


class ReadDreamArchetypeOccurrences(BaseModel):
    dream_id: int
    archetype_name: str
    color_tag: Optional[str]=None
    explanation: Optional[str]=None
    confidence: Optional[float]=None
    created_at_dt: Any
    class Config:
        from_attributes = True


class DreamEntries(BaseModel):
    user_id: int
    raw_text: str
    voice_transcript: Optional[str]=None
    entry_mode: str
    mood_tags: Optional[str]=None
    emotion_scores: Optional[str]=None
    context_notes: Optional[str]=None
    analysis_status: str
    recorded_at_dt: Any


class ReadDreamEntries(BaseModel):
    user_id: int
    raw_text: str
    voice_transcript: Optional[str]=None
    entry_mode: str
    mood_tags: Optional[str]=None
    emotion_scores: Optional[str]=None
    context_notes: Optional[str]=None
    analysis_status: str
    recorded_at_dt: Any
    class Config:
        from_attributes = True


class DreamStreaks(BaseModel):
    user_id: int
    current_streak_days: int
    longest_streak_days: int
    last_entry_date: Optional[str]=None
    updated_at_dt: Any


class ReadDreamStreaks(BaseModel):
    user_id: int
    current_streak_days: int
    longest_streak_days: int
    last_entry_date: Optional[str]=None
    updated_at_dt: Any
    class Config:
        from_attributes = True


class DreamSymbolOccurrences(BaseModel):
    dream_id: int
    symbol_id: int
    confidence: Optional[float]=None
    context_snippet: Optional[str]=None
    created_at_dt: Any


class ReadDreamSymbolOccurrences(BaseModel):
    dream_id: int
    symbol_id: int
    confidence: Optional[float]=None
    context_snippet: Optional[str]=None
    created_at_dt: Any
    class Config:
        from_attributes = True


class JungianSymbols(BaseModel):
    name: str
    category: str
    jungian_meaning: str
    associated_archetypes: Optional[str]=None
    example_dream_contexts: Optional[str]=None
    related_symbol_ids: Optional[str]=None
    created_at_dt: Any


class ReadJungianSymbols(BaseModel):
    name: str
    category: str
    jungian_meaning: str
    associated_archetypes: Optional[str]=None
    example_dream_contexts: Optional[str]=None
    related_symbol_ids: Optional[str]=None
    created_at_dt: Any
    class Config:
        from_attributes = True


class Reports(BaseModel):
    user_id: int
    report_type: str
    content: Optional[str]=None
    archetype_shifts: Optional[str]=None
    emotional_trends: Optional[str]=None
    shadow_highlights: Optional[str]=None
    growth_edge: Optional[str]=None
    period_start_dt: Any
    period_end_dt: Any
    created_at_dt: Any


class ReadReports(BaseModel):
    user_id: int
    report_type: str
    content: Optional[str]=None
    archetype_shifts: Optional[str]=None
    emotional_trends: Optional[str]=None
    shadow_highlights: Optional[str]=None
    growth_edge: Optional[str]=None
    period_start_dt: Any
    period_end_dt: Any
    created_at_dt: Any
    class Config:
        from_attributes = True


class UnconsciousProfiles(BaseModel):
    user_id: int
    dominant_archetypes: Optional[str]=None
    symbol_clusters: Optional[str]=None
    shadow_themes: Optional[str]=None
    emotional_arc: Optional[str]=None
    individuation_stage: Optional[str]=None
    profile_narrative: Optional[str]=None
    total_dreams_analyzed: int
    updated_at_dt: Any


class ReadUnconsciousProfiles(BaseModel):
    user_id: int
    dominant_archetypes: Optional[str]=None
    symbol_clusters: Optional[str]=None
    shadow_themes: Optional[str]=None
    emotional_arc: Optional[str]=None
    individuation_stage: Optional[str]=None
    profile_narrative: Optional[str]=None
    total_dreams_analyzed: int
    updated_at_dt: Any
    class Config:
        from_attributes = True


class UserSettings(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    biometric_lock_enabled: int
    reduce_motion_enabled: int
    notification_preferences: Optional[str]=None
    subscription_tier: str
    onboarding_completed: int
    orientation_questionnaire_data: Optional[str]=None
    updated_at_dt: Any


class ReadUserSettings(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    biometric_lock_enabled: int
    reduce_motion_enabled: int
    notification_preferences: Optional[str]=None
    subscription_tier: str
    onboarding_completed: int
    orientation_questionnaire_data: Optional[str]=None
    updated_at_dt: Any
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostDreamAnalyses(BaseModel):
    dream_id: Union[int, float] = Field(...)
    dream_summary: Optional[str]=None
    key_symbols: Optional[str]=None
    archetypes_identified: Optional[str]=None
    shadow_persona_insights: Optional[str]=None
    unconscious_message: Optional[str]=None
    growth_opportunities: Optional[str]=None
    reflection_questions: Optional[str]=None
    recurring_patterns_noted: Optional[str]=None
    model_version: Optional[str]=None
    generated_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutDreamAnalysesId(BaseModel):
    id: str = Field(..., max_length=100)
    dream_id: Union[int, float] = Field(...)
    dream_summary: Optional[str]=None
    key_symbols: Optional[str]=None
    archetypes_identified: Optional[str]=None
    shadow_persona_insights: Optional[str]=None
    unconscious_message: Optional[str]=None
    growth_opportunities: Optional[str]=None
    reflection_questions: Optional[str]=None
    recurring_patterns_noted: Optional[str]=None
    model_version: Optional[str]=None
    generated_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostDreamSymbolOccurrences(BaseModel):
    dream_id: Union[int, float] = Field(...)
    symbol_id: Union[int, float] = Field(...)
    confidence: Optional[Any]=None
    context_snippet: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutDreamSymbolOccurrencesId(BaseModel):
    id: str = Field(..., max_length=100)
    dream_id: Union[int, float] = Field(...)
    symbol_id: Union[int, float] = Field(...)
    confidence: Optional[Any]=None
    context_snippet: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostReports(BaseModel):
    user_id: Union[int, float] = Field(...)
    report_type: str = Field(..., max_length=10)
    content: Optional[str]=None
    archetype_shifts: Optional[str]=None
    emotional_trends: Optional[str]=None
    shadow_highlights: Optional[str]=None
    growth_edge: Optional[str]=None
    period_start_dt: str = Field(..., max_length=100)
    period_end_dt: str = Field(..., max_length=100)
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutReportsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    report_type: str = Field(..., max_length=10)
    content: Optional[str]=None
    archetype_shifts: Optional[str]=None
    emotional_trends: Optional[str]=None
    shadow_highlights: Optional[str]=None
    growth_edge: Optional[str]=None
    period_start_dt: str = Field(..., max_length=100)
    period_end_dt: str = Field(..., max_length=100)
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostDreamStreaks(BaseModel):
    user_id: Union[int, float] = Field(...)
    current_streak_days: Union[int, float] = Field(...)
    longest_streak_days: Union[int, float] = Field(...)
    last_entry_date: Optional[str]=None
    updated_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutDreamStreaksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    current_streak_days: Union[int, float] = Field(...)
    longest_streak_days: Union[int, float] = Field(...)
    last_entry_date: Optional[str]=None
    updated_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserSettings(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    biometric_lock_enabled: Union[int, float] = Field(...)
    reduce_motion_enabled: Union[int, float] = Field(...)
    notification_preferences: Optional[str]=None
    subscription_tier: str = Field(..., max_length=20)
    onboarding_completed: Union[int, float] = Field(...)
    orientation_questionnaire_data: Optional[str]=None
    updated_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutUserSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    biometric_lock_enabled: Union[int, float] = Field(...)
    reduce_motion_enabled: Union[int, float] = Field(...)
    notification_preferences: Optional[str]=None
    subscription_tier: str = Field(..., max_length=20)
    onboarding_completed: Union[int, float] = Field(...)
    orientation_questionnaire_data: Optional[str]=None
    updated_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostJungianSymbols(BaseModel):
    name: str = Field(..., max_length=100)
    category: str = Field(..., max_length=50)
    jungian_meaning: str = Field(..., max_length=100)
    associated_archetypes: Optional[str]=None
    example_dream_contexts: Optional[str]=None
    related_symbol_ids: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutJungianSymbolsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    category: str = Field(..., max_length=50)
    jungian_meaning: str = Field(..., max_length=100)
    associated_archetypes: Optional[str]=None
    example_dream_contexts: Optional[str]=None
    related_symbol_ids: Optional[str]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostDreamArchetypeOccurrences(BaseModel):
    dream_id: Union[int, float] = Field(...)
    archetype_name: str = Field(..., max_length=100)
    color_tag: Optional[str]=None
    explanation: Optional[str]=None
    confidence: Optional[Any]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostDreamEntries(BaseModel):
    user_id: Union[int, float] = Field(...)
    raw_text: str = Field(..., max_length=100)
    voice_transcript: Optional[str]=None
    entry_mode: str = Field(..., max_length=10)
    mood_tags: Optional[str]=None
    emotion_scores: Optional[str]=None
    context_notes: Optional[str]=None
    analysis_status: str = Field(..., max_length=10)
    recorded_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUnconsciousProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    dominant_archetypes: Optional[str]=None
    symbol_clusters: Optional[str]=None
    shadow_themes: Optional[str]=None
    emotional_arc: Optional[str]=None
    individuation_stage: Optional[str]=None
    profile_narrative: Optional[str]=None
    total_dreams_analyzed: Union[int, float] = Field(...)
    updated_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutUnconsciousProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    dominant_archetypes: Optional[str]=None
    symbol_clusters: Optional[str]=None
    shadow_themes: Optional[str]=None
    emotional_arc: Optional[str]=None
    individuation_stage: Optional[str]=None
    profile_narrative: Optional[str]=None
    total_dreams_analyzed: Union[int, float] = Field(...)
    updated_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutDreamArchetypeOccurrencesId(BaseModel):
    id: str = Field(..., max_length=100)
    dream_id: Union[int, float] = Field(...)
    archetype_name: str = Field(..., max_length=100)
    color_tag: Optional[str]=None
    explanation: Optional[str]=None
    confidence: Optional[Any]=None
    created_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutDreamEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    raw_text: str = Field(..., max_length=100)
    voice_transcript: Optional[str]=None
    entry_mode: str = Field(..., max_length=10)
    mood_tags: Optional[str]=None
    emotion_scores: Optional[str]=None
    context_notes: Optional[str]=None
    analysis_status: str = Field(..., max_length=10)
    recorded_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetDreamAnalysesIdQueryParams(BaseModel):
    """Query parameter validation for get_dream_analyses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDreamSymbolOccurrencesIdQueryParams(BaseModel):
    """Query parameter validation for get_dream_symbol_occurrences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDreamAnalysesIdQueryParams(BaseModel):
    """Query parameter validation for delete_dream_analyses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDreamSymbolOccurrencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_dream_symbol_occurrences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReportsIdQueryParams(BaseModel):
    """Query parameter validation for get_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReportsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reports_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDreamStreaksIdQueryParams(BaseModel):
    """Query parameter validation for get_dream_streaks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetJungianSymbolsIdQueryParams(BaseModel):
    """Query parameter validation for get_jungian_symbols_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDreamArchetypeOccurrencesIdQueryParams(BaseModel):
    """Query parameter validation for get_dream_archetype_occurrences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDreamEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_dream_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUnconsciousProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_unconscious_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUnconsciousProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_unconscious_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDreamArchetypeOccurrencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_dream_archetype_occurrences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDreamEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_dream_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteJungianSymbolsIdQueryParams(BaseModel):
    """Query parameter validation for delete_jungian_symbols_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDreamStreaksIdQueryParams(BaseModel):
    """Query parameter validation for delete_dream_streaks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
