"""Unified Ingestion Pipeline and Asynchronous Background Worker Queue for SMOP V5."""

import logging
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, Optional, Tuple
from sqlalchemy.orm import Session
from src.v4.database import SessionLocal
from src.v4.models import ProcessingRun, DatasetStatus
from src.v4.service import DatasetService
from src.v4.user_resolver import user_gateway_manager
from src.gateway.contracts import DatasetContext

logger = logging.getLogger("smop.v5.ingestion")

# Bounded worker threadpool for district workstations
_ingestion_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="smop-ingest")


class UnifiedIngestionService:
    """
    Guarantees single-source-of-truth ingestion logic shared identically
    across synchronous fast-path execution and asynchronous background worker queues.
    """

    @staticmethod
    def process_and_activate(
        user_id: Optional[int],
        file_bytes: bytes,
        filename: str,
        run_id: Optional[int] = None
    ) -> DatasetContext:
        """
        Executes V3 understanding, V2 adaptation, and V1 training.
        Updates processing run progress in SQLite if run_id is supplied.
        """
        start_time = time.perf_counter()
        db: Optional[Session] = None
        if run_id is not None or user_id is not None:
            db = SessionLocal()

        try:
            if db and run_id:
                run = db.query(ProcessingRun).filter(ProcessingRun.id == run_id).first()
                if run:
                    run.status = DatasetStatus.UNDERSTANDING
                    run.stage = "UNDERSTANDING"
                    run.progress_pct = 25
                    db.commit()

            # Execute adaptation and model competition in UserGatewayManager
            context = user_gateway_manager.set_user_dataset(user_id, file_bytes, filename)

            if db and run_id:
                run = db.query(ProcessingRun).filter(ProcessingRun.id == run_id).first()
                if run:
                    run.status = DatasetStatus.ADAPTING
                    run.stage = "ADAPTING"
                    run.progress_pct = 65
                    db.commit()

            # Persist dataset record to disk and SQLite if user is authenticated
            if user_id is not None and db:
                if run_id is None:
                    try:
                        DatasetService.record_upload(db, user_id, filename, file_bytes, context)
                    except Exception as db_err:
                        logger.warning(f"Failed to record dataset ownership in DB for user {user_id}: {db_err}")
                else:
                    DatasetService.record_upload(db, user_id, filename, file_bytes, context)

            if db and run_id:
                run = db.query(ProcessingRun).filter(ProcessingRun.id == run_id).first()
                if run:
                    duration_ms = int((time.perf_counter() - start_time) * 1000)
                    run.status = DatasetStatus.READY
                    run.stage = "COMPLETED"
                    run.progress_pct = 100
                    run.details = f"Ingestion completed in {duration_ms} ms."
                    db.commit()

            logger.info(f"UnifiedIngestion: Processed '{filename}' for user {user_id} in {time.perf_counter() - start_time:.3f}s.")
            return context

        except Exception as e:
            logger.error(f"UnifiedIngestion: Failed for '{filename}': {str(e)}")
            if db and run_id:
                try:
                    run = db.query(ProcessingRun).filter(ProcessingRun.id == run_id).first()
                    if run:
                        run.status = DatasetStatus.FAILED
                        run.stage = "FAILED"
                        run.error_message = str(e)
                        db.commit()
                except Exception as db_e:
                    logger.warning(f"Could not record task failure in DB: {db_e}")
            raise e
        finally:
            if db:
                db.close()

    @classmethod
    def submit_async_ingestion(
        cls,
        user_id: int,
        file_bytes: bytes,
        filename: str,
        run_id: int
    ) -> None:
        """Submits an asynchronous ingestion task to the bounded threadpool."""
        _ingestion_executor.submit(
            cls.process_and_activate,
            user_id,
            file_bytes,
            filename,
            run_id
        )
        logger.info(f"Submitted async ingestion task {run_id} for user {user_id}.")

    @staticmethod
    def get_task_status(task_id: int) -> Optional[Dict[str, Any]]:
        with SessionLocal() as db:
            run = db.query(ProcessingRun).filter(ProcessingRun.id == task_id).first()
            if not run:
                return None
            return {
                "task_id": run.id,
                "dataset_id": run.dataset_id,
                "user_id": run.user_id,
                "status": run.status,
                "stage": run.stage or "QUEUED",
                "progress_pct": run.progress_pct,
                "details": run.details,
                "error_message": run.error_message,
                "created_at": run.created_at.isoformat() if run.created_at else None
            }
