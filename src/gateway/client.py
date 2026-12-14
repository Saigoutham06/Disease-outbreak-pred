"""Client adapter to interact with the Dynamic Gateway via FastAPI HTTP or Direct In-Memory."""

import os
import io
import logging
from typing import Any, BinaryIO, Dict, Optional, Union
import requests
from src.gateway.contracts import (
    SourceType,
    DatasetContext,
    AnalysisResponse,
    PredictionRequest,
    PredictionResponse,
    ModelInfoResponse
)
from src.gateway.resolver import gateway_router


logger = logging.getLogger("smop.ui.client")


class ApiUnavailableError(Exception):
    """Raised when FastAPI backend is unreachable."""
    pass


class ApiContractError(Exception):
    """Raised when FastAPI returns non-2xx status with diagnostic details."""
    pass


class GatewayClient:
    """
    Gateway client for presentation layer.
    Supports three execution modes:
    1. 'http': Strictly consumes FastAPI endpoints at http://127.0.0.1:8000; raises ApiUnavailableError if offline.
    2. 'direct': Strictly consumes in-process GatewayResolver for zero-overhead execution.
    3. 'auto' (default): Probes HTTP endpoint; if unreachable, smoothly routes through in-process GatewayResolver.
    """
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = (base_url or os.getenv("SMOP_API_URL", "http://127.0.0.1:8000")).rstrip("/")
        self.mode = os.getenv("SMOP_CLIENT_MODE", "direct")
        self.router = gateway_router
        self._server_probe_online: Optional[bool] = None

    def set_mode(self, mode: str):
        if mode in ["auto", "http", "direct"]:
            if mode != self.mode:
                self._server_probe_online = None
            self.mode = mode

    def check_health(self) -> Dict[str, Any]:
        """Checks API health status."""
        if self.mode == "direct":
            self._server_probe_online = None
            return {"status": "ok", "service": "smop-in-process-gateway", "mode": "direct"}
        
        try:
            res = requests.get(f"{self.base_url}/api/health", timeout=1.0)
            if res.status_code == 200:
                self._server_probe_online = True
                data = res.json()
                data["mode"] = "http"
                return data
            raise ApiContractError(f"API returned status {res.status_code}")
        except (requests.ConnectionError, requests.Timeout) as e:
            self._server_probe_online = False
            if self.mode == "auto":
                return {"status": "ok", "service": "smop-in-process-gateway", "mode": "direct"}
            raise ApiUnavailableError(
                f"FastAPI Gateway is offline at {self.base_url}. "
                f"Please start the backend with: uvicorn api.app:app --host 127.0.0.1 --port 8000"
            ) from e

    def get_context(self) -> DatasetContext:
        """Retrieves active dataset metadata."""
        if self.mode == "direct" or (self.mode == "auto" and self._server_probe_online is False):
            return self.router.get_context()

        try:
            res = requests.get(f"{self.base_url}/api/context", timeout=2.0)
            if res.status_code == 200:
                return DatasetContext(**res.json())
            raise ApiContractError(f"Context fetch failed: {res.text}")
        except (requests.ConnectionError, requests.Timeout) as e:
            if self.mode == "auto":
                return self.router.get_context()
            raise ApiUnavailableError(
                f"Cannot connect to API gateway at {self.base_url}/api/context. Service is unreachable."
            ) from e

    def get_analysis(self) -> AnalysisResponse:
        """Retrieves analytical series and KPIs."""
        if self.mode == "direct" or (self.mode == "auto" and self._server_probe_online is False):
            return self.router.get_analysis()

        try:
            res = requests.get(f"{self.base_url}/api/analysis", timeout=4.0)
            if res.status_code == 200:
                return AnalysisResponse(**res.json())
            raise ApiContractError(f"Analysis fetch failed: {res.text}")
        except (requests.ConnectionError, requests.Timeout) as e:
            if self.mode == "auto":
                return self.router.get_analysis()
            raise ApiUnavailableError(
                f"Cannot connect to API gateway at {self.base_url}/api/analysis. Service is unreachable."
            ) from e

    def get_model_info(self) -> ModelInfoResponse:
        """Retrieves active model algorithm and validation metrics."""
        if self.mode == "direct" or (self.mode == "auto" and self._server_probe_online is False):
            return self.router.get_model_info()

        try:
            res = requests.get(f"{self.base_url}/api/model/info", timeout=2.0)
            if res.status_code == 200:
                return ModelInfoResponse(**res.json())
            raise ApiContractError(f"Model info fetch failed: {res.text}")
        except (requests.ConnectionError, requests.Timeout) as e:
            if self.mode == "auto":
                return self.router.get_model_info()
            raise ApiUnavailableError(
                f"Cannot connect to API gateway at {self.base_url}/api/model/info. Service is unreachable."
            ) from e

    def predict(self, req: PredictionRequest) -> PredictionResponse:
        """Submits prediction input to the model inference endpoint."""
        if self.mode == "direct" or (self.mode == "auto" and self._server_probe_online is False):
            return self.router.predict(req)

        try:
            res = requests.post(f"{self.base_url}/api/predict", json=req.model_dump(), timeout=4.0)
            if res.status_code == 200:
                return PredictionResponse(**res.json())
            detail = res.json().get("detail", res.text) if res.headers.get("content-type") == "application/json" else res.text
            raise ApiContractError(f"Prediction failed: {detail}")
        except (requests.ConnectionError, requests.Timeout) as e:
            if self.mode == "auto":
                return self.router.predict(req)
            raise ApiUnavailableError(
                f"Cannot connect to API gateway at {self.base_url}/api/predict. Service is unreachable."
            ) from e

    def upload_dataset(self, file_content: Union[bytes, BinaryIO], filename: str) -> DatasetContext:
        """Uploads dataset to the gateway."""
        if self.mode == "direct" or (self.mode == "auto" and self._server_probe_online is False):
            return self.router.set_dynamic_dataset(file_content, filename=filename)

        try:
            if isinstance(file_content, bytes):
                file_obj = io.BytesIO(file_content)
            else:
                file_obj = file_content
                file_obj.seek(0)
            
            files = {"file": (filename, file_obj, "application/octet-stream")}
            res = requests.post(f"{self.base_url}/api/upload", files=files, timeout=15.0)
            
            if res.status_code == 200:
                return DatasetContext(**res.json())
            
            error_msg = res.text
            try:
                err_json = res.json()
                error_msg = err_json.get("detail", res.text)
            except Exception:
                pass
            raise ApiContractError(f"Upload rejected: {error_msg}")
        except (requests.ConnectionError, requests.Timeout) as e:
            if self.mode == "auto":
                return self.router.set_dynamic_dataset(file_content, filename=filename)
            raise ApiUnavailableError(
                f"Cannot connect to API gateway at {self.base_url}/api/upload. Service is unreachable."
            ) from e

    def clear_dataset(self) -> Dict[str, str]:
        """Clears uploaded dataset, reverting to baseline mock data."""
        if self.mode == "direct":
            self.router.clear_dynamic_dataset()
            return {"message": "Dynamic dataset cleared."}

        try:
            res = requests.post(f"{self.base_url}/api/clear", timeout=2.0)
            if res.status_code == 200:
                return res.json()
            raise ApiContractError(f"Clear dataset failed: {res.text}")
        except (requests.ConnectionError, requests.Timeout) as e:
            if self.mode == "auto":
                self.router.clear_dynamic_dataset()
                return {"message": "Dynamic dataset cleared."}
            raise ApiUnavailableError(
                f"Cannot connect to API gateway at {self.base_url}/api/clear. Service is unreachable."
            ) from e


# Singleton UI gateway client
ui_client = GatewayClient()
