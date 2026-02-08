"""Context module for CodeHunter."""

from .detector import detect_build_system, get_project_context, count_source_files

__all__ = [
    "detect_build_system",
    "get_project_context",
    "count_source_files",
]
