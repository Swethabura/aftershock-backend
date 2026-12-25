import httpx

from app.core.config import settings


async def generate_chat_response(
    system_prompt: str,
    user_prompt: str,
    response_format: dict | None = None,
) -> str:

    url = f"{settings.OLLAMA_BASE_URL}/api/chat"

    payload = {
    "model": settings.OLLAMA_MODEL,
    "messages": [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ],
    "stream": False,
    "format": response_format if response_format is not None else "",
    "options": {
        "temperature": 0,
    },
}

    if response_format is not None:
        payload["format"] = response_format

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(url, json=payload)
        response.raise_for_status()

        print("SENT REQUEST:", response.request.content.decode("utf-8"))
        print("HTTP STATUS:", response.status_code)

    # result = response.json()

    # return result["message"]["content"]

    result = response.json()

    print("OLLAMA RESPONSE:", result)
    print("MESSAGE:", result.get("message"))
    print("CONTENT:", repr(result.get("message", {}).get("content")))

    return result.get("message", {}).get("content", "")
