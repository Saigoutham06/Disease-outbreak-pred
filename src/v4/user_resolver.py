"""User-scoped Gateway Provider Resolver providing multi-tenant isolation and LRU caching in SMOP V4/V5."""

import logging
import os
import threading
from collections import OrderedDict
from typing import Any, BinaryIO, Dict, Optional, Union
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
from src.gateway.resolver import gateway_router

logger = logging.getLogger("smop.v4.resolver")

MAX_ACTIVE_USER_PROVIDERS = int(os.getenv("SMOP_MAX_PROVIDERS", "20"))


class UserGatewayManager:
    """
    Manages isolated DynamicProvider instances per authenticated user,
    guaranteeing strict multi-tenant isolation, bounded LRU memory consumption,
    and automatic disk re-hydration.
    """
    def __init__(self, max_providers: int = MAX_ACTIVE_USER_PROVIDERS):
        self._user_providers: OrderedDict[int, Optional[DynamicProvider]] = OrderedDict()
        self._user_fallbacks: Dict[int, Dict[str, Any]] = {}
        self._lock = threading.Lock()
        self._shared_mock_provider: Optional[MockProvider] = None
        self._max_providers = max_providers

    def _get_mock_provider(self) -> MockProvider:
        if self._shared_mock_provider is None:
            self._shared_mock_provider = MockProvider()
        return self._shared_mock_provider

    def _rehydrate_from_disk(self, user_id: int) -> Optional[DynamicProvider]:
        """Attempts to re-hydrate an evicted user provider on cache-miss from active disk storage."""
        try:
            from src.v4.database import SessionLocal
            from src.v4.models import Dataset
            with SessionLocal() as db:
                active_ds = db.query(Dataset).filter(
                    Dataset.user_id == user_id,
                    Dataset.is_active == True
                ).first()
                if active_ds and active_ds.storage_path and os.path.exists(active_ds.storage_path):
                    with open(active_ds.storage_path, "rb") as f:
                        file_bytes = f.read()
                    logger.info(f"LRU Cache: Re-hydrating provider from disk for user {user_id} ('{active_ds.filename}').")
                    return DynamicProvider(file_bytes, filename=active_ds.filename)
        except Exception as e:
            logger.warning(f"Failed to re-hydrate provider from disk for user {user_id}: {e}")
        return None

    def set_user_dataset(
        self,
        user_id: Optional[int],
        file_content: Union[bytes, BinaryIO],
        filename: str
    ) -> DatasetContext:
        """
        Activates a dynamic dataset for a specific user.
        If user_id is None (guest/legacy), delegates to global gateway_router.
        """
        if user_id is None:
            return gateway_router.set_dynamic_dataset(file_content, filename=filename)

        try:
            provider = DynamicProvider(file_content, filename=filename)
            with self._lock:
                self._user_providers[user_id] = provider
                self._user_providers.move_to_end(user_id)
                self._user_fallbacks[user_id] = {"active": False, "reason": None}

                # LRU Eviction check
                while len(self._user_providers) > self._max_providers:
                    evicted_id, _ = self._user_providers.popitem(last=False)
                    logger.info(f"LRU Cache: Evicted provider for user {evicted_id} to bound RAM usage.")

            logger.info(f"User {user_id}: Activated dynamic provider for '{filename}'.")
            return provider.get_context()
        except Exception as e:
            logger.error(f"User {user_id}: Failed to activate dynamic provider for '{filename}': {str(e)}")
            with self._lock:
                self._user_fallbacks[user_id] = {"active": True, "reason": str(e)}
            raise e

    def clear_user_dataset(self, user_id: Optional[int]) -> None:
        """Clears active dataset for user, reverting their workspace to baseline mock."""
        if user_id is None:
            gateway_router.clear_dynamic_dataset()
            return

        with self._lock:
            if user_id in self._user_providers:
                del self._user_providers[user_id]
            self._user_fallbacks[user_id] = {"active": False, "reason": None}
        logger.info(f"User {user_id}: Cleared dynamic provider. Reset to baseline mock.")

    def clear_all(self) -> None:
        """Clears all user providers, fallbacks, and global dynamic dataset."""
        with self._lock:
            self._user_providers.clear()
            self._user_fallbacks.clear()
        gateway_router.clear_dynamic_dataset()

    def get_user_provider(self, user_id: Optional[int]) -> Optional[DynamicProvider]:
        if user_id is None:
            return gateway_router._dynamic_provider

        with self._lock:
            if user_id in self._user_providers and self._user_providers[user_id] is not None:
                self._user_providers.move_to_end(user_id)
                return self._user_providers[user_id]

        # On-demand re-hydration from disk on cache-miss
        rehydrated = self._rehydrate_from_disk(user_id)
        if rehydrated is not None:
            with self._lock:
                self._user_providers[user_id] = rehydrated
                self._user_providers.move_to_end(user_id)
                while len(self._user_providers) > self._max_providers:
                    evicted_id, _ = self._user_providers.popitem(last=False)
                    logger.info(f"LRU Cache: Evicted provider for user {evicted_id} after re-hydration.")
            return rehydrated

        return None

    def get_context(self, user_id: Optional[int]) -> DatasetContext:
        provider = self.get_user_provider(user_id)
        if provider is not None:
            return provider.get_context()

        ctx = self._get_mock_provider().get_context()
        if user_id is not None:
            fb = self._user_fallbacks.get(user_id, {})
            if fb.get("active"):
                ctx_dict = ctx.model_dump()
                ctx_dict["fallback_used"] = True
                ctx_dict["fallback_reason"] = fb.get("reason")
                ctx_dict["source_label"] = "Fallback Mock Mode (Dynamic processing failed)"
                return DatasetContext(**ctx_dict)
        elif gateway_router._fallback_active:
            return gateway_router.get_context()

        return ctx

    def get_analysis(self, user_id: Optional[int]) -> AnalysisResponse:
        provider = self.get_user_provider(user_id)
        if provider is not None:
            return provider.get_analysis()

        resp = self._get_mock_provider().get_analysis()
        if user_id is not None:
            fb = self._user_fallbacks.get(user_id, {})
            if fb.get("active"):
                resp_dict = resp.model_dump()
                resp_dict["context"]["fallback_used"] = True
                resp_dict["context"]["fallback_reason"] = fb.get("reason")
                resp_dict["context"]["source_label"] = "Fallback Mock Mode (Dynamic processing failed)"
                return AnalysisResponse(**resp_dict)
        elif gateway_router._fallback_active:
            return gateway_router.get_analysis()

        return resp

    def get_model_info(self, user_id: Optional[int]) -> ModelInfoResponse:
        provider = self.get_user_provider(user_id)
        if provider is not None:
            return provider.get_model_info()
        return self._get_mock_provider().get_model_info()

    def predict(self, user_id: Optional[int], req: PredictionRequest) -> PredictionResponse:
        provider = self.get_user_provider(user_id)
        if provider is not None:
            return provider.predict(req)
        return self._get_mock_provider().predict(req)


# Singleton V4/V5 user gateway manager
user_gateway_manager = UserGatewayManager()
