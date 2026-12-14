"""FastAPI router for SMOP V4 Authentication, User Workspaces, and Prediction History."""

import logging
from typing import Dict, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from src.v4.database import get_db
from src.v4.models import User
from src.v4.schemas import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse,
    DatasetItemResponse,
    DatasetListResponse,
    PredictionHistoryResponse,
    PredictionRecordResponse
)
from src.v4.security import create_access_token
from src.v4.service import UserService, DatasetService, PredictionHistoryService
from src.v4.dependencies import get_current_user
from src.gateway.contracts import DatasetContext


logger = logging.getLogger("smop.v4.routes")

auth_router = APIRouter(prefix="/api/auth", tags=["Authentication & Identity"])
workspace_router = APIRouter(prefix="/api", tags=["User Workspaces & History"])


@auth_router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(req: UserRegister, db: Session = Depends(get_db)):
    """Registers a new user account and returns an authenticated JWT token."""
    try:
        user = UserService.register(db, email=req.email, password=req.password, full_name=req.full_name)
        token = create_access_token({"sub": str(user.id), "email": user.email})
        return TokenResponse(
            access_token=token,
            token_type="bearer",
            user=UserResponse.model_validate(user)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Registration error for {req.email}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to register user."
        )


@auth_router.post("/login", response_model=TokenResponse)
def login(req: UserLogin, db: Session = Depends(get_db)):
    """Authenticates user credentials and issues a signed JWT access token."""
    user = UserService.authenticate(db, email=req.email, password=req.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token = create_access_token({"sub": str(user.id), "email": user.email})
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


@auth_router.post("/logout")
def logout(current_user: User = Depends(get_current_user)):
    """Logs out the user session."""
    return {"message": f"User {current_user.email} successfully logged out."}


@auth_router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Returns the profile of the currently authenticated user."""
    return UserResponse.model_validate(current_user)


# --- Workspace & Dataset Ownership Endpoints ---

@workspace_router.get("/datasets", response_model=DatasetListResponse)
def list_user_datasets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lists all datasets owned by the currently authenticated user."""
    datasets = DatasetService.list_datasets(db, current_user.id)
    active_ds = DatasetService.get_active_dataset(db, current_user.id)
    return DatasetListResponse(
        datasets=[DatasetItemResponse.model_validate(d) for d in datasets],
        active_dataset_id=active_ds.id if active_ds else None
    )


@workspace_router.delete("/datasets/{dataset_id}")
def delete_user_dataset(
    dataset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Deletes a dataset owned by the user. Enforces strict cross-user isolation."""
    active_ds = DatasetService.get_active_dataset(db, current_user.id)
    was_active = active_ds is not None and active_ds.id == dataset_id

    deleted = DatasetService.delete_dataset(db, user_id=current_user.id, dataset_id=dataset_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dataset not found or you do not have permission to delete it."
        )
    if was_active:
        from src.v4.user_resolver import user_gateway_manager
        user_gateway_manager.clear_user_dataset(current_user.id)
    return {"message": "Dataset successfully deleted from workspace."}


@workspace_router.post("/datasets/{dataset_id}/activate", response_model=DatasetContext)
def activate_user_dataset(
    dataset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Reactivates a previously uploaded dataset from disk storage,
    establishing it as the active DynamicProvider in the user's workspace.
    """
    try:
        dataset, context = DatasetService.activate_dataset(db, user_id=current_user.id, dataset_id=dataset_id)
        return context
    except ValueError as e:
        status_code = status.HTTP_404_NOT_FOUND if "not found" in str(e).lower() else getattr(status, "HTTP_422_UNPROCESSABLE_CONTENT", 422)
        raise HTTPException(status_code=status_code, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to activate dataset {dataset_id} for user {current_user.id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to activate dataset from storage."
        )


# --- Prediction History Endpoints ---

@workspace_router.get("/predictions/history", response_model=PredictionHistoryResponse)
def get_prediction_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieves prediction history records owned by the authenticated user."""
    history = PredictionHistoryService.list_history(db, current_user.id, limit=50)
    return PredictionHistoryResponse(
        predictions=[PredictionRecordResponse.model_validate(h) for h in history],
        total_count=len(history)
    )
