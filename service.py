from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_dream_analyses(
    request: Request,
    db: Session,
):

    query = db.query(models.DreamAnalyses)

    dream_analyses_all = query.all()
    dream_analyses_all = (
        [new_data.to_dict() for new_data in dream_analyses_all]
        if dream_analyses_all
        else dream_analyses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_analyses_all": dream_analyses_all},
    }
    return res


async def get_dream_analyses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DreamAnalyses)
    query = query.filter(and_(models.DreamAnalyses.id == id))

    dream_analyses_one = query.first()

    dream_analyses_one = (
        (
            dream_analyses_one.to_dict()
            if hasattr(dream_analyses_one, "to_dict")
            else vars(dream_analyses_one)
        )
        if dream_analyses_one
        else dream_analyses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_analyses_one": dream_analyses_one},
    }
    return res


async def post_dream_analyses(
    request: Request,
    db: Session,
    raw_data: schemas.PostDreamAnalyses,
):
    dream_id: Union[int, float] = raw_data.dream_id
    dream_summary: str = raw_data.dream_summary
    key_symbols: str = raw_data.key_symbols
    archetypes_identified: str = raw_data.archetypes_identified
    shadow_persona_insights: str = raw_data.shadow_persona_insights
    unconscious_message: str = raw_data.unconscious_message
    growth_opportunities: str = raw_data.growth_opportunities
    reflection_questions: str = raw_data.reflection_questions
    recurring_patterns_noted: str = raw_data.recurring_patterns_noted
    model_version: str = raw_data.model_version
    generated_at_dt: str = convert_to_datetime(raw_data.generated_at_dt)

    record_to_be_added = {
        "dream_id": dream_id,
        "key_symbols": key_symbols,
        "dream_summary": dream_summary,
        "model_version": model_version,
        "generated_at_dt": generated_at_dt,
        "unconscious_message": unconscious_message,
        "growth_opportunities": growth_opportunities,
        "reflection_questions": reflection_questions,
        "archetypes_identified": archetypes_identified,
        "shadow_persona_insights": shadow_persona_insights,
        "recurring_patterns_noted": recurring_patterns_noted,
    }
    new_dream_analyses = models.DreamAnalyses(**record_to_be_added)
    db.add(new_dream_analyses)
    db.commit()
    db.refresh(new_dream_analyses)
    dream_analyses_inserted_record = new_dream_analyses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_analyses_inserted_record": dream_analyses_inserted_record},
    }
    return res


async def put_dream_analyses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDreamAnalysesId,
):
    id: str = raw_data.id
    dream_id: Union[int, float] = raw_data.dream_id
    dream_summary: str = raw_data.dream_summary
    key_symbols: str = raw_data.key_symbols
    archetypes_identified: str = raw_data.archetypes_identified
    shadow_persona_insights: str = raw_data.shadow_persona_insights
    unconscious_message: str = raw_data.unconscious_message
    growth_opportunities: str = raw_data.growth_opportunities
    reflection_questions: str = raw_data.reflection_questions
    recurring_patterns_noted: str = raw_data.recurring_patterns_noted
    model_version: str = raw_data.model_version
    generated_at_dt: str = convert_to_datetime(raw_data.generated_at_dt)

    query = db.query(models.DreamAnalyses)
    query = query.filter(and_(models.DreamAnalyses.id == id))
    dream_analyses_edited_record = query.first()

    if dream_analyses_edited_record:
        for key, value in {
            "id": id,
            "dream_id": dream_id,
            "key_symbols": key_symbols,
            "dream_summary": dream_summary,
            "model_version": model_version,
            "generated_at_dt": generated_at_dt,
            "unconscious_message": unconscious_message,
            "growth_opportunities": growth_opportunities,
            "reflection_questions": reflection_questions,
            "archetypes_identified": archetypes_identified,
            "shadow_persona_insights": shadow_persona_insights,
            "recurring_patterns_noted": recurring_patterns_noted,
        }.items():
            setattr(dream_analyses_edited_record, key, value)

        db.commit()

        db.refresh(dream_analyses_edited_record)

        dream_analyses_edited_record = (
            dream_analyses_edited_record.to_dict()
            if hasattr(dream_analyses_edited_record, "to_dict")
            else vars(dream_analyses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_analyses_edited_record": dream_analyses_edited_record},
    }
    return res


async def get_dream_symbol_occurrences(
    request: Request,
    db: Session,
):

    query = db.query(models.DreamSymbolOccurrences)

    dream_symbol_occurrences_all = query.all()
    dream_symbol_occurrences_all = (
        [new_data.to_dict() for new_data in dream_symbol_occurrences_all]
        if dream_symbol_occurrences_all
        else dream_symbol_occurrences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_symbol_occurrences_all": dream_symbol_occurrences_all},
    }
    return res


async def get_dream_symbol_occurrences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DreamSymbolOccurrences)
    query = query.filter(and_(models.DreamSymbolOccurrences.id == id))

    dream_symbol_occurrences_one = query.first()

    dream_symbol_occurrences_one = (
        (
            dream_symbol_occurrences_one.to_dict()
            if hasattr(dream_symbol_occurrences_one, "to_dict")
            else vars(dream_symbol_occurrences_one)
        )
        if dream_symbol_occurrences_one
        else dream_symbol_occurrences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_symbol_occurrences_one": dream_symbol_occurrences_one},
    }
    return res


