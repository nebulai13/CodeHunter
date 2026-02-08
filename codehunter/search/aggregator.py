"""Search result aggregation and ranking."""

import asyncio
from typing import List, Optional
from .github import search_github
from .stackoverflow import search_stackoverflow
from ..ui.display import SearchResult


async def aggregate_search(
    query: str,
    language: Optional[str] = None,
    limit: int = 10,
    sources: List[str] = None,
    github_api_key: Optional[str] = None,
) -> List[SearchResult]:
    """
    Aggregate search results from multiple sources.
    
    Args:
        query: Search query
        language: Programming language filter
        limit: Maximum total results
        sources: List of sources to search (default: all)
        github_api_key: GitHub API key for higher rate limits
    
    Returns:
        Sorted list of SearchResult objects
    """
    if sources is None:
        sources = ["github", "stackoverflow"]
    
    # Run searches concurrently
    tasks = []
    
    if "github" in sources:
        tasks.append(search_github(query, language, limit, github_api_key))
    
    if "stackoverflow" in sources:
        tasks.append(search_stackoverflow(query, language, limit))
    
    if not tasks:
        return []
    
    # Gather results
    all_results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Flatten and filter
    results = []
    for result_set in all_results:
        if isinstance(result_set, list):
            results.extend(result_set)
    
    # Sort by score (descending)
    results.sort(key=lambda x: x.score, reverse=True)
    
    # Deduplicate by URL
    seen_urls = set()
    unique_results = []
    for r in results:
        if r.url not in seen_urls:
            seen_urls.add(r.url)
            unique_results.append(r)
    
    return unique_results[:limit]


def aggregate_search_sync(
    query: str,
    language: Optional[str] = None,
    limit: int = 10,
    sources: List[str] = None,
    github_api_key: Optional[str] = None,
) -> List[SearchResult]:
    """Synchronous wrapper for aggregate search."""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(
        aggregate_search(query, language, limit, sources, github_api_key)
    )
