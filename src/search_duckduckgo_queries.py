import chainlit as cl
from duckduckgo_search import AsyncDDGS

async def agent_results_text(user_message: str) -> list[dict[str, str, str]]:
 results = await AsyncDDGS().text(keywords=user_message, max_results=10)

 return results

async def text(
    keywords: str,
    max_results: int | None = None,
    ) -> list[dict[str, str, str]]:
    
    results_text = AsyncDDGS().text(keywords=keywords,  max_results=10)
    
    return results_text