async def post_dream_symbol_occurrences(
    request: Request,
    db: Session,
    raw_data: schemas.PostDreamSymbolOccurrences,
):
    dream_id: Union[int, float] = raw_data.dream_id
    symbol_id: Union[int, float] = raw_data.symbol_id
    confidence: float = raw_data.confidence
    context_snippet: str = raw_data.context_snippet
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "dream_id": dream_id,
        "symbol_id": symbol_id,
        "confidence": confidence,
        "created_at_dt": created_at_dt,
        "context_snippet": context_snippet,
    }
    new_dream_symbol_occurrences = models.DreamSymbolOccurrences(**record_to_be_added)
    db.add(new_dream_symbol_occurrences)
    db.commit()
    db.refresh(new_dream_symbol_occurrences)
    dream_symbol_occurrences_inserted_record = new_dream_symbol_occurrences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "dream_symbol_occurrences_inserted_record": dream_symbol_occurrences_inserted_record
        },
    }
    return res


async def put_dream_symbol_occurrences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDreamSymbolOccurrencesId,
):
    id: str = raw_data.id
    dream_id: Union[int, float] = raw_data.dream_id
    symbol_id: Union[int, float] = raw_data.symbol_id
    confidence: float = raw_data.confidence
    context_snippet: str = raw_data.context_snippet
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DreamSymbolOccurrences)
    query = query.filter(and_(models.DreamSymbolOccurrences.id == id))
    dream_symbol_occurrences_edited_record = query.first()

    if dream_symbol_occurrences_edited_record:
        for key, value in {
            "id": id,
            "dream_id": dream_id,
            "symbol_id": symbol_id,
            "confidence": confidence,
            "created_at_dt": created_at_dt,
            "context_snippet": context_snippet,
        }.items():
            setattr(dream_symbol_occurrences_edited_record, key, value)

        db.commit()

        db.refresh(dream_symbol_occurrences_edited_record)

        dream_symbol_occurrences_edited_record = (
            dream_symbol_occurrences_edited_record.to_dict()
            if hasattr(dream_symbol_occurrences_edited_record, "to_dict")
            else vars(dream_symbol_occurrences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "dream_symbol_occurrences_edited_record": dream_symbol_occurrences_edited_record
        },
    }
    return res


