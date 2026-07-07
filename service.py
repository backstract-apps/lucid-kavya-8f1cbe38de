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
    if isinstance(date_string, datetime):
        return date_string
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhbXVseWFqc3NwZGFAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiNGZhNzIyMzdjZGMyNDNjZWI1ZThkMDI4MWQyZDEyNzEiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiYW11bHlhbSIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4NDAxNjE2OSwgImV4cGlyeV90aW1lIjogMTc4NDAxNjE2OX3QuHmKXUqwG6xPM3NaMaNZCRyiAm69MK6oR5hJPM5laa9mHfFS_xa30_GvIqKmxvssxoRYhrySwI1vJF_wyaMN",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_9ab0d9f50b2c46529dfde22c1f11be71",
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

    secret_key = """_Q8H99KLk_9YghX_gKL3qe2hIquV6Ixe9DvUm5L5zUg="""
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


async def get_habit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.HabitLogs)

    habit_logs_all = query.all()
    habit_logs_all = (
        [new_data.to_dict() for new_data in habit_logs_all]
        if habit_logs_all
        else habit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"habit_logs_all": habit_logs_all},
    }
    return res


async def get_habit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HabitLogs)
    query = query.filter(and_(models.HabitLogs.id == id))

    habit_logs_one = query.first()

    habit_logs_one = (
        (
            habit_logs_one.to_dict()
            if hasattr(habit_logs_one, "to_dict")
            else vars(habit_logs_one)
        )
        if habit_logs_one
        else habit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"habit_logs_one": habit_logs_one},
    }
    return res


async def post_habit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostHabitLogs,
):
    habit_id: Union[int, float] = raw_data.habit_id
    completed_date_dt: str = convert_to_datetime(raw_data.completed_date_dt)
    completed_count: Union[int, float] = raw_data.completed_count
    streak_at_time: Union[int, float] = raw_data.streak_at_time
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "habit_id": habit_id,
        "created_at_dt": created_at_dt,
        "streak_at_time": streak_at_time,
        "completed_count": completed_count,
        "completed_date_dt": completed_date_dt,
    }
    new_habit_logs = models.HabitLogs(**record_to_be_added)
    db.add(new_habit_logs)
    db.commit()
    db.refresh(new_habit_logs)
    habit_logs_inserted_record = new_habit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"habit_logs_inserted_record": habit_logs_inserted_record},
    }
    return res


async def put_habit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHabitLogsId,
):
    id: str = raw_data.id
    habit_id: Union[int, float] = raw_data.habit_id
    completed_date_dt: str = convert_to_datetime(raw_data.completed_date_dt)
    completed_count: Union[int, float] = raw_data.completed_count
    streak_at_time: Union[int, float] = raw_data.streak_at_time
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.HabitLogs)
    query = query.filter(and_(models.HabitLogs.id == id))
    habit_logs_edited_record = query.first()

    if habit_logs_edited_record:
        for key, value in {
            "id": id,
            "habit_id": habit_id,
            "created_at_dt": created_at_dt,
            "streak_at_time": streak_at_time,
            "completed_count": completed_count,
            "completed_date_dt": completed_date_dt,
        }.items():
            setattr(habit_logs_edited_record, key, value)

        db.commit()

        db.refresh(habit_logs_edited_record)

        habit_logs_edited_record = (
            habit_logs_edited_record.to_dict()
            if hasattr(habit_logs_edited_record, "to_dict")
            else vars(habit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"habit_logs_edited_record": habit_logs_edited_record},
    }
    return res


async def delete_habit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.HabitLogs)
    query = query.filter(and_(models.HabitLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        habit_logs_deleted = record_to_delete.to_dict()
    else:
        habit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"habit_logs_deleted": habit_logs_deleted},
    }
    return res


async def get_habits(
    request: Request,
    db: Session,
):

    query = db.query(models.Habits)

    habits_all = query.all()
    habits_all = (
        [new_data.to_dict() for new_data in habits_all] if habits_all else habits_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"habits_all": habits_all},
    }
    return res


