# This is the context manager.
# That means we are loading all the context that we have back into the model.

# system_prompt tells the AI how to behave and what its instructions are.
from dataclasses import dataclass
from typing import Any

from prompts.system import get_system_prompt
from utils.text import count_tokens


@dataclass
class MessageItem:
    role: str
    content: str
    token_count: int | None = None

    def to_dict(self) -> dict[str, Any]:
        # Whatever role the item receives is assigned to the "role" key.
        result: dict[str, Any] = {"role": self.role}

        # If the item has content, add a "content" key inside result
        # and assign the content to it.
        if self.content:
            result["content"] = self.content

        return result


class ContextManager:
    def __init__(self, model: str) -> None:
        self._model = model
        self._system_prompt = get_system_prompt()
        self._messages: list[MessageItem] = []

    def add_user_message(self, content: str) -> None:
        item = MessageItem(
            role="user",
            content=content,
            token_count=count_tokens(content, self._model),
        )
        self._messages.append(item)

    def add_assistant_message(self, content: str) -> None:
        content = content or ""
        item = MessageItem(
            role="assistant",
            content=content,
            token_count=count_tokens(content, self._model),
        )
        self._messages.append(item)

    @property
    def messages(self) -> list[MessageItem]:
        # A copy, so callers cannot change the stored history by accident.
        return list(self._messages)

    # This is used to get all the message history (between user and assistant)
    # and the system prompt in dictionary format.
    # This is going to be passed in every conversation.
    def get_messages(self) -> list[dict[str, Any]]:
        messages: list[dict[str, Any]] = []

        # If we have a system prompt, add it to the messages.
        # This is already in the correct format that the AI model receives.
        # We need to convert the rest of the user and assistant messages
        # so an LLM can read and process them easily.
        if self._system_prompt:
            messages.append(
                {
                    "role": "system",
                    "content": self._system_prompt,
                }
            )

        for item in self._messages:
            messages.append(item.to_dict())

        return messages