async def delete_dream_analyses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DreamAnalyses)
    query = query.filter(and_(models.DreamAnalyses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        dream_analyses_deleted = record_to_delete.to_dict()
    else:
        dream_analyses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_analyses_deleted": dream_analyses_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """s1hZVAZFP8KInVdEwPfQYwqseLR2lTlAO1VDZ3CyUAM=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def delete_dream_symbol_occurrences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DreamSymbolOccurrences)
    query = query.filter(and_(models.DreamSymbolOccurrences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        dream_symbol_occurrences_deleted = record_to_delete.to_dict()
    else:
        dream_symbol_occurrences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_symbol_occurrences_deleted": dream_symbol_occurrences_deleted},
    }
    return res


async def get_reports(
    request: Request,
    db: Session,
):

    query = db.query(models.Reports)

    reports_all = query.all()
    reports_all = (
        [new_data.to_dict() for new_data in reports_all] if reports_all else reports_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reports_all": reports_all},
    }
    return res


async def get_reports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reports)
    query = query.filter(and_(models.Reports.id == id))

    reports_one = query.first()

    reports_one = (
        (
            reports_one.to_dict()
            if hasattr(reports_one, "to_dict")
            else vars(reports_one)
        )
        if reports_one
        else reports_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reports_one": reports_one},
    }
    return res


async def post_reports(
    request: Request,
    db: Session,
    raw_data: schemas.PostReports,
):
    user_id: Union[int, float] = raw_data.user_id
    report_type: str = raw_data.report_type
    content: str = raw_data.content
    archetype_shifts: str = raw_data.archetype_shifts
    emotional_trends: str = raw_data.emotional_trends
    shadow_highlights: str = raw_data.shadow_highlights
    growth_edge: str = raw_data.growth_edge
    period_start_dt: str = convert_to_datetime(raw_data.period_start_dt)
    period_end_dt: str = convert_to_datetime(raw_data.period_end_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "content": content,
        "user_id": user_id,
        "growth_edge": growth_edge,
        "report_type": report_type,
        "created_at_dt": created_at_dt,
        "period_end_dt": period_end_dt,
        "period_start_dt": period_start_dt,
        "archetype_shifts": archetype_shifts,
        "emotional_trends": emotional_trends,
        "shadow_highlights": shadow_highlights,
    }
    new_reports = models.Reports(**record_to_be_added)
    db.add(new_reports)
    db.commit()
    db.refresh(new_reports)
    reports_inserted_record = new_reports.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reports_inserted_record": reports_inserted_record},
    }
    return res


async def put_reports_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReportsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    report_type: str = raw_data.report_type
    content: str = raw_data.content
    archetype_shifts: str = raw_data.archetype_shifts
    emotional_trends: str = raw_data.emotional_trends
    shadow_highlights: str = raw_data.shadow_highlights
    growth_edge: str = raw_data.growth_edge
    period_start_dt: str = convert_to_datetime(raw_data.period_start_dt)
    period_end_dt: str = convert_to_datetime(raw_data.period_end_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reports)
    query = query.filter(and_(models.Reports.id == id))
    reports_edited_record = query.first()

    if reports_edited_record:
        for key, value in {
            "id": id,
            "content": content,
            "user_id": user_id,
            "growth_edge": growth_edge,
            "report_type": report_type,
            "created_at_dt": created_at_dt,
            "period_end_dt": period_end_dt,
            "period_start_dt": period_start_dt,
            "archetype_shifts": archetype_shifts,
            "emotional_trends": emotional_trends,
            "shadow_highlights": shadow_highlights,
        }.items():
            setattr(reports_edited_record, key, value)

        db.commit()

        db.refresh(reports_edited_record)

        reports_edited_record = (
            reports_edited_record.to_dict()
            if hasattr(reports_edited_record, "to_dict")
            else vars(reports_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reports_edited_record": reports_edited_record},
    }
    return res


async def delete_reports_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reports)
    query = query.filter(and_(models.Reports.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reports_deleted = record_to_delete.to_dict()
    else:
        reports_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reports_deleted": reports_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_jungian_symbols(
    request: Request,
    db: Session,
):

    query = db.query(models.JungianSymbols)

    jungian_symbols_all = query.all()
    jungian_symbols_all = (
        [new_data.to_dict() for new_data in jungian_symbols_all]
        if jungian_symbols_all
        else jungian_symbols_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"jungian_symbols_all": jungian_symbols_all},
    }
    return res


async def get_dream_archetype_occurrences(
    request: Request,
    db: Session,
):

    query = db.query(models.DreamArchetypeOccurrences)

    dream_archetype_occurrences_all = query.all()
    dream_archetype_occurrences_all = (
        [new_data.to_dict() for new_data in dream_archetype_occurrences_all]
        if dream_archetype_occurrences_all
        else dream_archetype_occurrences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_archetype_occurrences_all": dream_archetype_occurrences_all},
    }
    return res


