import wikipedia

async def search_wikipedia_query(user_message: str) -> tuple[str, str]:
    result_query = wikipedia.page(user_message)
    url = result_query.url
    
    content = result_query.content
    
    return url, content