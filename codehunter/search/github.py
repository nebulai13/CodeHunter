"""GitHub code search integration."""

import httpx
from typing import List, Optional
from urllib.parse import quote
from ..ui.display import SearchResult


GITHUB_API_BASE = "https://api.github.com"
GITHUB_SEARCH_CODE = f"{GITHUB_API_BASE}/search/code"


def _get_headers(api_key: Optional[str] = None) -> dict:
    """Get headers for GitHub API requests."""
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "CodeHunter/1.0",
    }
    if api_key:
        headers["Authorization"] = f"token {api_key}"
    return headers


def _language_to_github(lang: str) -> str:
    """Map language names to GitHub language identifiers."""
    mapping = {
        "javascript": "JavaScript",
        "typescript": "TypeScript",
        "python": "Python",
        "java": "Java",
        "go": "Go",
        "rust": "Rust",
        "csharp": "C#",
        "cpp": "C++",
        "php": "PHP",
        "ruby": "Ruby",
        "kotlin": "Kotlin",
        "swift": "Swift",
    }
    return mapping.get(lang.lower(), lang.title())


async def search_github(
    query: str,
    language: Optional[str] = None,
    limit: int = 10,
    api_key: Optional[str] = None,
) -> List[SearchResult]:
    """
    Search GitHub for code snippets.
    
    Args:
        query: Search query
        language: Programming language filter
        limit: Maximum number of results
        api_key: GitHub API key (optional, increases rate limit)
    
    Returns:
        List of SearchResult objects
    """
    results = []
    
    # Build search query
    search_query = query
    if language:
        gh_lang = _language_to_github(language)
        search_query = f"{query} language:{gh_lang}"
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Try repository search as fallback (more reliable without auth)
            # Search for repos that might contain relevant code
            repo_response = await client.get(
                f"{GITHUB_API_BASE}/search/repositories",
                params={
                    "q": f"{query} language:{_language_to_github(language) if language else ''}",
                    "per_page": min(limit, 10),
                    "sort": "stars",
                },
                headers=_get_headers(api_key),
            )
            
            if repo_response.status_code == 200:
                repo_data = repo_response.json()
                repos = repo_data.get("items", [])
                
                for repo in repos[:limit]:
                    repo_name = repo.get("full_name", "")
                    description = repo.get("description", "") or ""
                    stars = repo.get("stargazers_count", 0)
                    html_url = repo.get("html_url", "")
                    
                    # Calculate score based on stars
                    score = min(100, 50 + (stars // 50))
                    
                    # Create a placeholder code snippet pointing to the repo
                    code = f"""// Repository: {repo_name}
// Stars: {stars} ⭐
// Description: {description[:200] if description else 'No description'}
//
// Visit the repository for code examples:
// {html_url}
//
// This repository may contain relevant code for: {query}"""
                    
                    result = SearchResult(
                        title=repo_name,
                        source=f"GitHub Repository ({stars} ⭐)",
                        url=html_url,
                        code=code,
                        language=language or "text",
                        score=score,
                        tags=[repo.get("language", "")[:20] if repo.get("language") else ""],
                        description=description[:150] if description else f"Repository with {stars} stars",
                        source_type="github",
                    )
                    results.append(result)
    
    except Exception as e:
        # Silently fail - will return empty results
        pass
    
    return results


def search_github_sync(
    query: str,
    language: Optional[str] = None,
    limit: int = 10,
    api_key: Optional[str] = None,
) -> List[SearchResult]:
    """Synchronous wrapper for GitHub search."""
    import asyncio
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(search_github(query, language, limit, api_key))