async def get_dream_streaks(
    request: Request,
    db: Session,
):

    query = db.query(models.DreamStreaks)

    dream_streaks_all = query.all()
    dream_streaks_all = (
        [new_data.to_dict() for new_data in dream_streaks_all]
        if dream_streaks_all
        else dream_streaks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_streaks_all": dream_streaks_all},
    }
    return res


async def get_dream_streaks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DreamStreaks)
    query = query.filter(and_(models.DreamStreaks.id == id))

    dream_streaks_one = query.first()

    dream_streaks_one = (
        (
            dream_streaks_one.to_dict()
            if hasattr(dream_streaks_one, "to_dict")
            else vars(dream_streaks_one)
        )
        if dream_streaks_one
        else dream_streaks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_streaks_one": dream_streaks_one},
    }
    return res


async def post_dream_streaks(
    request: Request,
    db: Session,
    raw_data: schemas.PostDreamStreaks,
):
    user_id: Union[int, float] = raw_data.user_id
    current_streak_days: Union[int, float] = raw_data.current_streak_days
    longest_streak_days: Union[int, float] = raw_data.longest_streak_days
    last_entry_date: str = convert_to_datetime(raw_data.last_entry_date)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "updated_at_dt": updated_at_dt,
        "last_entry_date": last_entry_date,
        "current_streak_days": current_streak_days,
        "longest_streak_days": longest_streak_days,
    }
    new_dream_streaks = models.DreamStreaks(**record_to_be_added)
    db.add(new_dream_streaks)
    db.commit()
    db.refresh(new_dream_streaks)
    dream_streaks_inserted_record = new_dream_streaks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_streaks_inserted_record": dream_streaks_inserted_record},
    }
    return res


async def put_dream_streaks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDreamStreaksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    current_streak_days: Union[int, float] = raw_data.current_streak_days
    longest_streak_days: Union[int, float] = raw_data.longest_streak_days
    last_entry_date: str = convert_to_datetime(raw_data.last_entry_date)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.DreamStreaks)
    query = query.filter(and_(models.DreamStreaks.id == id))
    dream_streaks_edited_record = query.first()

    if dream_streaks_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "updated_at_dt": updated_at_dt,
            "last_entry_date": last_entry_date,
            "current_streak_days": current_streak_days,
            "longest_streak_days": longest_streak_days,
        }.items():
            setattr(dream_streaks_edited_record, key, value)

        db.commit()

        db.refresh(dream_streaks_edited_record)

        dream_streaks_edited_record = (
            dream_streaks_edited_record.to_dict()
            if hasattr(dream_streaks_edited_record, "to_dict")
            else vars(dream_streaks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_streaks_edited_record": dream_streaks_edited_record},
    }
    return res


async def get_user_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.UserSettings)

    user_settings_all = query.all()
    user_settings_all = (
        [new_data.to_dict() for new_data in user_settings_all]
        if user_settings_all
        else user_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_all": user_settings_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_dream_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.DreamEntries)

    dream_entries_all = query.all()
    dream_entries_all = (
        [new_data.to_dict() for new_data in dream_entries_all]
        if dream_entries_all
        else dream_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_entries_all": dream_entries_all},
    }
    return res


async def get_unconscious_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UnconsciousProfiles)

    unconscious_profiles_all = query.all()
    unconscious_profiles_all = (
        [new_data.to_dict() for new_data in unconscious_profiles_all]
        if unconscious_profiles_all
        else unconscious_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"unconscious_profiles_all": unconscious_profiles_all},
    }
    return res


async def get_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    user_settings_one = query.first()

    user_settings_one = (
        (
            user_settings_one.to_dict()
            if hasattr(user_settings_one, "to_dict")
            else vars(user_settings_one)
        )
        if user_settings_one
        else user_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_one": user_settings_one},
    }
    return res


