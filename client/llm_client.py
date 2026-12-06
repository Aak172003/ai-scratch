import asyncio
import os
from typing import Any, AsyncGenerator

from dotenv import load_dotenv
from openai import APIConnectionError, APIError, AsyncOpenAI, RateLimitError

from client.response import StreamEvent, StreamEventType, TextDelta, TokenUsage
from ui.tui import get_console

load_dotenv()


class LLMClient:
    def __init__(self) -> None:
        # This is used to avoid a syntax error if we don't write any code inside the function
        # pass
        # _client is private and protected, so it should only be used by this class
        # and no other class.
        self._client: AsyncOpenAI | None = None  # initially considered as None
        self.max_retries: int = 3

    def get_client(self) -> AsyncOpenAI:
        if self._client is None:
            api_key = os.environ.get("OPENROUTER_API_KEY")
            # Name matches the existing .env key (spelling included).
            base_url = os.environ.get("OPERROUTER_BASEURL_OPENAI")

            if not api_key:
                raise RuntimeError(
                    "OPENROUTER_API_KEY is not set. Add it to your .env file."
                )

            self._client = AsyncOpenAI(api_key=api_key, base_url=base_url)
            get_console().print("[success]LLM client connection established[/success]")
        return self._client

    async def close(self) -> None:
        if self._client:
            await self._client.close()
            self._client = None
            # Leading newline because the streamed answer does not end with one.
            get_console().print("\n[muted]LLM client connection closed[/muted]")

    # Streaming is True by default
    async def chat_completion(
        self,
        message: list[dict[str, Any]],
        
        # here i make stream True by default 
        stream: bool = True,
        
    ) -> AsyncGenerator[StreamEvent, None]:
        """Yield StreamEvents for a chat request, retrying transient errors."""
        # The client and kwargs are moved outside the for loop,
        # so they are not initialised again on every retry.
        client = self.get_client()
        ai_model = os.environ.get("AI_MODEL")

        kwargs = {
            "model": ai_model,
            "messages": message,
            "stream": stream,
            # "tools":
        }

        # To implement a retry mechanism, we need to wrap this in a for loop
        for attempt in range(self.max_retries + 1):
            try:
                # We need to move this client and kwargs outside the for loop,
                # because we don't want to initialise them every time.
                # client = self.get_client()
                # kwargs = {
                #     "model": "nvidia/nemotron-3.5-super-vl:free",
                #     "messages": message,
                #     "stream": stream,
                # }

                if stream:
                    async for event in self._stream_response(client, kwargs):
                        yield event
                else:
                    yield await self._non_stream_response(client, kwargs)

                return

            # 1st type of error: RateLimitError
            except RateLimitError as e:
                if attempt < self.max_retries:
                    # Retry works after every 2**attempt seconds (1s, 2s, 4s ...)
                    # until we exceed the max retries limit
                    wait_time = 2**attempt
                    await asyncio.sleep(wait_time)
                else:
                    yield StreamEvent(
                        type=StreamEventType.ERROR,
                        error=f"Rate Limit Exceeded: {e}",
                    )
                    return

            # 2nd type of error: APIConnectionError
            except APIConnectionError as e:
                if attempt < self.max_retries:
                    # Retry works after every 2**attempt seconds (1s, 2s, 4s ...)
                    # until we exceed the max retries limit
                    wait_time = 2**attempt
                    await asyncio.sleep(wait_time)
                else:
                    yield StreamEvent(
                        type=StreamEventType.ERROR,
                        error=f"API Connection Error: {e}",
                    )
                    return

            # 3rd type of error: APIError
            except APIError as e:
                # Not retried: other API errors are usually permanent.
                yield StreamEvent(
                    type=StreamEventType.ERROR,
                    error=f"API Error: {e}",
                )
                return

    async def _stream_response(
        self,
        client: AsyncOpenAI,
        kwargs: dict[str, Any],
    ) -> AsyncGenerator[StreamEvent, None]:
        response = await client.chat.completions.create(**kwargs)

        finish_reason: str | None = None
        usage: TokenUsage | None = None

        async for chunk in response:
            if getattr(chunk, "usage", None):
                # cached tokens live under prompt_tokens_details and may be missing
                details = chunk.usage.prompt_tokens_details
                usage = TokenUsage(
                    prompt_tokens=chunk.usage.prompt_tokens,
                    completion_tokens=chunk.usage.completion_tokens,
                    total_tokens=chunk.usage.total_tokens,
                    cached_tokens=(details.cached_tokens or 0) if details else 0,
                )

            if not chunk.choices:
                continue

            choice = chunk.choices[0]
            delta = choice.delta

            if choice.finish_reason:
                finish_reason = choice.finish_reason

            if delta.content:
                yield StreamEvent(
                    type=StreamEventType.TEXT_DELTA,
                    text_delta=TextDelta(delta.content),
                )

        yield StreamEvent(
            type=StreamEventType.MESSAGE_COMPLETE,
            finish_reason=finish_reason,
            usage=usage,
        )

    async def _non_stream_response(
        self,
        client: AsyncOpenAI,
        kwargs: dict[str, Any],
    ) -> StreamEvent:
        response = await client.chat.completions.create(**kwargs)
        choice = response.choices[0]
        message = choice.message

        text_delta = None
        if message.content:
            text_delta = TextDelta(content=message.content)

        usage = None
        if response.usage:
            # cached tokens live under prompt_tokens_details and may be missing
            details = response.usage.prompt_tokens_details
            cached_tokens = (details.cached_tokens or 0) if details else 0
            usage = TokenUsage(
                prompt_tokens=response.usage.prompt_tokens,
                completion_tokens=response.usage.completion_tokens,
                total_tokens=response.usage.total_tokens,
                cached_tokens=cached_tokens,
            )

        return StreamEvent(
            type=StreamEventType.MESSAGE_COMPLETE,
            text_delta=text_delta,
            finish_reason=choice.finish_reason,
            usage=usage,
        )
