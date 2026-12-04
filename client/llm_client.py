from client.response import TextDelta, TokenUsage, StreamEvent, EventType
from typing import Any, AsyncGenerator
from openai import AsyncOpenAI

class LLMClient:
    def __init__(self) -> None:
        # This is used to skill syntax issue if we wont write any code inside function
        # pass
        # private and protencted this _client so it will be only used by this cllass no other class can use 
        self._client : AsyncOpenAI | None = None # initially consider as None

    def get_client(self) -> AsyncOpenAI:
        if self._client is None:
            self._client = AsyncOpenAI(
                # this is openrouter api key
                api_key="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",
                base_url="https://openrouter.ai/api/v1",
                
            )
        return self._client

    async def close(self) -> None:
        if self._client: 
            await self._client.close()
            self._client = None

    # By default true streaming
    async def chat_completion(self, message:list[dict[str ,Any]] ,stream:bool = True)->AsyncGenerator[StreamEvent, None]:
        client = self.get_client()
        kwargs = {
            "model":"nvidia/nemotron-3.5-super-vl:free",
            "messages":message,
            "stream":stream
        }

        if stream:
            await self._stream_response()
        else:
            event = await self._non_stream_response(client , kwargs)

            print("Yielding the event")
            yield event

        return

    async def _stream_response(self):
        pass

    async def _non_stream_response(self, client : AsyncOpenAI , kwargs:dict[str , Any])->StreamEvent:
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
            type=EventType.MESSAGE_COMPLETE,
            text_delta=text_delta,
            finish_reason=choice.finish_reason,
            usage=usage,
        )