async def post_user_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserSettings,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    biometric_lock_enabled: Union[int, float] = raw_data.biometric_lock_enabled
    reduce_motion_enabled: Union[int, float] = raw_data.reduce_motion_enabled
    notification_preferences: str = raw_data.notification_preferences
    subscription_tier: str = raw_data.subscription_tier
    onboarding_completed: Union[int, float] = raw_data.onboarding_completed
    orientation_questionnaire_data: str = raw_data.orientation_questionnaire_data
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "display_name": display_name,
        "updated_at_dt": updated_at_dt,
        "subscription_tier": subscription_tier,
        "onboarding_completed": onboarding_completed,
        "reduce_motion_enabled": reduce_motion_enabled,
        "biometric_lock_enabled": biometric_lock_enabled,
        "notification_preferences": notification_preferences,
        "orientation_questionnaire_data": orientation_questionnaire_data,
    }
    new_user_settings = models.UserSettings(**record_to_be_added)
    db.add(new_user_settings)
    db.commit()
    db.refresh(new_user_settings)
    user_settings_inserted_record = new_user_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_inserted_record": user_settings_inserted_record},
    }
    return res


async def put_user_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserSettingsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    biometric_lock_enabled: Union[int, float] = raw_data.biometric_lock_enabled
    reduce_motion_enabled: Union[int, float] = raw_data.reduce_motion_enabled
    notification_preferences: str = raw_data.notification_preferences
    subscription_tier: str = raw_data.subscription_tier
    onboarding_completed: Union[int, float] = raw_data.onboarding_completed
    orientation_questionnaire_data: str = raw_data.orientation_questionnaire_data
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))
    user_settings_edited_record = query.first()

    if user_settings_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "display_name": display_name,
            "updated_at_dt": updated_at_dt,
            "subscription_tier": subscription_tier,
            "onboarding_completed": onboarding_completed,
            "reduce_motion_enabled": reduce_motion_enabled,
            "biometric_lock_enabled": biometric_lock_enabled,
            "notification_preferences": notification_preferences,
            "orientation_questionnaire_data": orientation_questionnaire_data,
        }.items():
            setattr(user_settings_edited_record, key, value)

        db.commit()

        db.refresh(user_settings_edited_record)

        user_settings_edited_record = (
            user_settings_edited_record.to_dict()
            if hasattr(user_settings_edited_record, "to_dict")
            else vars(user_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_edited_record": user_settings_edited_record},
    }
    return res


async def get_jungian_symbols_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JungianSymbols)
    query = query.filter(and_(models.JungianSymbols.id == id))

    jungian_symbols_one = query.first()

    jungian_symbols_one = (
        (
            jungian_symbols_one.to_dict()
            if hasattr(jungian_symbols_one, "to_dict")
            else vars(jungian_symbols_one)
        )
        if jungian_symbols_one
        else jungian_symbols_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"jungian_symbols_one": jungian_symbols_one},
    }
    return res


async def post_jungian_symbols(
    request: Request,
    db: Session,
    raw_data: schemas.PostJungianSymbols,
):
    name: str = raw_data.name
    category: str = raw_data.category
    jungian_meaning: str = raw_data.jungian_meaning
    associated_archetypes: str = raw_data.associated_archetypes
    example_dream_contexts: str = raw_data.example_dream_contexts
    related_symbol_ids: str = raw_data.related_symbol_ids
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "category": category,
        "created_at_dt": created_at_dt,
        "jungian_meaning": jungian_meaning,
        "related_symbol_ids": related_symbol_ids,
        "associated_archetypes": associated_archetypes,
        "example_dream_contexts": example_dream_contexts,
    }
    new_jungian_symbols = models.JungianSymbols(**record_to_be_added)
    db.add(new_jungian_symbols)
    db.commit()
    db.refresh(new_jungian_symbols)
    jungian_symbols_inserted_record = new_jungian_symbols.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"jungian_symbols_inserted_record": jungian_symbols_inserted_record},
    }
    return res


