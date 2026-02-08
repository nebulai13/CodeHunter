"""Clipboard operations for CodeHunter."""

import pyperclip
from .display import print_success, print_error


def copy_to_clipboard(text: str) -> bool:
    """Copy text to system clipboard."""
    try:
        pyperclip.copy(text)
        return True
    except Exception as e:
        print_error(f"Failed to copy to clipboard: {e}")
        return False


def copy_snippet(code: str, snippet_num: int) -> bool:
    """Copy a code snippet to clipboard with feedback."""
    if copy_to_clipboard(code):
        print_success(f"Snippet #{snippet_num} copied to clipboard")
        return True
    return False