async def get_habits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Habits)
    query = query.filter(and_(models.Habits.id == id))

    habits_one = query.first()

    habits_one = (
        (habits_one.to_dict() if hasattr(habits_one, "to_dict") else vars(habits_one))
        if habits_one
        else habits_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"habits_one": habits_one},
    }
    return res


async def post_habits(
    request: Request,
    db: Session,
    raw_data: schemas.PostHabits,
):
    routine_id: Union[int, float] = raw_data.routine_id
    name: str = raw_data.name
    frequency_type: str = raw_data.frequency_type
    frequency_days: str = raw_data.frequency_days
    target_count: Union[int, float] = raw_data.target_count
    reminder_time: str = convert_to_datetime(raw_data.reminder_time)
    reminder_enabled: Union[int, float] = raw_data.reminder_enabled
    notes: str = raw_data.notes
    sort_order: Union[int, float] = raw_data.sort_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "notes": notes,
        "is_active": is_active,
        "routine_id": routine_id,
        "sort_order": sort_order,
        "target_count": target_count,
        "created_at_dt": created_at_dt,
        "reminder_time": reminder_time,
        "updated_at_dt": updated_at_dt,
        "frequency_days": frequency_days,
        "frequency_type": frequency_type,
        "reminder_enabled": reminder_enabled,
    }
    new_habits = models.Habits(**record_to_be_added)
    db.add(new_habits)
    db.commit()
    db.refresh(new_habits)
    habits_inserted_record = new_habits.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"habits_inserted_record": habits_inserted_record},
    }
    return res


async def put_habits_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutHabitsId,
):
    id: str = raw_data.id
    routine_id: Union[int, float] = raw_data.routine_id
    name: str = raw_data.name
    frequency_type: str = raw_data.frequency_type
    frequency_days: str = raw_data.frequency_days
    target_count: Union[int, float] = raw_data.target_count
    reminder_time: str = convert_to_datetime(raw_data.reminder_time)
    reminder_enabled: Union[int, float] = raw_data.reminder_enabled
    notes: str = raw_data.notes
    sort_order: Union[int, float] = raw_data.sort_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Habits)
    query = query.filter(and_(models.Habits.id == id))
    habits_edited_record = query.first()

    if habits_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "notes": notes,
            "is_active": is_active,
            "routine_id": routine_id,
            "sort_order": sort_order,
            "target_count": target_count,
            "created_at_dt": created_at_dt,
            "reminder_time": reminder_time,
            "updated_at_dt": updated_at_dt,
            "frequency_days": frequency_days,
            "frequency_type": frequency_type,
            "reminder_enabled": reminder_enabled,
        }.items():
            setattr(habits_edited_record, key, value)

        db.commit()

        db.refresh(habits_edited_record)

        habits_edited_record = (
            habits_edited_record.to_dict()
            if hasattr(habits_edited_record, "to_dict")
            else vars(habits_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"habits_edited_record": habits_edited_record},
    }
    return res


async def delete_habits_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Habits)
    query = query.filter(and_(models.Habits.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        habits_deleted = record_to_delete.to_dict()
    else:
        habits_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"habits_deleted": habits_deleted},
    }
    return res


async def get_user_preferences(
    request: Request,
    db: Session,
):

    query = db.query(models.UserPreferences)

    user_preferences_all = query.all()
    user_preferences_all = (
        [new_data.to_dict() for new_data in user_preferences_all]
        if user_preferences_all
        else user_preferences_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_all": user_preferences_all},
    }
    return res


async def get_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    user_preferences_one = query.first()

    user_preferences_one = (
        (
            user_preferences_one.to_dict()
            if hasattr(user_preferences_one, "to_dict")
            else vars(user_preferences_one)
        )
        if user_preferences_one
        else user_preferences_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_one": user_preferences_one},
    }
    return res