async def put_jungian_symbols_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutJungianSymbolsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    category: str = raw_data.category
    jungian_meaning: str = raw_data.jungian_meaning
    associated_archetypes: str = raw_data.associated_archetypes
    example_dream_contexts: str = raw_data.example_dream_contexts
    related_symbol_ids: str = raw_data.related_symbol_ids
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.JungianSymbols)
    query = query.filter(and_(models.JungianSymbols.id == id))
    jungian_symbols_edited_record = query.first()

    if jungian_symbols_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "category": category,
            "created_at_dt": created_at_dt,
            "jungian_meaning": jungian_meaning,
            "related_symbol_ids": related_symbol_ids,
            "associated_archetypes": associated_archetypes,
            "example_dream_contexts": example_dream_contexts,
        }.items():
            setattr(jungian_symbols_edited_record, key, value)

        db.commit()

        db.refresh(jungian_symbols_edited_record)

        jungian_symbols_edited_record = (
            jungian_symbols_edited_record.to_dict()
            if hasattr(jungian_symbols_edited_record, "to_dict")
            else vars(jungian_symbols_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"jungian_symbols_edited_record": jungian_symbols_edited_record},
    }
    return res


async def get_dream_archetype_occurrences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DreamArchetypeOccurrences)
    query = query.filter(and_(models.DreamArchetypeOccurrences.id == id))

    dream_archetype_occurrences_one = query.first()

    dream_archetype_occurrences_one = (
        (
            dream_archetype_occurrences_one.to_dict()
            if hasattr(dream_archetype_occurrences_one, "to_dict")
            else vars(dream_archetype_occurrences_one)
        )
        if dream_archetype_occurrences_one
        else dream_archetype_occurrences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_archetype_occurrences_one": dream_archetype_occurrences_one},
    }
    return res


async def post_dream_archetype_occurrences(
    request: Request,
    db: Session,
    raw_data: schemas.PostDreamArchetypeOccurrences,
):
    dream_id: Union[int, float] = raw_data.dream_id
    archetype_name: str = raw_data.archetype_name
    color_tag: str = raw_data.color_tag
    explanation: str = raw_data.explanation
    confidence: float = raw_data.confidence
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "dream_id": dream_id,
        "color_tag": color_tag,
        "confidence": confidence,
        "explanation": explanation,
        "created_at_dt": created_at_dt,
        "archetype_name": archetype_name,
    }
    new_dream_archetype_occurrences = models.DreamArchetypeOccurrences(
        **record_to_be_added
    )
    db.add(new_dream_archetype_occurrences)
    db.commit()
    db.refresh(new_dream_archetype_occurrences)
    dream_archetype_occurrences_inserted_record = (
        new_dream_archetype_occurrences.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "dream_archetype_occurrences_inserted_record": dream_archetype_occurrences_inserted_record
        },
    }
    return res


async def get_dream_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DreamEntries)
    query = query.filter(and_(models.DreamEntries.id == id))

    dream_entries_one = query.first()

    dream_entries_one = (
        (
            dream_entries_one.to_dict()
            if hasattr(dream_entries_one, "to_dict")
            else vars(dream_entries_one)
        )
        if dream_entries_one
        else dream_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_entries_one": dream_entries_one},
    }
    return res


async def post_dream_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostDreamEntries,
):
    user_id: Union[int, float] = raw_data.user_id
    raw_text: str = raw_data.raw_text
    voice_transcript: str = raw_data.voice_transcript
    entry_mode: str = raw_data.entry_mode
    mood_tags: str = raw_data.mood_tags
    emotion_scores: str = raw_data.emotion_scores
    context_notes: str = raw_data.context_notes
    analysis_status: str = raw_data.analysis_status
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "raw_text": raw_text,
        "mood_tags": mood_tags,
        "entry_mode": entry_mode,
        "context_notes": context_notes,
        "emotion_scores": emotion_scores,
        "recorded_at_dt": recorded_at_dt,
        "analysis_status": analysis_status,
        "voice_transcript": voice_transcript,
    }
    new_dream_entries = models.DreamEntries(**record_to_be_added)
    db.add(new_dream_entries)
    db.commit()
    db.refresh(new_dream_entries)
    dream_entries_inserted_record = new_dream_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_entries_inserted_record": dream_entries_inserted_record},
    }
    return res


