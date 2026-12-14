"""Pydantic schemas for SMOP V4 Authentication, Workspaces, and History."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# --- Auth Schemas ---
class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6, description="Password must be at least 6 characters")
    full_name: Optional[str] = Field(None, max_length=100)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: Optional[str] = None
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# --- Dataset Schemas ---
class DatasetItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    filename: str
    file_type: str
    file_size: int
    status: str
    is_active: bool
    uploaded_at: datetime
    row_count: Optional[int] = None
    column_count: Optional[int] = None


class DatasetListResponse(BaseModel):
    datasets: List[DatasetItemResponse]
    active_dataset_id: Optional[str] = None


# --- Prediction History Schemas ---
class PredictionRecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    location: str
    temperature: Optional[float] = None
    rainfall: Optional[float] = None
    humidity: Optional[float] = None
    previous_cases: Optional[float] = None
    predicted_cases: float
    risk_category: str
    model_id: Optional[str] = None
    created_at: datetime


class PredictionHistoryResponse(BaseModel):
    predictions: List[PredictionRecordResponse]
    total_count: int
