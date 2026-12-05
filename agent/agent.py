from __future__ import annotations

from typing import AsyncGenerator

from agent.events import AgentEvent, AgentEventType
from client.llm_client import LLMClient
from client.response import StreamEventType


class Agent:
    def __init__(self) -> None:
        self.client: LLMClient | None = LLMClient()

    async def run(self, message: str) -> AsyncGenerator[AgentEvent, None]:
        # When the agent starts, this executes agent_start.
        yield AgentEvent.agent_start(message)
        # Add the user message to the context.

        final_response: str | None = None

        async for event in self._agentic_loop(message):
            yield event

            if event.type == AgentEventType.TEXT_COMPLETE:
                final_response = event.data.get("content")

        # When the function ends, agent_end is executed.
        yield AgentEvent.agent_end(final_response)



    async def _agentic_loop(
        self,
        message: str,
    ) -> AsyncGenerator[AgentEvent, None]:
        messages = [{"role": "user", "content": message}]

        # Here we won't be using the same LLM connection. We want every session
        # to have its own separate agent connection.
        # client = LLMClient()

        response_text = ""

        async for event in self.client.chat_completion(messages, stream=True):
            # print("Inside AsyncGenerator")
            # print(event)

            if event.type == StreamEventType.TEXT_DELTA:
                if event.text_delta:
                    content = event.text_delta.content
                    
                    # har delta ko jod ke poora jawab banata hai.
                    response_text += content
                    yield AgentEvent.text_delta(content)

            elif event.type == StreamEventType.ERROR:
                yield AgentEvent.agent_error(event.error or "Unknown error occurred")
                # If an error occurred, we just return.
                return

        # This shows that the chat completion is complete.
        if response_text:
            yield AgentEvent.text_complete(response_text)

    async def __aenter__(self) -> Agent:
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if self.client:
            await self.client.close()
            self.client = None
