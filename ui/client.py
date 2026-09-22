"""Client adapter to interact with the Dynamic Gateway."""

from typing import Any, BinaryIO, Dict, Union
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


class GatewayClient:
    """
    Gateway client for presentation layer.
    Directly invokes GatewayResolver contracts in-process for speed, stability,
    and single-command execution (`streamlit run app.py`).
    """
    def __init__(self):
        self.router = gateway_router

    def upload_dataset(self, file_content: Union[bytes, BinaryIO], filename: str) -> DatasetContext:
        return self.router.set_dynamic_dataset(file_content, filename=filename)

    def clear_dataset(self) -> None:
        self.router.clear_dynamic_dataset()

    def get_context(self) -> DatasetContext:
        return self.router.get_context()

    def get_analysis(self) -> AnalysisResponse:
        return self.router.get_analysis()

    def get_model_info(self) -> ModelInfoResponse:
        return self.router.get_model_info()

    def predict(self, request: PredictionRequest) -> PredictionResponse:
        return self.router.predict(request)


# Singleton UI gateway client
ui_client = GatewayClient()