async def get_unconscious_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UnconsciousProfiles)
    query = query.filter(and_(models.UnconsciousProfiles.id == id))

    unconscious_profiles_one = query.first()

    unconscious_profiles_one = (
        (
            unconscious_profiles_one.to_dict()
            if hasattr(unconscious_profiles_one, "to_dict")
            else vars(unconscious_profiles_one)
        )
        if unconscious_profiles_one
        else unconscious_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"unconscious_profiles_one": unconscious_profiles_one},
    }
    return res


async def post_unconscious_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUnconsciousProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    dominant_archetypes: str = raw_data.dominant_archetypes
    symbol_clusters: str = raw_data.symbol_clusters
    shadow_themes: str = raw_data.shadow_themes
    emotional_arc: str = raw_data.emotional_arc
    individuation_stage: str = raw_data.individuation_stage
    profile_narrative: str = raw_data.profile_narrative
    total_dreams_analyzed: Union[int, float] = raw_data.total_dreams_analyzed
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "emotional_arc": emotional_arc,
        "shadow_themes": shadow_themes,
        "updated_at_dt": updated_at_dt,
        "symbol_clusters": symbol_clusters,
        "profile_narrative": profile_narrative,
        "dominant_archetypes": dominant_archetypes,
        "individuation_stage": individuation_stage,
        "total_dreams_analyzed": total_dreams_analyzed,
    }
    new_unconscious_profiles = models.UnconsciousProfiles(**record_to_be_added)
    db.add(new_unconscious_profiles)
    db.commit()
    db.refresh(new_unconscious_profiles)
    unconscious_profiles_inserted_record = new_unconscious_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "unconscious_profiles_inserted_record": unconscious_profiles_inserted_record
        },
    }
    return res


async def put_unconscious_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUnconsciousProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    dominant_archetypes: str = raw_data.dominant_archetypes
    symbol_clusters: str = raw_data.symbol_clusters
    shadow_themes: str = raw_data.shadow_themes
    emotional_arc: str = raw_data.emotional_arc
    individuation_stage: str = raw_data.individuation_stage
    profile_narrative: str = raw_data.profile_narrative
    total_dreams_analyzed: Union[int, float] = raw_data.total_dreams_analyzed
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UnconsciousProfiles)
    query = query.filter(and_(models.UnconsciousProfiles.id == id))
    unconscious_profiles_edited_record = query.first()

    if unconscious_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "emotional_arc": emotional_arc,
            "shadow_themes": shadow_themes,
            "updated_at_dt": updated_at_dt,
            "symbol_clusters": symbol_clusters,
            "profile_narrative": profile_narrative,
            "dominant_archetypes": dominant_archetypes,
            "individuation_stage": individuation_stage,
            "total_dreams_analyzed": total_dreams_analyzed,
        }.items():
            setattr(unconscious_profiles_edited_record, key, value)

        db.commit()

        db.refresh(unconscious_profiles_edited_record)

        unconscious_profiles_edited_record = (
            unconscious_profiles_edited_record.to_dict()
            if hasattr(unconscious_profiles_edited_record, "to_dict")
            else vars(unconscious_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "unconscious_profiles_edited_record": unconscious_profiles_edited_record
        },
    }
    return res


async def delete_unconscious_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UnconsciousProfiles)
    query = query.filter(and_(models.UnconsciousProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        unconscious_profiles_deleted = record_to_delete.to_dict()
    else:
        unconscious_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"unconscious_profiles_deleted": unconscious_profiles_deleted},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_dream_archetype_occurrences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDreamArchetypeOccurrencesId,
):
    id: str = raw_data.id
    dream_id: Union[int, float] = raw_data.dream_id
    archetype_name: str = raw_data.archetype_name
    color_tag: str = raw_data.color_tag
    explanation: str = raw_data.explanation
    confidence: float = raw_data.confidence
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DreamArchetypeOccurrences)
    query = query.filter(and_(models.DreamArchetypeOccurrences.id == id))
    dream_archetype_occurrences_edited_record = query.first()

    if dream_archetype_occurrences_edited_record:
        for key, value in {
            "id": id,
            "dream_id": dream_id,
            "color_tag": color_tag,
            "confidence": confidence,
            "explanation": explanation,
            "created_at_dt": created_at_dt,
            "archetype_name": archetype_name,
        }.items():
            setattr(dream_archetype_occurrences_edited_record, key, value)

        db.commit()

        db.refresh(dream_archetype_occurrences_edited_record)

        dream_archetype_occurrences_edited_record = (
            dream_archetype_occurrences_edited_record.to_dict()
            if hasattr(dream_archetype_occurrences_edited_record, "to_dict")
            else vars(dream_archetype_occurrences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "dream_archetype_occurrences_edited_record": dream_archetype_occurrences_edited_record
        },
    }
    return res


