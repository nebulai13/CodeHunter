"""UI module for CodeHunter."""

from .display import (
    console,
    print_banner,
    print_welcome,
    print_error,
    print_success,
    print_info,
    print_warning,
    print_search_results,
    print_code_snippet,
    print_language_list,
    print_help,
    print_settings,
    print_context,
    prompt_language_selection,
    clear_screen,
    SearchResult,
)
from .clipboard import copy_to_clipboard, copy_snippet

__all__ = [
    "console",
    "print_banner",
    "print_welcome",
    "print_error",
    "print_success",
    "print_info",
    "print_warning",
    "print_search_results",
    "print_code_snippet",
    "print_language_list",
    "print_help",
    "print_settings",
    "print_context",
    "prompt_language_selection",
    "clear_screen",
    "copy_to_clipboard",
    "copy_snippet",
    "SearchResult",
]