async def post_user_preferences(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserPreferences,
):
    user_id: Union[int, float] = raw_data.user_id
    notification_enabled: Union[int, float] = raw_data.notification_enabled
    theme: str = raw_data.theme
    goal_description: str = raw_data.goal_description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "theme": theme,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "goal_description": goal_description,
        "notification_enabled": notification_enabled,
    }
    new_user_preferences = models.UserPreferences(**record_to_be_added)
    db.add(new_user_preferences)
    db.commit()
    db.refresh(new_user_preferences)
    user_preferences_inserted_record = new_user_preferences.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_inserted_record": user_preferences_inserted_record},
    }
    return res


async def put_user_preferences_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserPreferencesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_enabled: Union[int, float] = raw_data.notification_enabled
    theme: str = raw_data.theme
    goal_description: str = raw_data.goal_description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))
    user_preferences_edited_record = query.first()

    if user_preferences_edited_record:
        for key, value in {
            "id": id,
            "theme": theme,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "goal_description": goal_description,
            "notification_enabled": notification_enabled,
        }.items():
            setattr(user_preferences_edited_record, key, value)

        db.commit()

        db.refresh(user_preferences_edited_record)

        user_preferences_edited_record = (
            user_preferences_edited_record.to_dict()
            if hasattr(user_preferences_edited_record, "to_dict")
            else vars(user_preferences_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_edited_record": user_preferences_edited_record},
    }
    return res


async def get_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.Badges)

    badges_all = query.all()
    badges_all = (
        [new_data.to_dict() for new_data in badges_all] if badges_all else badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_all": badges_all},
    }
    return res


async def delete_user_preferences_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserPreferences)
    query = query.filter(and_(models.UserPreferences.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_preferences_deleted = record_to_delete.to_dict()
    else:
        user_preferences_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_preferences_deleted": user_preferences_deleted},
    }
    return res


async def get_routines(
    request: Request,
    db: Session,
):

    query = db.query(models.Routines)

    routines_all = query.all()
    routines_all = (
        [new_data.to_dict() for new_data in routines_all]
        if routines_all
        else routines_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_all": routines_all},
    }
    return res


async def get_user_badges(
    request: Request,
    db: Session,
):

    query = db.query(models.UserBadges)

    user_badges_all = query.all()
    user_badges_all = (
        [new_data.to_dict() for new_data in user_badges_all]
        if user_badges_all
        else user_badges_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_all": user_badges_all},
    }
    return res


async def get_routines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Routines)
    query = query.filter(and_(models.Routines.id == id))

    routines_one = query.first()

    routines_one = (
        (
            routines_one.to_dict()
            if hasattr(routines_one, "to_dict")
            else vars(routines_one)
        )
        if routines_one
        else routines_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_one": routines_one},
    }
    return res


async def get_user_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    user_badges_one = query.first()

    user_badges_one = (
        (
            user_badges_one.to_dict()
            if hasattr(user_badges_one, "to_dict")
            else vars(user_badges_one)
        )
        if user_badges_one
        else user_badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_one": user_badges_one},
    }
    return res


async def get_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))

    badges_one = query.first()

    badges_one = (
        (badges_one.to_dict() if hasattr(badges_one, "to_dict") else vars(badges_one))
        if badges_one
        else badges_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_one": badges_one},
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


async def post_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostBadges,
):
    name: str = raw_data.name
    description: str = raw_data.description
    icon: str = raw_data.icon
    requirement_days: Union[int, float] = raw_data.requirement_days
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "icon": icon,
        "name": name,
        "description": description,
        "created_at_dt": created_at_dt,
        "requirement_days": requirement_days,
    }
    new_badges = models.Badges(**record_to_be_added)
    db.add(new_badges)
    db.commit()
    db.refresh(new_badges)
    badges_inserted_record = new_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_inserted_record": badges_inserted_record},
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