async def delete_dream_archetype_occurrences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DreamArchetypeOccurrences)
    query = query.filter(and_(models.DreamArchetypeOccurrences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        dream_archetype_occurrences_deleted = record_to_delete.to_dict()
    else:
        dream_archetype_occurrences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "dream_archetype_occurrences_deleted": dream_archetype_occurrences_deleted
        },
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def put_dream_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDreamEntriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    raw_text: str = raw_data.raw_text
    voice_transcript: str = raw_data.voice_transcript
    entry_mode: str = raw_data.entry_mode
    mood_tags: str = raw_data.mood_tags
    emotion_scores: str = raw_data.emotion_scores
    context_notes: str = raw_data.context_notes
    analysis_status: str = raw_data.analysis_status
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.DreamEntries)
    query = query.filter(and_(models.DreamEntries.id == id))
    dream_entries_edited_record = query.first()

    if dream_entries_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "raw_text": raw_text,
            "mood_tags": mood_tags,
            "entry_mode": entry_mode,
            "context_notes": context_notes,
            "emotion_scores": emotion_scores,
            "recorded_at_dt": recorded_at_dt,
            "analysis_status": analysis_status,
            "voice_transcript": voice_transcript,
        }.items():
            setattr(dream_entries_edited_record, key, value)

        db.commit()

        db.refresh(dream_entries_edited_record)

        dream_entries_edited_record = (
            dream_entries_edited_record.to_dict()
            if hasattr(dream_entries_edited_record, "to_dict")
            else vars(dream_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_entries_edited_record": dream_entries_edited_record},
    }
    return res


async def delete_dream_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DreamEntries)
    query = query.filter(and_(models.DreamEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        dream_entries_deleted = record_to_delete.to_dict()
    else:
        dream_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_entries_deleted": dream_entries_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhcHVydmEuc21yaXRpKzFAbWF5c29uLmRldiIsICJ1c2VyX2lkIjogIjNlODE3ZmI1OWJkNDQxMThhMDE5ODQwNDMyMTljMzQwIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjEiLCAidXNlcl9uYW1lIjogIkFwdXJ2YXRlc3QiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODEwNjk1NzgsICJleHBpcnlfdGltZSI6IDE3ODEwNjk1Nzh9wghLX1MLiYBkKfmmWcuYR91JlW9r5NPc7L7-leItZtCcC822Z5BCVWgliNissQ6H_Ks0JAjjlNPIFgV0R1-uDw",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_9159c8ca45ad4a75857f1eedcbabc0c5",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """s1hZVAZFP8KInVdEwPfQYwqseLR2lTlAO1VDZ3CyUAM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def delete_user_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserSettings)
    query = query.filter(and_(models.UserSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_settings_deleted = record_to_delete.to_dict()
    else:
        user_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_settings_deleted": user_settings_deleted},
    }
    return res


async def delete_jungian_symbols_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.JungianSymbols)
    query = query.filter(and_(models.JungianSymbols.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        jungian_symbols_deleted = record_to_delete.to_dict()
    else:
        jungian_symbols_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"jungian_symbols_deleted": jungian_symbols_deleted},
    }
    return res


async def delete_dream_streaks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DreamStreaks)
    query = query.filter(and_(models.DreamStreaks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        dream_streaks_deleted = record_to_delete.to_dict()
    else:
        dream_streaks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"dream_streaks_deleted": dream_streaks_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """s1hZVAZFP8KInVdEwPfQYwqseLR2lTlAO1VDZ3CyUAM="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res
