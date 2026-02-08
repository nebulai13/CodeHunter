"""Project context detection for CodeHunter."""

import os
from pathlib import Path
from typing import Dict, List, Optional, Any
import json
import re

from ..config.settings import SUPPORTED_LANGUAGES


def detect_build_system(project_path: Path) -> Dict[str, Any]:
    """
    Detect the build system and project type from files.
    
    Returns:
        Dictionary with detected project information
    """
    context = {
        "build_system": None,
        "language": None,
        "frameworks": [],
        "dependencies": [],
        "project_type": None,
    }
    
    # Check for various build files
    checks = [
        ("pom.xml", "maven", "java"),
        ("build.gradle", "gradle", "java"),
        ("build.gradle.kts", "gradle", "kotlin"),
        ("package.json", "npm", "javascript"),
        ("tsconfig.json", "npm", "typescript"),
        ("requirements.txt", "pip", "python"),
        ("pyproject.toml", "poetry", "python"),
        ("setup.py", "setuptools", "python"),
        ("Cargo.toml", "cargo", "rust"),
        ("go.mod", "go", "go"),
        ("Gemfile", "bundler", "ruby"),
        ("composer.json", "composer", "php"),
        ("CMakeLists.txt", "cmake", "cpp"),
        ("Makefile", "make", None),
        (".csproj", "dotnet", "csharp"),
        (".sln", "dotnet", "csharp"),
        ("Package.swift", "swift", "swift"),
    ]
    
    for filename, build_sys, lang in checks:
        # Check both exact match and glob pattern for extensions
        if filename.startswith("."):
            # Extension pattern - look for any file with this extension
            matches = list(project_path.glob(f"*{filename}"))
            if matches:
                context["build_system"] = build_sys
                if lang:
                    context["language"] = lang
                break
        else:
            file_path = project_path / filename
            if file_path.exists():
                context["build_system"] = build_sys
                if lang:
                    context["language"] = lang
                
                # Parse specific files for more info
                if filename == "package.json":
                    context.update(_parse_package_json(file_path))
                elif filename == "pom.xml":
                    context.update(_parse_pom_xml(file_path))
                elif filename == "build.gradle" or filename == "build.gradle.kts":
                    context.update(_parse_gradle(file_path))
                elif filename == "requirements.txt":
                    context.update(_parse_requirements(file_path))
                elif filename == "pyproject.toml":
                    context.update(_parse_pyproject(file_path))
                
                break
    
    return context


def _parse_package_json(file_path: Path) -> Dict[str, Any]:
    """Parse package.json for project info."""
    result = {"frameworks": [], "dependencies": []}
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        
        # Detect frameworks from dependencies
        deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
        
        framework_markers = {
            "react": "React",
            "vue": "Vue.js",
            "angular": "Angular",
            "@angular/core": "Angular",
            "next": "Next.js",
            "express": "Express.js",
            "nestjs": "NestJS",
            "@nestjs/core": "NestJS",
            "svelte": "Svelte",
            "electron": "Electron",
        }
        
        for pkg, framework in framework_markers.items():
            if pkg in deps:
                result["frameworks"].append(framework)
        
        result["dependencies"] = list(deps.keys())[:20]  # Limit
        
        # Check for TypeScript
        if "typescript" in deps or (file_path.parent / "tsconfig.json").exists():
            result["language"] = "typescript"
    
    except Exception:
        pass
    
    return result


def _parse_pom_xml(file_path: Path) -> Dict[str, Any]:
    """Parse pom.xml for project info (basic parsing)."""
    result = {"frameworks": [], "dependencies": []}
    try:
        content = file_path.read_text()
        
        # Detect Spring Boot
        if "spring-boot" in content:
            result["frameworks"].append("Spring Boot")
            if "spring-boot-starter-web" in content:
                result["project_type"] = "web"
            if "spring-boot-starter-data-jpa" in content:
                result["frameworks"].append("Spring Data JPA")
        
        # Detect JavaFX
        if "javafx" in content.lower():
            result["frameworks"].append("JavaFX")
            result["project_type"] = "desktop"
        
        # Detect Hibernate
        if "hibernate" in content.lower():
            result["frameworks"].append("Hibernate")
        
        # Extract artifact IDs
        artifact_pattern = r'<artifactId>([^<]+)</artifactId>'
        artifacts = re.findall(artifact_pattern, content)
        result["dependencies"] = artifacts[:20]
    
    except Exception:
        pass
    
    return result