async def put_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBadgesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    icon: str = raw_data.icon
    requirement_days: Union[int, float] = raw_data.requirement_days
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))
    badges_edited_record = query.first()

    if badges_edited_record:
        for key, value in {
            "id": id,
            "icon": icon,
            "name": name,
            "description": description,
            "created_at_dt": created_at_dt,
            "requirement_days": requirement_days,
        }.items():
            setattr(badges_edited_record, key, value)

        db.commit()

        db.refresh(badges_edited_record)

        badges_edited_record = (
            badges_edited_record.to_dict()
            if hasattr(badges_edited_record, "to_dict")
            else vars(badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_edited_record": badges_edited_record},
    }
    return res


async def post_routines(
    request: Request,
    db: Session,
    raw_data: schemas.PostRoutines,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    description: str = raw_data.description
    icon: str = raw_data.icon
    time_of_day: str = raw_data.time_of_day
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "icon": icon,
        "title": title,
        "user_id": user_id,
        "is_active": is_active,
        "description": description,
        "time_of_day": time_of_day,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_routines = models.Routines(**record_to_be_added)
    db.add(new_routines)
    db.commit()
    db.refresh(new_routines)
    routines_inserted_record = new_routines.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_inserted_record": routines_inserted_record},
    }
    return res


async def put_routines_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRoutinesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    description: str = raw_data.description
    icon: str = raw_data.icon
    time_of_day: str = raw_data.time_of_day
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Routines)
    query = query.filter(and_(models.Routines.id == id))
    routines_edited_record = query.first()

    if routines_edited_record:
        for key, value in {
            "id": id,
            "icon": icon,
            "title": title,
            "user_id": user_id,
            "is_active": is_active,
            "description": description,
            "time_of_day": time_of_day,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(routines_edited_record, key, value)

        db.commit()

        db.refresh(routines_edited_record)

        routines_edited_record = (
            routines_edited_record.to_dict()
            if hasattr(routines_edited_record, "to_dict")
            else vars(routines_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_edited_record": routines_edited_record},
    }
    return res


async def delete_routines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Routines)
    query = query.filter(and_(models.Routines.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        routines_deleted = record_to_delete.to_dict()
    else:
        routines_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"routines_deleted": routines_deleted},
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


async def post_user_badges(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserBadges,
):
    user_id: Union[int, float] = raw_data.user_id
    habit_id: Union[int, float] = raw_data.habit_id
    badge_id: Union[int, float] = raw_data.badge_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "badge_id": badge_id,
        "habit_id": habit_id,
        "earned_at_dt": earned_at_dt,
    }
    new_user_badges = models.UserBadges(**record_to_be_added)
    db.add(new_user_badges)
    db.commit()
    db.refresh(new_user_badges)
    user_badges_inserted_record = new_user_badges.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_inserted_record": user_badges_inserted_record},
    }
    return res


async def put_user_badges_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserBadgesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    habit_id: Union[int, float] = raw_data.habit_id
    badge_id: Union[int, float] = raw_data.badge_id
    earned_at_dt: str = convert_to_datetime(raw_data.earned_at_dt)

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))
    user_badges_edited_record = query.first()

    if user_badges_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "badge_id": badge_id,
            "habit_id": habit_id,
            "earned_at_dt": earned_at_dt,
        }.items():
            setattr(user_badges_edited_record, key, value)

        db.commit()

        db.refresh(user_badges_edited_record)

        user_badges_edited_record = (
            user_badges_edited_record.to_dict()
            if hasattr(user_badges_edited_record, "to_dict")
            else vars(user_badges_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_edited_record": user_badges_edited_record},
    }
    return res


async def delete_user_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserBadges)
    query = query.filter(and_(models.UserBadges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_badges_deleted = record_to_delete.to_dict()
    else:
        user_badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_badges_deleted": user_badges_deleted},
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

    secret_key = """_Q8H99KLk_9YghX_gKL3qe2hIquV6Ixe9DvUm5L5zUg="""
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


async def delete_badges_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Badges)
    query = query.filter(and_(models.Badges.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        badges_deleted = record_to_delete.to_dict()
    else:
        badges_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"badges_deleted": badges_deleted},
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
            """_Q8H99KLk_9YghX_gKL3qe2hIquV6Ixe9DvUm5L5zUg=""",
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
