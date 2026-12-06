from __future__ import annotations

import os
from typing import AsyncGenerator

from agent.events import AgentEvent, AgentEventType
from client.llm_client import LLMClient
from client.response import StreamEventType
from context.manager import ContextManager


class Agent:
    def __init__(self) -> None:
        
        self.client: LLMClient | None = LLMClient()
        # This is how we instiancate context manager 
        # One session can have one context manager 
        # The same model as the LLM client (AI_MODEL in .env) is used for tokenization.
        ai_model = os.environ.get("AI_MODEL")
        if not ai_model:
            raise RuntimeError("AI_MODEL is not set. Add it to your .env file.")
        self.context_manager = ContextManager(ai_model)
        

    async def run(self, message: str) -> AsyncGenerator[AgentEvent, None]:
        # Add user message to context 
        self.context_manager.add_user_message(message)
        # Add the user message to the context.

        # When the agent starts, this executes agent_start.
        # The user message is already in the context here, so the caller can
        # show exactly what is going to be sent to the model.
        yield AgentEvent.agent_start(message)

        final_response: str | None = None

        async for event in self._agentic_loop():
            yield event

            if event.type == AgentEventType.TEXT_COMPLETE:
                final_response = event.data.get("content")

        # When the function ends, agent_end is executed.
        yield AgentEvent.agent_end(final_response)


# Now we have context manager so we can avoid to pass message like this 
# message: str, 

# we can use get_message function whihc give me all message 


    async def _agentic_loop(
        self,
        # message: str,
    ) -> AsyncGenerator[AgentEvent, None]:
        # messages = [{"role": "user", "content": message}]

        # Here we won't be using the same LLM connection. We want every session
        # to have its own separate agent connection.
        # client = LLMClient()

        response_text = ""

        # async for event in self.client.chat_completion(messages, stream=True):
        async for event in self.client.chat_completion(self.context_manager.get_messages(), stream=True):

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
            
        # Once agentic loop complete then add assistant message to context
        self.context_manager.add_assistant_message(
            response_text or None
        )
        # This shows that the chat completion is complete.
        if response_text:
            yield AgentEvent.text_complete(response_text)

    async def __aenter__(self) -> Agent:
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        if self.client:
            await self.client.close()
            self.client = None
