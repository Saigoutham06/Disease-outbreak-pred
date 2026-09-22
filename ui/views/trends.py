"""Legacy alias module: re-exports render_analytics_view as render_trends_view."""

from ui.views.analytics import render_analytics_view as render_trends_view

__all__ = ["render_trends_view"]
