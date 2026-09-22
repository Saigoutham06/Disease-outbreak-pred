"""FastAPI Gateway Application."""

import logging
from typing import Dict, Any
from fastapi import FastAPI, File, UploadFile, HTTPException, status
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


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("smop.api")

app = FastAPI(
    title="Smart Disease Outbreak Prediction & Monitoring System API Gateway",
    description="Dynamic data ingestion, analytical payload gateway, and model inference server.",
    version="1.0.0"
)

# Enable CORS for local Streamlit integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", tags=["System"])
def health_check() -> Dict[str, str]:
    return {"status": "ok", "service": "smop-api-gateway"}


@app.post("/api/upload", tags=["Data Gateway"], response_model=DatasetContext)
async def upload_dataset(file: UploadFile = File(...)):
    """
    Receives user-provided CSV or Excel dataset, validates schema,
    trains model on the uploaded data, and establishes DynamicProvider as the active source.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided in upload.")
    
    try:
        content = await file.read()
        context = gateway_router.set_dynamic_dataset(content, filename=file.filename)
        return context
    except DataIngestionError as e:
        logger.warning(f"Upload validation failed for {file.filename}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Data ingestion rejected: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Internal error processing dataset {file.filename}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process dataset: {str(e)}"
        )


@app.post("/api/clear", tags=["Data Gateway"])
def clear_uploaded_dataset() -> Dict[str, str]:
    """Clears user-uploaded dataset, returning gateway to baseline mock provider."""
    gateway_router.clear_dynamic_dataset()
    return {"message": "Dynamic dataset cleared. System returned to project baseline mock mode."}


@app.get("/api/context", tags=["Data Gateway"], response_model=DatasetContext)
def get_dataset_context():
    """Returns metadata for the currently active data source."""
    return gateway_router.get_context()


@app.get("/api/analysis", tags=["Analytics"], response_model=AnalysisResponse)
def get_analysis_data():
    """Returns analytical series, KPIs, and summaries for the active data source."""
    try:
        return gateway_router.get_analysis()
    except Exception as e:
        logger.error(f"Error fetching analysis payload: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/model/info", tags=["Machine Learning"], response_model=ModelInfoResponse)
def get_model_information():
    """Returns candidate comparison, active model algorithm, and validation metrics."""
    try:
        return gateway_router.get_model_info()
    except Exception as e:
        logger.error(f"Error fetching model info: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/predict", tags=["Machine Learning"], response_model=PredictionResponse)
def predict_disease_cases(req: PredictionRequest):
    """Executes model inference on user-supplied feature values."""
    try:
        return gateway_router.predict(req)
    except Exception as e:
        logger.error(f"Inference error: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Inference failed: {str(e)}")
