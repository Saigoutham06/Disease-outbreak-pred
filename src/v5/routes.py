"""FastAPI routes for SMOP V5: Pathogen Intelligence, Tasks, and Surveillance Exports."""

import logging
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import HTMLResponse, PlainTextResponse
from sqlalchemy.orm import Session
from src.v4.database import get_db
from src.v4.dependencies import get_current_user, get_optional_current_user
from src.v4.models import User
from src.v4.user_resolver import user_gateway_manager
from src.v5.ingestion import UnifiedIngestionService
from src.v5.pathogen import PathogenIntelligenceEngine, PathogenIntelligenceResponse, PathogenRegistry
from src.v5.export import SurveillanceExportEngine

logger = logging.getLogger("smop.v5.routes")

v5_router = APIRouter(prefix="/api", tags=["V5 Enterprise Surveillance & Pathogen Intelligence"])


@v5_router.get("/tasks/{task_id}", response_model=Dict[str, Any])
def get_task_status(
    task_id: int,
    current_user: User = Depends(get_current_user)
):
    """Polls status and stage progress of an asynchronous dataset ingestion task."""
    task = UnifiedIngestionService.get_task_status(task_id)
    if not task or task.get("user_id") != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task {task_id} not found."
        )
    return task


@v5_router.get("/pathogen/registry", response_model=List[Dict[str, Any]])
def get_pathogen_registry():
    """Returns the offline biological pathogen knowledge base."""
    return PathogenRegistry.load()


@v5_router.get("/pathogen/intelligence", response_model=PathogenIntelligenceResponse)
def get_pathogen_intelligence(
    pathogen_id: Optional[str] = None,
    current_user: Optional[User] = Depends(get_optional_current_user)
):
    """
    Computes empirical reproduction numbers (Rt) from the active dataset
    and compares against biological baseline parameters to detect anomalous surges.
    """
    user_id = current_user.id if current_user else None
    context = user_gateway_manager.get_context(user_id)
    analysis = user_gateway_manager.get_analysis(user_id)

    time_series_dicts = [pt.model_dump() for pt in analysis.time_series]
    return PathogenIntelligenceEngine.analyze(
        dataset_name=context.dataset_name,
        time_series=time_series_dicts,
        pathogen_id=pathogen_id
    )


@v5_router.get("/export/bulletin", response_class=HTMLResponse)
def export_bulletin_html(
    current_user: Optional[User] = Depends(get_optional_current_user)
):
    """Generates an executive, print-ready HTML epidemiological surveillance bulletin."""
    user_id = current_user.id if current_user else None
    context = user_gateway_manager.get_context(user_id)
    analysis = user_gateway_manager.get_analysis(user_id)
    model_info = user_gateway_manager.get_model_info(user_id)

    time_series_dicts = [pt.model_dump() for pt in analysis.time_series]
    pathogen_intel = PathogenIntelligenceEngine.analyze(
        dataset_name=context.dataset_name,
        time_series=time_series_dicts
    )

    html_content = SurveillanceExportEngine.generate_bulletin_html(
        context=context,
        analysis=analysis,
        model_info=model_info,
        pathogen_intel=pathogen_intel
    )
    return HTMLResponse(content=html_content)


@v5_router.get("/export/csv", response_class=PlainTextResponse)
def export_surveillance_csv(
    current_user: Optional[User] = Depends(get_optional_current_user)
):
    """Exports clean, normalized epidemiological timeseries in standard CSV format."""
    user_id = current_user.id if current_user else None
    analysis = user_gateway_manager.get_analysis(user_id)
    csv_content = SurveillanceExportEngine.generate_surveillance_csv(analysis)
    return PlainTextResponse(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=smop_surveillance_data.csv"}
    )


@v5_router.get("/export/json")
def export_surveillance_json(
    current_user: Optional[User] = Depends(get_optional_current_user)
):
    """Exports comprehensive surveillance dataset, model metrics, and risk rankings in machine-readable JSON."""
    user_id = current_user.id if current_user else None
    context = user_gateway_manager.get_context(user_id)
    analysis = user_gateway_manager.get_analysis(user_id)
    model_info = user_gateway_manager.get_model_info(user_id)

    time_series_dicts = [pt.model_dump() for pt in analysis.time_series]
    pathogen_intel = PathogenIntelligenceEngine.analyze(
        dataset_name=context.dataset_name,
        time_series=time_series_dicts
    )

    return SurveillanceExportEngine.generate_surveillance_json(
        context=context,
        analysis=analysis,
        model_info=model_info,
        pathogen_intel=pathogen_intel
    )
