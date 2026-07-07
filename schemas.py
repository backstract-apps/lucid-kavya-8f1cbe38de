from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Badges(BaseModel):
    name: str
    description: Optional[str]=None
    icon: Optional[str]=None
    requirement_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadBadges(BaseModel):
    name: str
    description: Optional[str]=None
    icon: Optional[str]=None
    requirement_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class HabitLogs(BaseModel):
    habit_id: Optional[Union[int, float]]=None
    completed_date_dt: Optional[Any]=None
    completed_count: Optional[Union[int, float]]=None
    streak_at_time: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadHabitLogs(BaseModel):
    habit_id: Optional[Union[int, float]]=None
    completed_date_dt: Optional[Any]=None
    completed_count: Optional[Union[int, float]]=None
    streak_at_time: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Habits(BaseModel):
    routine_id: Optional[Union[int, float]]=None
    name: str
    frequency_type: Optional[str]=None
    frequency_days: Optional[str]=None
    target_count: Optional[Union[int, float]]=None
    reminder_time: Optional[str]=None
    reminder_enabled: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadHabits(BaseModel):
    routine_id: Optional[Union[int, float]]=None
    name: str
    frequency_type: Optional[str]=None
    frequency_days: Optional[str]=None
    target_count: Optional[Union[int, float]]=None
    reminder_time: Optional[str]=None
    reminder_enabled: Optional[Union[int, float]]=None
    notes: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Routines(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    icon: Optional[str]=None
    time_of_day: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRoutines(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    icon: Optional[str]=None
    time_of_day: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserBadges(BaseModel):
    user_id: Optional[Union[int, float]]=None
    habit_id: Optional[Union[int, float]]=None
    badge_id: Optional[Union[int, float]]=None
    earned_at_dt: Optional[Any]=None


class ReadUserBadges(BaseModel):
    user_id: Optional[Union[int, float]]=None
    habit_id: Optional[Union[int, float]]=None
    badge_id: Optional[Union[int, float]]=None
    earned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserPreferences(BaseModel):
    user_id: Optional[Union[int, float]]=None
    notification_enabled: Optional[Union[int, float]]=None
    theme: Optional[str]=None
    goal_description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserPreferences(BaseModel):
    user_id: Optional[Union[int, float]]=None
    notification_enabled: Optional[Union[int, float]]=None
    theme: Optional[str]=None
    goal_description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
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




class PostHabitLogs(BaseModel):
    habit_id: Optional[int]=None
    completed_date_dt: Optional[str]=None
    completed_count: Optional[int]=None
    streak_at_time: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHabitLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    habit_id: Optional[int]=None
    completed_date_dt: Optional[str]=None
    completed_count: Optional[int]=None
    streak_at_time: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostHabits(BaseModel):
    routine_id: Optional[int]=None
    name: str = Field(..., max_length=100)
    frequency_type: Optional[str]=None
    frequency_days: Optional[str]=None
    target_count: Optional[int]=None
    reminder_time: Optional[str]=None
    reminder_enabled: Optional[int]=None
    notes: Optional[str]=None
    sort_order: Optional[int]=None
    is_active: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutHabitsId(BaseModel):
    id: str = Field(..., max_length=100)
    routine_id: Optional[int]=None
    name: str = Field(..., max_length=100)
    frequency_type: Optional[str]=None
    frequency_days: Optional[str]=None
    target_count: Optional[int]=None
    reminder_time: Optional[str]=None
    reminder_enabled: Optional[int]=None
    notes: Optional[str]=None
    sort_order: Optional[int]=None
    is_active: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserPreferences(BaseModel):
    user_id: Optional[int]=None
    notification_enabled: Optional[int]=None
    theme: Optional[str]=None
    goal_description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserPreferencesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    notification_enabled: Optional[Union[int, float]]=None
    theme: Optional[str]=None
    goal_description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostBadges(BaseModel):
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon: Optional[str]=None
    requirement_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon: Optional[str]=None
    requirement_days: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRoutines(BaseModel):
    user_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon: Optional[str]=None
    time_of_day: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRoutinesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=100)
    description: Optional[str]=None
    icon: Optional[str]=None
    time_of_day: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUserBadges(BaseModel):
    user_id: Optional[Union[int, float]]=None
    habit_id: Optional[Union[int, float]]=None
    badge_id: Optional[Union[int, float]]=None
    earned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserBadgesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    habit_id: Optional[Union[int, float]]=None
    badge_id: Optional[Union[int, float]]=None
    earned_at_dt: Optional[str]=None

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



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetHabitLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_habit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHabitLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_habit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetHabitsIdQueryParams(BaseModel):
    """Query parameter validation for get_habits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteHabitsIdQueryParams(BaseModel):
    """Query parameter validation for delete_habits_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserPreferencesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_preferences_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRoutinesIdQueryParams(BaseModel):
    """Query parameter validation for get_routines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBadgesIdQueryParams(BaseModel):
    """Query parameter validation for get_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRoutinesIdQueryParams(BaseModel):
    """Query parameter validation for delete_routines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBadgesIdQueryParams(BaseModel):
    """Query parameter validation for delete_badges_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
