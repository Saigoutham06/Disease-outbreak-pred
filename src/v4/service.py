"""Application services for user management, dataset ownership, disk persistence, and prediction history."""

import hashlib
import json
import logging
import os
from pathlib import Path
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from src.v4.models import User, Dataset, DatasetStatus, ProcessingRun, PredictionRun
from src.v4.security import hash_password, verify_password
from src.gateway.contracts import DatasetContext, PredictionRequest, PredictionResponse

logger = logging.getLogger("smop.v4.service")

# Data uploads directory for raw byte persistence
DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)


class UserService:
    @staticmethod
    def register(db: Session, email: str, password: str, full_name: Optional[str] = None) -> User:
        try:
            existing = db.query(User).filter(User.email == email.lower().strip()).first()
            if existing:
                raise ValueError(f"User with email '{email}' is already registered.")

            user = User(
                email=email.lower().strip(),
                password_hash=hash_password(password),
                full_name=full_name
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            logger.info(f"Registered new user id={user.id} email='{user.email}'")
            return user
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def authenticate(db: Session, email: str, password: str) -> Optional[User]:
        user = db.query(User).filter(User.email == email.lower().strip()).first()
        if not user:
            return None
        if not verify_password(password, user.password_hash):
            return None
        return user

    @staticmethod
    def get_by_id(db: Session, user_id: int) -> Optional[User]:
        return db.query(User).filter(User.id == user_id).first()


class DatasetService:
    @staticmethod
    def _get_user_upload_dir(user_id: int) -> Path:
        user_dir = (UPLOADS_DIR / str(user_id)).resolve()
        user_dir.mkdir(parents=True, exist_ok=True)
        return user_dir

    @classmethod
    def record_upload(
        cls,
        db: Session,
        user_id: int,
        filename: str,
        file_bytes: bytes,
        context: DatasetContext
    ) -> Dataset:
        try:
            # Compute sha256
            sha256 = hashlib.sha256(file_bytes).hexdigest()
            file_type = "xlsx" if filename.endswith((".xlsx", ".xls")) else "csv"

            # Deactivate any prior active datasets for this user
            db.query(Dataset).filter(
                Dataset.user_id == user_id,
                Dataset.is_active == True
            ).update({"is_active": False})

            dataset = Dataset(
                user_id=user_id,
                filename=filename,
                file_type=file_type,
                file_size=len(file_bytes),
                file_hash=sha256,
                status=DatasetStatus.READY,
                is_active=True,
                row_count=context.row_count,
                column_count=context.column_count
            )
            db.add(dataset)
            db.flush()

            # Persist raw bytes to disk safely
            user_dir = cls._get_user_upload_dir(user_id)
            storage_path = (user_dir / f"{dataset.id}.bin").resolve()
            if not storage_path.is_relative_to(user_dir):
                raise ValueError("Invalid dataset storage path: Path traversal detected.")

            with open(storage_path, "wb") as f:
                f.write(file_bytes)

            dataset.storage_path = str(storage_path)

            # Record processing run
            run = ProcessingRun(
                dataset_id=dataset.id,
                user_id=user_id,
                status=DatasetStatus.READY,
                stage="COMPLETED",
                progress_pct=100,
                details=json.dumps({
                    "dataset_name": context.dataset_name,
                    "compatibility_status": context.compatibility_status,
                    "data_quality_status": context.data_quality_status,
                    "row_count": context.row_count,
                    "locations_count": context.location_count
                })
            )
            db.add(run)
            db.commit()
            db.refresh(dataset)
            logger.info(f"User {user_id}: Recorded dataset '{filename}' (id={dataset.id}) to disk at {storage_path}.")
            return dataset
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def list_datasets(db: Session, user_id: int) -> List[Dataset]:
        return db.query(Dataset).filter(Dataset.user_id == user_id).order_by(Dataset.uploaded_at.desc()).all()

    @staticmethod
    def get_active_dataset(db: Session, user_id: int) -> Optional[Dataset]:
        return db.query(Dataset).filter(Dataset.user_id == user_id, Dataset.is_active == True).first()

    @classmethod
    def activate_dataset(cls, db: Session, user_id: int, dataset_id: str) -> Tuple[Dataset, DatasetContext]:
        """
        Reactivates an existing dataset from disk for the authenticated user,
        verifying SHA-256 integrity and establishing an active DynamicProvider.
        """
        try:
            dataset = db.query(Dataset).filter(
                Dataset.id == dataset_id,
                Dataset.user_id == user_id
            ).first()
            if not dataset:
                raise ValueError("Dataset not found or access denied.")

            if not dataset.storage_path or not os.path.exists(dataset.storage_path):
                raise ValueError(f"Dataset asset file is missing from disk storage.")

            # Read bytes from disk
            with open(dataset.storage_path, "rb") as f:
                file_bytes = f.read()

            # Verify SHA-256 integrity
            computed_hash = hashlib.sha256(file_bytes).hexdigest()
            if computed_hash != dataset.file_hash:
                raise ValueError("Dataset integrity check failed: file corrupted on disk.")

            # Deactivate any currently active datasets
            db.query(Dataset).filter(
                Dataset.user_id == user_id,
                Dataset.is_active == True
            ).update({"is_active": False})

            dataset.is_active = True
            db.commit()
            db.refresh(dataset)

            # Re-activate dynamic provider in memory
            from src.v4.user_resolver import user_gateway_manager
            context = user_gateway_manager.set_user_dataset(user_id, file_bytes, dataset.filename)
            logger.info(f"User {user_id}: Reactivated dataset '{dataset.filename}' (id={dataset.id}).")
            return dataset, context
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def delete_dataset(db: Session, user_id: int, dataset_id: str) -> bool:
        try:
            dataset = db.query(Dataset).filter(Dataset.id == dataset_id, Dataset.user_id == user_id).first()
            if not dataset:
                return False

            # Delete physical file from disk if present
            if dataset.storage_path and os.path.exists(dataset.storage_path):
                try:
                    os.remove(dataset.storage_path)
                    logger.info(f"User {user_id}: Removed dataset file from disk: {dataset.storage_path}")
                except OSError as err:
                    logger.warning(f"Could not remove disk file {dataset.storage_path}: {err}")

            db.delete(dataset)
            db.commit()
            return True
        except Exception:
            db.rollback()
            raise


class PredictionHistoryService:
    @staticmethod
    def record_prediction(
        db: Session,
        user_id: int,
        req: PredictionRequest,
        res: PredictionResponse,
        dataset_id: Optional[str] = None
    ) -> PredictionRun:
        try:
            run = PredictionRun(
                user_id=user_id,
                dataset_id=dataset_id,
                model_id=res.model_id,
                location=req.location,
                temperature=req.temperature,
                rainfall=req.rainfall,
                humidity=req.humidity,
                previous_cases=req.previous_cases,
                predicted_cases=res.predicted_cases,
                risk_category=res.risk_category
            )
            db.add(run)
            db.commit()
            db.refresh(run)
            return run
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def list_history(db: Session, user_id: int, limit: int = 50) -> List[PredictionRun]:
        return (
            db.query(PredictionRun)
            .filter(PredictionRun.user_id == user_id)
            .order_by(PredictionRun.created_at.desc())
            .limit(limit)
            .all()
        )
