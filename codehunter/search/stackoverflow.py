"""Stack Overflow search integration."""

import httpx
from typing import List, Optional
import html
import re
from ..ui.display import SearchResult


STACKOVERFLOW_API_BASE = "https://api.stackexchange.com/2.3"


def _clean_html(text: str) -> str:
    """Remove HTML tags and decode entities."""
    text = html.unescape(text)
    text = re.sub(r'<[^>]+>', '', text)
    return text.strip()


def _extract_code_blocks(body: str) -> List[str]:
    """Extract code blocks from Stack Overflow HTML body."""
    # Match <code> blocks
    code_pattern = r'<code[^>]*>(.*?)</code>'
    codes = re.findall(code_pattern, body, re.DOTALL | re.IGNORECASE)
    
    # Also match <pre> blocks which often contain code
    pre_pattern = r'<pre[^>]*>(.*?)</pre>'
    pres = re.findall(pre_pattern, body, re.DOTALL | re.IGNORECASE)
    
    all_code = codes + pres
    # Clean and filter
    cleaned = []
    for code in all_code:
        code = _clean_html(code)
        if len(code) > 20:  # Filter out tiny snippets
            cleaned.append(code)
    
    return cleaned


def _language_to_so_tag(lang: str) -> str:
    """Map language names to Stack Overflow tags."""
    mapping = {
        "javascript": "javascript",
        "typescript": "typescript",
        "python": "python",
        "java": "java",
        "go": "go",
        "rust": "rust",
        "csharp": "c#",
        "cpp": "c++",
        "php": "php",
        "ruby": "ruby",
        "kotlin": "kotlin",
        "swift": "swift",
    }
    return mapping.get(lang.lower(), lang.lower())


async def search_stackoverflow(
    query: str,
    language: Optional[str] = None,
    limit: int = 10,
) -> List[SearchResult]:
    """
    Search Stack Overflow for code snippets.
    
    Args:
        query: Search query
        language: Programming language filter
        limit: Maximum number of results
    
    Returns:
        List of SearchResult objects
    """
    results = []
    
    # Build tagged query
    tags = []
    if language:
        tags.append(_language_to_so_tag(language))
    
    # Extract potential tags from query
    query_words = query.lower().split()
    tech_keywords = {
        "spring": "spring", "javafx": "javafx", "hibernate": "hibernate",
        "flask": "flask", "django": "django", "react": "reactjs",
        "angular": "angular", "vue": "vue.js", "node": "node.js",
        "express": "express", "sql": "sql", "mysql": "mysql",
        "postgresql": "postgresql", "mongodb": "mongodb", "redis": "redis",
        "docker": "docker", "kubernetes": "kubernetes", "aws": "aws",
        "rest": "rest", "api": "api", "database": "database",
        "splash": "splash-screen", "login": "login", "auth": "authentication",
    }
    for word in query_words:
        if word in tech_keywords and tech_keywords[word] not in tags:
            tags.append(tech_keywords[word])
    
    # Limit tags to 5 (SO API limit)
    tags = tags[:5]
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Use search endpoint with intitle for better relevance
            params = {
                "order": "desc",
                "sort": "votes",  # Sort by votes for quality
                "intitle": query,
                "site": "stackoverflow",
                "pagesize": min(limit * 2, 30),
                "filter": "withbody",
            }
            if tags:
                params["tagged"] = ";".join(tags)
            
            response = await client.get(
                f"{STACKOVERFLOW_API_BASE}/search/advanced",
                params=params,
            )
            
            if response.status_code != 200:
                return results
            
            data = response.json()
            questions = data.get("items", [])
            
            for question in questions[:limit]:
                question_id = question.get("question_id")
                title = _clean_html(question.get("title", ""))
                link = question.get("link", "")
                score = question.get("score", 0)
                answer_count = question.get("answer_count", 0)
                tags = question.get("tags", [])
                body = question.get("body", "")
                
                # Extract code from question body
                code_blocks = _extract_code_blocks(body)
                
                # If question has answers, try to get the accepted/top answer
                if answer_count > 0:
                    try:
                        answer_resp = await client.get(
                            f"{STACKOVERFLOW_API_BASE}/questions/{question_id}/answers",
                            params={
                                "order": "desc",
                                "sort": "votes",
                                "site": "stackoverflow",
                                "pagesize": 1,
                                "filter": "withbody",
                            },
                        )
                        if answer_resp.status_code == 200:
                            answer_data = answer_resp.json()
                            answers = answer_data.get("items", [])
                            if answers:
                                answer_body = answers[0].get("body", "")
                                answer_codes = _extract_code_blocks(answer_body)
                                code_blocks = answer_codes + code_blocks  # Prioritize answer code
                    except Exception:
                        pass
                
                if not code_blocks:
                    code_blocks = [f"// No code snippet found\n// Visit: {link}"]
                
                # Calculate relevance score
                relevance = min(100, 50 + score + (answer_count * 5))
                
                result = SearchResult(
                    title=title,
                    source="Stack Overflow",
                    url=link,
                    code=code_blocks[0],  # Use first (best) code block
                    language=language or "text",
                    score=relevance,
                    tags=tags[:5],
                    description=f"Score: {score} | Answers: {answer_count}",
                    source_type="stackoverflow",
                )
                results.append(result)
    
    except Exception as e:
        # Silently fail
        pass
    
    return results


def search_stackoverflow_sync(
    query: str,
    language: Optional[str] = None,
    limit: int = 10,
) -> List[SearchResult]:
    """Synchronous wrapper for Stack Overflow search."""
    import asyncio
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    return loop.run_until_complete(search_stackoverflow(query, language, limit))