def _parse_gradle(file_path: Path) -> Dict[str, Any]:
    """Parse build.gradle for project info."""
    result = {"frameworks": [], "dependencies": []}
    try:
        content = file_path.read_text()
        
        # Detect frameworks
        if "spring-boot" in content:
            result["frameworks"].append("Spring Boot")
        if "javafx" in content.lower():
            result["frameworks"].append("JavaFX")
            result["project_type"] = "desktop"
        if "android" in content.lower():
            result["frameworks"].append("Android")
            result["project_type"] = "mobile"
        if "ktor" in content.lower():
            result["frameworks"].append("Ktor")
        
        # Extract dependencies
        dep_pattern = r'["\']([^"\']+:[^"\']+:[^"\']+)["\']'
        deps = re.findall(dep_pattern, content)
        result["dependencies"] = deps[:20]
    
    except Exception:
        pass
    
    return result


def _parse_requirements(file_path: Path) -> Dict[str, Any]:
    """Parse requirements.txt for Python dependencies."""
    result = {"frameworks": [], "dependencies": []}
    try:
        content = file_path.read_text()
        lines = content.strip().split('\n')
        
        framework_markers = {
            "django": "Django",
            "flask": "Flask",
            "fastapi": "FastAPI",
            "pytest": "pytest",
            "numpy": "NumPy",
            "pandas": "Pandas",
            "tensorflow": "TensorFlow",
            "torch": "PyTorch",
            "scikit-learn": "scikit-learn",
        }
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Extract package name
            pkg = re.split(r'[<>=!~\[]', line)[0].strip().lower()
            
            if pkg in framework_markers:
                result["frameworks"].append(framework_markers[pkg])
            
            result["dependencies"].append(pkg)
        
        result["dependencies"] = result["dependencies"][:20]
    
    except Exception:
        pass
    
    return result


def _parse_pyproject(file_path: Path) -> Dict[str, Any]:
    """Parse pyproject.toml for Python project info."""
    result = {"frameworks": [], "dependencies": []}
    try:
        content = file_path.read_text()
        
        # Basic TOML parsing for dependencies
        deps_section = False
        for line in content.split('\n'):
            if '[project.dependencies]' in line or '[tool.poetry.dependencies]' in line:
                deps_section = True
                continue
            if deps_section:
                if line.startswith('['):
                    break
                if '=' in line or line.strip().startswith('"'):
                    pkg = line.split('=')[0].strip().strip('"').strip("'").lower()
                    if pkg and pkg != 'python':
                        result["dependencies"].append(pkg)
        
        # Detect frameworks
        framework_markers = ["django", "flask", "fastapi", "pytest"]
        content_lower = content.lower()
        for fw in framework_markers:
            if fw in content_lower:
                result["frameworks"].append(fw.title())
    
    except Exception:
        pass
    
    return result


def count_source_files(project_path: Path, language: Optional[str] = None) -> int:
    """Count source files in the project."""
    if not language or language not in SUPPORTED_LANGUAGES:
        return 0
    
    extensions = SUPPORTED_LANGUAGES[language]["extensions"]
    count = 0
    
    for ext in extensions:
        count += len(list(project_path.rglob(f"*{ext}")))
    
    return count


def get_project_context(project_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Get full project context.
    
    Args:
        project_path: Path to project root (defaults to cwd)
    
    Returns:
        Dictionary with full project context
    """
    if project_path is None:
        project_path = Path.cwd()
    
    context = detect_build_system(project_path)
    
    # Add file counts
    if context.get("language"):
        context["file_count"] = count_source_files(project_path, context["language"])
    else:
        context["file_count"] = 0
    
    context["project_path"] = str(project_path)
    
    return context
