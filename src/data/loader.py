"""Dataset loader supporting CSV, XLS, and XLSX formats."""

import io
from pathlib import Path
from typing import BinaryIO, Dict, Tuple, Union
import pandas as pd


SUPPORTED_EXTENSIONS = {".csv", ".xls", ".xlsx"}
MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB limit for security and memory safety


class DataIngestionError(Exception):
    """Raised when dataset loading or parsing fails."""
    pass


def load_dataset(
    source: Union[str, Path, BinaryIO, bytes],
    filename: str = "dataset.csv"
) -> Tuple[pd.DataFrame, Dict[str, str]]:
    """
    Loads a tabular dataset from a file path, binary stream, or raw bytes.
    Returns:
        Tuple of (pd.DataFrame, metadata_dict)
    """
    ext = Path(filename).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise DataIngestionError(
            f"Unsupported file format '{ext}'. Supported formats: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )

    try:
        if isinstance(source, (str, Path)):
            path = Path(source)
            if not path.exists():
                raise DataIngestionError(f"Dataset file not found at: {path}")
            if path.stat().st_size > MAX_FILE_SIZE_BYTES:
                raise DataIngestionError(f"File size exceeds maximum permitted limit of {MAX_FILE_SIZE_BYTES // (1024*1024)}MB")
            
            if ext == ".csv":
                try:
                    df = pd.read_csv(path, encoding="utf-8")
                except UnicodeDecodeError:
                    df = pd.read_csv(path, encoding="latin1")
            else:
                df = pd.read_excel(path)
        
        elif isinstance(source, bytes):
            if len(source) > MAX_FILE_SIZE_BYTES:
                raise DataIngestionError(f"File size exceeds maximum permitted limit of {MAX_FILE_SIZE_BYTES // (1024*1024)}MB")
            buffer = io.BytesIO(source)
            if ext == ".csv":
                try:
                    df = pd.read_csv(buffer, encoding="utf-8")
                except UnicodeDecodeError:
                    buffer.seek(0)
                    df = pd.read_csv(buffer, encoding="latin1")
            else:
                df = pd.read_excel(buffer)
                
        elif hasattr(source, "read"):
            content = source.read()
            if isinstance(content, str):
                content = content.encode("utf-8")
            if len(content) > MAX_FILE_SIZE_BYTES:
                raise DataIngestionError(f"File size exceeds maximum permitted limit of {MAX_FILE_SIZE_BYTES // (1024*1024)}MB")
            buffer = io.BytesIO(content)
            if ext == ".csv":
                try:
                    df = pd.read_csv(buffer, encoding="utf-8")
                except UnicodeDecodeError:
                    buffer.seek(0)
                    df = pd.read_csv(buffer, encoding="latin1")
            else:
                df = pd.read_excel(buffer)
        else:
            raise DataIngestionError(f"Invalid source type: {type(source)}")

    except Exception as e:
        if isinstance(e, DataIngestionError):
            raise e
        raise DataIngestionError(f"Failed to parse file '{filename}': {str(e)}") from e

    if df.empty:
        raise DataIngestionError(f"The loaded file '{filename}' contains no rows.")

    metadata = {
        "filename": filename,
        "format": ext.lstrip("."),
        "raw_rows": str(len(df)),
        "raw_columns": str(len(df.columns))
    }

    return df, metadata
