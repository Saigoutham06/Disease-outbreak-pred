"""Dynamic data provider processing user-supplied CSV and Excel datasets."""

import threading
from typing import Any, BinaryIO, Dict, Optional, Union
import numpy as np
import pandas as pd
from src.data.loader import load_dataset, DataIngestionError
from src.data.schema import (
    COL_DATE,
    COL_LOCATION,
    COL_LATITUDE,
    COL_LONGITUDE,
    COL_TEMPERATURE,
    COL_RAINFALL,
    COL_HUMIDITY,
    COL_DISEASE_CASES,
    detect_and_map_columns,
    standardize_dataframe
)
from src.data.profiler import profile_dataset
from src.preprocessing.cleaner import clean_and_preprocess_data
from src.features.builder import build_features
from src.features.selector import prepare_dataset_splits
from src.models.trainer import train_and_evaluate_models, TrainedModelPackage
from src.inference.predictor import Predictor
from src.gateway.contracts import (
    SourceType,
    DatasetContext,
    AnalysisResponse,
    OverviewKPIs,
    TimeSeriesPoint,
    LocationSummary,
    EnvironmentalCorrelation,
    PredictionRequest,
    PredictionResponse,
    ModelInfoResponse
)


from src.adaptation.pipeline import DatasetAdaptationPipeline


