from __future__ import annotations

import abc
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ValidationError
from pydantic.json_schema import model_json_schema


class ToolKind(str, Enum):
    READ = "read"
    WRITE = "write"
    SHELL = "shell"
    NETWORK = "network"
    MEMORY = "memory"
    MCP = "mcp"


@dataclass
class ToolInvocation:
    params: dict[str, Any]
    cwd: Path


@dataclass
class ToolConfirmation:
    tool_name: str
    params: dict[str, Any]
    description: str


@dataclass
class ToolResult:
    success: bool
    output: str
    
    # Rule: default wale fields hamesha bina default wale fields ke baad aane chahiye, warna TypeError aata hai. Aapke ToolResult mein yahi order hai.
    error: str | None = None

    # This contains metadata like file size, when it was modified, etc.
    metadata: dict[str, Any] = field(default_factory=dict)


# This base class contains all of the abstractions that the tools are going to have.
# This is how we can create an abstract class in Python.
class Tool(abc.ABC):
    # Add some properties.
    name: str = "base_tool"
    description: str = "Base Tool"
    # What kind of tool it is.
    kind: ToolKind = ToolKind.READ

    def __init__(self) -> None:
        pass

    # Every abstract class should contain a schema for every tool. It shows what
    # kinds of parameters the tool should have.
    # This is for MCP -> dict[str, Any]
    # This is for inbuilt tools -> type[BaseModel]

    @property
    def schema(self) -> dict[str, Any] | type[BaseModel]:
        raise NotImplementedError("Tool must define schema property or class attribute")

    @abc.abstractmethod
    async def execute(self, invocation: ToolInvocation) -> ToolResult:
        pass

    def validate_params(self, params: dict[str, Any]) -> list[str]:
        # We are going to return a list of validation errors. If we don't receive
        # any error, we return an empty list of strings.
        # Extract the schema.
        schema = self.schema

        # This is a pydantic issue that we have to look into ourselves.
        if isinstance(schema, type) and issubclass(schema, BaseModel):
            try:
                schema(**params)
            except ValidationError as e:
                errors = []
                for error in e.errors():
                    # We get the location where this validation error occurs.
                    field_name = ".".join(str(x) for x in error.get("loc", []))
                    msg = error.get("msg", "Validation error")
                    # Appending the validation error.
                    errors.append(f"Parameter '{field_name}': {msg}")

                return errors
            # If the error is not a validation error, we return it as a list of
            # errors in string format.
            except Exception as e:
                return [str(e)]

        # If there is any error that is not related to validation, the LLM can
        # figure it out automatically.
        return []

    # This will help us to track whether the state is changed. It only works with
    # some ToolKinds: write, shell, network and memory, because these may mutate
    # state, while the others (like read) do not.

    # This returns True if something is mutated and False if not, because
    # mutating can either be true or false.
    def is_mutating(self, params: dict[str, Any]) -> bool:
        return self.kind in {
            ToolKind.WRITE,
            ToolKind.SHELL,
            ToolKind.NETWORK,
            ToolKind.MEMORY,
        }

    def get_confirmation(self, invocation: ToolInvocation) -> ToolConfirmation | None:
        # If mutating is false, we are going to return None.
        # It means we don't need any confirmation.
        if not self.is_mutating(invocation.params):
            return None

        return ToolConfirmation(
            tool_name=self.name,
            params=invocation.params,
            description=f"Execute {self.name}",
        )

    # This is used to convert the pydantic model to dictionary format,
    # so we can pass it as a tool to the LLM client, because the LLM client
    # accepts tools only in JSON format.
    def to_openai_schema(self) -> dict[str, Any]:
        schema = self.schema

        # This is how we can check whether this schema follows the Pydantic
        # BaseModel or not.
        if isinstance(schema, type) and issubclass(schema, BaseModel):
            # Pydantic has its own built-in function to convert a Pydantic schema
            # to JSON format.
            # This will return in this format -> dict[str, Any].
            json_schema = model_json_schema(schema, mode="serialization")

            return {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": json_schema.get("properties", {}),
                    "required": json_schema.get("required", []),
                },
            }

        # Now handle the case where the schema is already in dictionary format.
        # This will happen only in the case of MCP.
        if isinstance(schema, dict):
            result: dict[str, Any] = {
                "name": self.name,
                "description": self.description,
            }

            # If parameters are present inside the schema.
            if "parameters" in schema:
                result["parameters"] = schema["parameters"]
            else:
                result["parameters"] = schema

            return result

        # If it's neither a Pydantic model nor a dictionary, we raise an error.
        raise ValueError(f"Invalid schema type for tool {self.name}: {type(schema)}")
