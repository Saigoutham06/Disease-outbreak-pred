"""FastAPI Gateway Application."""

import asyncio
import logging
from typing import Dict, Any, Optional
from fastapi import FastAPI, File, UploadFile, HTTPException, status, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from src.data.loader import DataIngestionError
from src.gateway.contracts import (
    SourceType,
    DatasetContext,
    AnalysisResponse,
    PredictionRequest,
    PredictionResponse,
    ModelInfoResponse
)
from src.gateway.resolver import gateway_router


from sqlalchemy.orm import Session
from src.v4.database import get_db
from src.v4.models import User
from src.v4.dependencies import get_optional_current_user
from src.v4.routes import auth_router, workspace_router
from src.v4.service import DatasetService, PredictionHistoryService
from src.v4.user_resolver import user_gateway_manager
from src.v5.ingestion import UnifiedIngestionService
from src.v5.routes import v5_router


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("smop.api")

app = FastAPI(
    title="Smart Disease Outbreak Prediction & Monitoring System API Gateway",
    description="Dynamic data ingestion, analytical payload gateway, model inference server, and V5 Enterprise Layer.",
    version="5.0.0"
)

# Enable CORS for local React integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register V4 & V5 routers
app.include_router(auth_router)
app.include_router(workspace_router)
app.include_router(v5_router)


@app.get("/api/health", tags=["System"])
def health_check() -> Dict[str, str]:
    return {"status": "ok", "service": "smop-api-gateway", "version": "5.0.0"}


@app.post("/api/upload", tags=["Data Gateway"], response_model=DatasetContext)
async def upload_dataset(
    file: UploadFile = File(...),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """
    Receives user-provided CSV or Excel dataset, validates schema,
    trains model on the uploaded data, and establishes DynamicProvider for user workspace.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided in upload.")
    
    try:
        max_upload_bytes = 20 * 1024 * 1024
        chunks = []
        total_bytes = 0
        while True:
            chunk = await file.read(1024 * 1024)
            if not chunk:
                break
            total_bytes += len(chunk)
            if total_bytes > max_upload_bytes:
                raise HTTPException(
                    status_code=getattr(status, "HTTP_413_CONTENT_TOO_LARGE", 413),
                    detail="File size exceeds maximum permitted limit of 20 MB."
                )
            chunks.append(chunk)
        content = b"".join(chunks)

        user_id = current_user.id if current_user else None
        return await asyncio.to_thread(
            UnifiedIngestionService.process_and_activate,
            user_id,
            content,
            file.filename,
        )
    except HTTPException:
        raise
    except DataIngestionError as e:
        logger.warning(f"Upload validation failed for {file.filename}: {str(e)}")
        raise HTTPException(
            status_code=getattr(status, "HTTP_422_UNPROCESSABLE_CONTENT", 422),
            detail=f"Data ingestion rejected: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Internal error processing dataset {file.filename}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process dataset: {str(e)}"
        )


@app.post("/api/clear", tags=["Data Gateway"])
def clear_uploaded_dataset(
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
) -> Dict[str, str]:
    """Clears user-uploaded dataset, returning gateway to baseline mock provider."""
    user_id = current_user.id if current_user else None
    user_gateway_manager.clear_user_dataset(user_id)
    if current_user:
        from src.v4.models import Dataset
        db.query(Dataset).filter(Dataset.user_id == current_user.id, Dataset.is_active == True).update({"is_active": False})
        db.commit()
    return {"message": "Dynamic dataset cleared. System returned to project baseline mock mode."}


@app.get("/api/context", tags=["Data Gateway"], response_model=DatasetContext)
def get_dataset_context(current_user: Optional[User] = Depends(get_optional_current_user)):
    """Returns metadata for the currently active data source."""
    user_id = current_user.id if current_user else None
    return user_gateway_manager.get_context(user_id)


@app.get("/api/analysis", tags=["Analytics"], response_model=AnalysisResponse)
def get_analysis_data(current_user: Optional[User] = Depends(get_optional_current_user)):
    """Returns analytical series, KPIs, and summaries for the active data source."""
    try:
        user_id = current_user.id if current_user else None
        return user_gateway_manager.get_analysis(user_id)
    except Exception as e:
        logger.error(f"Error fetching analysis payload: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/model/info", tags=["Machine Learning"], response_model=ModelInfoResponse)
def get_model_information(current_user: Optional[User] = Depends(get_optional_current_user)):
    """Returns candidate comparison, active model algorithm, and validation metrics."""
    try:
        user_id = current_user.id if current_user else None
        return user_gateway_manager.get_model_info(user_id)
    except Exception as e:
        logger.error(f"Error fetching model info: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/predict", tags=["Machine Learning"], response_model=PredictionResponse)
def predict_disease_cases(
    req: PredictionRequest,
    current_user: Optional[User] = Depends(get_optional_current_user),
    db: Session = Depends(get_db)
):
    """Executes model inference on user-supplied feature values."""
    try:
        user_id = current_user.id if current_user else None
        res = user_gateway_manager.predict(user_id, req)
        if current_user:
            try:
                active_ds = DatasetService.get_active_dataset(db, current_user.id)
                PredictionHistoryService.record_prediction(db, current_user.id, req, res, active_ds.id if active_ds else None)
            except Exception as hist_err:
                logger.warning(f"Failed to record prediction history: {hist_err}")
        return res
    except Exception as e:
        logger.error(f"Inference error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Inference failed: {str(e)}")
