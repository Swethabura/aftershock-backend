import asyncio

from app.services.llm_client import generate_chat_response


async def main():
    response = await generate_chat_response(
        system_prompt="You are a helpful assistant.",
        user_prompt="Explain flood depth in one sentence.",
    )

    print("PYTHON CLIENT RESPONSE:", repr(response))


if __name__ == "__main__":
    asyncio.run(main())