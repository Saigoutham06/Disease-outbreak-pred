"""Legacy alias module: re-exports render_dataset_lab_view as render_data_view."""

from ui.views.dataset_lab import render_dataset_lab_view as render_data_view

__all__ = ["render_data_view"]
