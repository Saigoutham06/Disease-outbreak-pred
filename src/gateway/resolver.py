"""Runtime data provider resolver implementing the dynamic-first routing policy."""

import logging
from typing import Any, BinaryIO, Optional, Union
from src.gateway.contracts import (
    SourceType,
    DatasetContext,
    AnalysisResponse,
    PredictionRequest,
    PredictionResponse,
    ModelInfoResponse
)
from src.gateway.mock_provider import MockProvider
from src.gateway.dynamic_provider import DynamicProvider


logger = logging.getLogger("smop.gateway")


class GatewayResolver:
    """
    Central runtime data gateway router.
    Resolves between DynamicProvider (user data) and MockProvider (baseline / fallback)
    according to strict architectural rules:
    - User upload present and valid -> DynamicProvider (source_type = user_upload)
    - No user upload -> MockProvider (source_type = mock_fallback, fallback_used = False)
    - Dynamic failure -> MockProvider with explicit fallback state (source_type = mock_fallback, fallback_used = True)
    - Dynamic success -> NEVER fall back to mock data.
    """
    def __init__(self):
        self._mock_provider: Optional[MockProvider] = None
        self._dynamic_provider: Optional[DynamicProvider] = None
        self._fallback_active: bool = False
        self._fallback_reason: Optional[str] = None

    def _get_mock_provider(self) -> MockProvider:
        if self._mock_provider is None:
            self._mock_provider = MockProvider()
        return self._mock_provider

    def set_dynamic_dataset(self, file_content: Union[bytes, BinaryIO], filename: str) -> DatasetContext:
        """
        Ingests user dataset and establishes DynamicProvider as the active provider.
        If processing fails, records the failure and raises exception for caller handling.
        """
        try:
            self._dynamic_provider = DynamicProvider(file_content, filename)
            self._fallback_active = False
            self._fallback_reason = None
            logger.info(f"Successfully activated dynamic provider for '{filename}'.")
            return self._dynamic_provider.get_context()
        except Exception as e:
            logger.error(f"Failed to activate dynamic provider for '{filename}': {str(e)}")
            self._fallback_active = True
            self._fallback_reason = str(e)
            raise e

    def clear_dynamic_dataset(self) -> None:
        """Clears user upload, returning system to baseline mock provider."""
        self._dynamic_provider = None
        self._fallback_active = False
        self._fallback_reason = None
        logger.info("Cleared dynamic provider. Active source reset to baseline mock.")

    @property
    def active_source_type(self) -> SourceType:
        if self._dynamic_provider is not None:
            return SourceType.USER_UPLOAD
        return SourceType.MOCK_FALLBACK

    def get_context(self) -> DatasetContext:
        if self._dynamic_provider is not None:
            return self._dynamic_provider.get_context()
        
        ctx = self._get_mock_provider().get_context()
        if self._fallback_active:
            # Expose that this is a degraded fallback mode due to dynamic failure
            ctx_dict = ctx.model_dump()
            ctx_dict["fallback_used"] = True
            ctx_dict["fallback_reason"] = self._fallback_reason
            ctx_dict["source_label"] = "Fallback Mock Mode (Dynamic processing failed)"
            return DatasetContext(**ctx_dict)
        return ctx

    def get_analysis(self) -> AnalysisResponse:
        if self._dynamic_provider is not None:
            return self._dynamic_provider.get_analysis()
        
        resp = self._get_mock_provider().get_analysis()
        if self._fallback_active:
            resp_dict = resp.model_dump()
            resp_dict["context"]["fallback_used"] = True
            resp_dict["context"]["fallback_reason"] = self._fallback_reason
            resp_dict["context"]["source_label"] = "Fallback Mock Mode (Dynamic processing failed)"
            return AnalysisResponse(**resp_dict)
        return resp

    def get_model_info(self) -> ModelInfoResponse:
        if self._dynamic_provider is not None:
            return self._dynamic_provider.get_model_info()
        return self._get_mock_provider().get_model_info()

    def predict(self, req: PredictionRequest) -> PredictionResponse:
        if self._dynamic_provider is not None:
            return self._dynamic_provider.predict(req)
        
        pred = self._get_mock_provider().predict(req)
        if self._fallback_active:
            pred_dict = pred.model_dump()
            pred_dict["fallback_used"] = True
            return PredictionResponse(**pred_dict)
        return pred


# Global singleton instance for runtime state within the server process
gateway_router = GatewayResolver()