class DynamicProvider:
    """
    Dynamic provider that adapts, ingests, cleans, analyzes, and trains models on user-uploaded datasets.
    """
    def __init__(self, file_content: Union[bytes, BinaryIO], filename: str):
        self.filename = filename
        self._raw_df: Optional[pd.DataFrame] = None
        self._clean_df: Optional[pd.DataFrame] = None
        self._model_package: Optional[TrainedModelPackage] = None
        self._predictor: Optional[Predictor] = None
        self._context: Optional[DatasetContext] = None
        self._analysis: Optional[AnalysisResponse] = None
        self._analysis_lock = threading.Lock()
        self._process(file_content, filename)

    def _process(self, file_content: Union[bytes, BinaryIO], filename: str) -> None:
        raw_df, meta = load_dataset(file_content, filename=filename)
        self._raw_df = raw_df

        # V2 Dynamic Adaptation
        adapter = DatasetAdaptationPipeline()
        adaptation_res = adapter.adapt(raw_df, filename=filename)

        if not adaptation_res.is_compatible:
            error_msgs = "; ".join(adaptation_res.compatibility.diagnostic_messages)
            raise DataIngestionError(f"Dataset adaptation compatibility check failed: {error_msgs}")

        clean_df, clean_meta = clean_and_preprocess_data(adaptation_res.canonical_df)
        self._clean_df = clean_df

        if len(clean_df) < 5:
            raise DataIngestionError(f"Dataset has only {len(clean_df)} valid records after cleaning. Minimum 5 required for analysis.")

        profile = profile_dataset(adaptation_res.canonical_df)

        self._context = DatasetContext(
            source_type=SourceType.USER_UPLOAD,
            source_label=f"User Dataset ({filename})",
            dataset_name=filename,
            row_count=profile.total_rows,
            column_count=profile.total_columns,
            date_range=profile.date_range,
            location_count=profile.locations_count,
            locations_list=profile.locations_list,
            missingness_summary={k: v["missing_pct"] for k, v in profile.column_summaries.items()},
            data_quality_status=profile.data_quality_status,
            quality_notes=profile.quality_notes,
            fallback_used=False,
            adaptation_lineage=adaptation_res.lineage.to_dict(),
            compatibility_status=adaptation_res.compatibility.status.value
        )

        # Train models on uploaded dataset
        feat_df, artifacts = build_features(self._clean_df)
        test_size = 0.2 if len(clean_df) >= 20 else 0.1
        splits = prepare_dataset_splits(feat_df, artifacts, test_size=test_size)
        self._model_package = train_and_evaluate_models(splits, artifacts)
        self._predictor = Predictor(self._model_package)

        # Analysis payload is lazily aggregated in get_analysis() to keep upload critical path fast

    def _build_analysis_payload(self, df: pd.DataFrame, context: DatasetContext) -> AnalysisResponse:
        total_cases = int(df[COL_DISEASE_CASES].sum())
        avg_cases = round(float(df[COL_DISEASE_CASES].mean()), 1)
        max_cases = int(df[COL_DISEASE_CASES].max())

        peak_row = df.loc[df[COL_DISEASE_CASES].idxmax()] if not df.empty else None
        peak_date = str(peak_row[COL_DATE])[:10] if peak_row is not None and COL_DATE in peak_row else None
        peak_loc = str(peak_row[COL_LOCATION]) if peak_row is not None and COL_LOCATION in peak_row else None

        avg_temp = round(float(df[COL_TEMPERATURE].mean()), 1) if COL_TEMPERATURE in df else 0.0
        avg_rain = round(float(df[COL_RAINFALL].mean()), 1) if COL_RAINFALL in df else 0.0
        avg_hum = round(float(df[COL_HUMIDITY].mean()), 1) if COL_HUMIDITY in df else 0.0

        days_span = 0
        if COL_DATE in df and pd.api.types.is_datetime64_any_dtype(df[COL_DATE]):
            days_span = int((df[COL_DATE].max() - df[COL_DATE].min()).days)

        kpis = OverviewKPIs(
            total_cases=total_cases,
            average_cases=avg_cases,
            max_cases_single_day=max_cases,
            peak_date=peak_date,
            peak_location=peak_loc,
            average_temperature=avg_temp,
            average_rainfall=avg_rain,
            average_humidity=avg_hum,
            locations_count=int(df[COL_LOCATION].nunique()) if COL_LOCATION in df else 0,
            time_span_days=days_span
        )

        # Time series
        time_series = []
        if COL_DATE in df:
            ts_agg = df.groupby(COL_DATE, as_index=False).agg({
                COL_DISEASE_CASES: "sum",
                COL_TEMPERATURE: "mean" if COL_TEMPERATURE in df else "first",
                COL_RAINFALL: "mean" if COL_RAINFALL in df else "first",
                COL_HUMIDITY: "mean" if COL_HUMIDITY in df else "first"
            }).sort_values(by=COL_DATE)

            for _, row in ts_agg.iterrows():
                dt_str = row[COL_DATE].strftime("%Y-%m-%d") if hasattr(row[COL_DATE], "strftime") else str(row[COL_DATE])[:10]
                time_series.append(TimeSeriesPoint(
                    date=dt_str,
                    cases=round(float(row[COL_DISEASE_CASES]), 1),
                    temperature=round(float(row[COL_TEMPERATURE]), 1) if COL_TEMPERATURE in row else None,
                    rainfall=round(float(row[COL_RAINFALL]), 1) if COL_RAINFALL in row else None,
                    humidity=round(float(row[COL_HUMIDITY]), 1) if COL_HUMIDITY in row else None
                ))

        # Location summaries
        loc_summaries = []
        if COL_LOCATION in df:
            for loc, grp in df.groupby(COL_LOCATION):
                lat = float(grp[COL_LATITUDE].iloc[0]) if COL_LATITUDE in grp and grp[COL_LATITUDE].notna().any() else None
                lon = float(grp[COL_LONGITUDE].iloc[0]) if COL_LONGITUDE in grp and grp[COL_LONGITUDE].notna().any() else None
                loc_summaries.append(LocationSummary(
                    location=str(loc),
                    total_cases=int(grp[COL_DISEASE_CASES].sum()),
                    average_cases=round(float(grp[COL_DISEASE_CASES].mean()), 1),
                    peak_cases=int(grp[COL_DISEASE_CASES].max()),
                    latitude=lat,
                    longitude=lon
                ))
            loc_summaries.sort(key=lambda x: x.total_cases, reverse=True)

        # Environmental correlations
        corrs = []
        cases_std = float(df[COL_DISEASE_CASES].std()) if len(df) > 1 else 0.0
        for env_col in [COL_TEMPERATURE, COL_RAINFALL, COL_HUMIDITY]:
            if env_col in df:
                env_std = float(df[env_col].std()) if len(df) > 1 else 0.0
                if cases_std > 0 and env_std > 0:
                    c_val = float(df[COL_DISEASE_CASES].corr(df[env_col]))
                    if not np.isnan(c_val):
                        corrs.append(EnvironmentalCorrelation(
                            variable=env_col,
                            correlation_with_cases=round(c_val, 3)
                        ))
                else:
                    corrs.append(EnvironmentalCorrelation(
                        variable=env_col,
                        correlation_with_cases=0.0
                    ))

        return AnalysisResponse(
            context=context,
            kpis=kpis,
            time_series=time_series,
            location_summaries=loc_summaries,
            environmental_correlations=corrs
        )

    def get_context(self) -> DatasetContext:
        return self._context

    def get_analysis(self) -> AnalysisResponse:
        if self._analysis is None:
            with self._analysis_lock:
                if self._analysis is None and self._clean_df is not None and self._context is not None:
                    self._analysis = self._build_analysis_payload(self._clean_df, self._context)
        return self._analysis

    def get_model_info(self) -> ModelInfoResponse:
        pkg = self._model_package
        return ModelInfoResponse(
            model_id=pkg.model_id,
            task=pkg.task,
            best_algorithm=pkg.best_algorithm,
            trained_at=pkg.trained_at,
            source_type=SourceType.USER_UPLOAD,
            test_metrics=pkg.test_metrics,
            candidate_comparisons=pkg.candidate_comparisons,
            feature_importances=pkg.feature_importances,
            risk_thresholds=pkg.risk_thresholds
        )

    def predict(self, req: PredictionRequest) -> PredictionResponse:
        raw_pred = self._predictor.predict(req.model_dump())
        return PredictionResponse(
            predicted_cases=raw_pred.predicted_cases,
            risk_category=raw_pred.risk_category,
            model_name=raw_pred.model_name,
            model_id=raw_pred.model_id,
            trained_at=raw_pred.trained_at,
            source_type=SourceType.USER_UPLOAD,
            fallback_used=False,
            evaluation_metrics=raw_pred.evaluation_metrics,
            risk_thresholds=raw_pred.risk_thresholds,
            disclaimer=raw_pred.disclaimer
        )
