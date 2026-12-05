import asyncio

from client.llm_client import LLMClient


async def main() -> None:
    client = LLMClient()
    messages = [{"role": "user", "content": "what's up?"}]

    # Now we are using an AsyncGenerator, so we can avoid await on the call itself
    # and iterate with `async for` instead.

    # await client.chat_completion(message , False)

    # async for event in  client.chat_completion(message , False):
    #     print("Inside AsyncGenerator")
    #     print(event)

    # Streaming True
    try:
        async for event in client.chat_completion(messages, stream=True):
            print("Inside AsyncGenerator")
            print(event)
    finally:
        await client.close()

    print("Outside AsyncGenerator")


if __name__ == "__main__":
    # We can't call the main function using await. We need to use
    # asyncio.run(function_name()).
    asyncio.run(main())
