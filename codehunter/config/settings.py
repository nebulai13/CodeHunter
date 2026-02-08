"""Settings management for CodeHunter."""

import os
from pathlib import Path
from typing import Any, Optional
import yaml

DEFAULT_CONFIG = {
    "version": "1.0",
    "primary_language": None,  # Set during init
    "active_languages": [],
    "search": {
        "result_limit": 10,
        "sources": ["github", "stackoverflow"],
        "min_quality_score": 50,
    },
    "cache": {
        "enabled": True,
        "ttl_days": 7,
    },
    "ui": {
        "theme": "default",
        "show_line_numbers": True,
    },
    "api_keys": {
        "github": None,  # Optional: for higher rate limits
    }
}

SUPPORTED_LANGUAGES = {
    "java": {"name": "Java", "extensions": [".java"], "build_files": ["pom.xml", "build.gradle", "build.gradle.kts"]},
    "python": {"name": "Python", "extensions": [".py"], "build_files": ["requirements.txt", "pyproject.toml", "setup.py"]},
    "javascript": {"name": "JavaScript", "extensions": [".js", ".jsx"], "build_files": ["package.json"]},
    "typescript": {"name": "TypeScript", "extensions": [".ts", ".tsx"], "build_files": ["package.json", "tsconfig.json"]},
    "go": {"name": "Go", "extensions": [".go"], "build_files": ["go.mod"]},
    "rust": {"name": "Rust", "extensions": [".rs"], "build_files": ["Cargo.toml"]},
    "csharp": {"name": "C#", "extensions": [".cs"], "build_files": [".csproj", ".sln"]},
    "cpp": {"name": "C++", "extensions": [".cpp", ".hpp", ".cc", ".h"], "build_files": ["CMakeLists.txt", "Makefile"]},
    "php": {"name": "PHP", "extensions": [".php"], "build_files": ["composer.json"]},
    "ruby": {"name": "Ruby", "extensions": [".rb"], "build_files": ["Gemfile"]},
    "kotlin": {"name": "Kotlin", "extensions": [".kt", ".kts"], "build_files": ["build.gradle.kts"]},
    "swift": {"name": "Swift", "extensions": [".swift"], "build_files": ["Package.swift"]},
}


class Settings:
    """Manages CodeHunter configuration."""
    
    def __init__(self):
        self.config_dir = Path.home() / ".codehunter"
        self.config_file = self.config_dir / "config.yaml"
        self.cache_dir = self.config_dir / "cache"
        self.history_file = self.config_dir / "history.txt"
        self._config: dict = {}
        self._load()
    
    def _ensure_dirs(self):
        """Create config directories if they don't exist."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def _load(self):
        """Load config from file or create default."""
        self._ensure_dirs()
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                self._config = yaml.safe_load(f) or {}
            # Merge with defaults for any missing keys
            self._config = self._merge_defaults(DEFAULT_CONFIG, self._config)
        else:
            self._config = DEFAULT_CONFIG.copy()
    
    def _merge_defaults(self, defaults: dict, current: dict) -> dict:
        """Recursively merge defaults with current config."""
        result = defaults.copy()
        for key, value in current.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_defaults(result[key], value)
            else:
                result[key] = value
        return result
    
    def save(self):
        """Save config to file."""
        self._ensure_dirs()
        with open(self.config_file, 'w') as f:
            yaml.dump(self._config, f, default_flow_style=False)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a config value using dot notation (e.g., 'search.result_limit')."""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key: str, value: Any):
        """Set a config value using dot notation."""
        keys = key.split('.')
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self.save()
    
    @property
    def primary_language(self) -> Optional[str]:
        return self.get("primary_language")
    
    @primary_language.setter
    def primary_language(self, lang: str):
        if lang.lower() in SUPPORTED_LANGUAGES:
            self.set("primary_language", lang.lower())
            if lang.lower() not in self.active_languages:
                self.add_language(lang)
    
    @property
    def active_languages(self) -> list:
        return self.get("active_languages", [])
    
    def add_language(self, lang: str) -> bool:
        """Add a language to active languages."""
        lang = lang.lower()
        if lang in SUPPORTED_LANGUAGES:
            langs = self.active_languages
            if lang not in langs:
                langs.append(lang)
                self.set("active_languages", langs)
            return True
        return False
    
    def remove_language(self, lang: str) -> bool:
        """Remove a language from active languages."""
        lang = lang.lower()
        langs = self.active_languages
        if lang in langs:
            langs.remove(lang)
            self.set("active_languages", langs)
            if self.primary_language == lang and langs:
                self.set("primary_language", langs[0])
            return True
        return False
    
    @property
    def is_initialized(self) -> bool:
        """Check if CodeHunter has been initialized."""
        return self.primary_language is not None
    
    def reset(self):
        """Reset to default configuration."""
        self._config = DEFAULT_CONFIG.copy()
        self.save()


# Global settings instance
settings = Settings()
