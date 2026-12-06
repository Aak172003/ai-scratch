# import asyncio
import asyncio
import sys

import click

from agent.agent import Agent
from agent.events import AgentEventType
from ui.tui import TUI, get_console

# import click
# from client.llm_client import LLMClient


# async def main() -> None:
#     client = LLMClient()
#     messages = [{"role": "user", "content": "what's up?"}]

#     # Now we are using an AsyncGenerator, so we can avoid await on the call itself
#     # and iterate with `async for` instead.

#     # await client.chat_completion(message , False)

#     # async for event in  client.chat_completion(message , False):
#     #     print("Inside AsyncGenerator")
#     #     print(event)

#     # Streaming True
#     try:
#         async for event in client.chat_completion(messages, stream=True):
#             print("Inside AsyncGenerator")
#             print(event)
#     finally:
#         await client.close()

#     print("Outside AsyncGenerator")


# if __name__ == "__main__":
#     # We can't call the main function using await. We need to use
#     # asyncio.run(function_name()).
#     asyncio.run(main())

# ------------------------ CLI Command --------------------------


# async def run(messages: list[dict[str, Any]]) -> None:
#     client = LLMClient()
#     try:
#         async for event in client.chat_completion(messages, stream=False):
#             print("Inside AsyncGenerator")
#             print(event)
#     finally:
#         await client.close()


# This is how I can make CLI things.
# I just want this main function to run with a single Python command (python main.py).
# This is how I can run with a prompt:
# python main.py "hey how are you doing?"


# Let's build a single mode that runs only once.
# Also, we can't make `main` an async function when using click, because click only
# works with synchronous functions. However, we can call an async function inside
# a synchronous `main` function.
# @click.command()
# @click.argument("prompt", required=False)
# def main(prompt: str | None) -> None:
#     print("This is the user prompt ----- ", prompt)
#     messages = [{"role": "user", "content": prompt}]
#     asyncio.run(run(messages))
#     print("Outside AsyncGenerator")


# ------------------------ Official CLI Command --------------------------

# Let's build an official CLI command. When we run `ai-agent-scratch`,
# it will open an interactive terminal.

console = get_console()


class CLI:
    def __init__(self) -> None:
        self.agent: Agent | None = None
        self.tui = TUI(console)

    async def run_single(self, message: str) -> str | None:
        async with Agent() as agent:
            self.agent = agent
            # Return as soon as we get the final response.
            return await self._process_message(message)

    async def run_interactive(self) -> None:
        """Keep asking for prompts in one session, so the context is remembered."""
        self.tui.console.print(
            "[info]Interactive mode. Type 'exit' or 'quit' to stop.[/info]"
        )

        # One Agent (and one ContextManager) for the whole session.
        async with Agent() as agent:
            self.agent = agent

            while True:
                try:
                    user_input = self.tui.console.input("\n[user]You > [/user]").strip()
                except (EOFError, KeyboardInterrupt):
                    # Ctrl+D or Ctrl+C ends the session.
                    self.tui.console.print()
                    break

                if not user_input:
                    continue

                if user_input.lower() in {"exit", "quit"}:
                    break

                await self._process_message(user_input)

        self.tui.console.print("[muted]Goodbye![/muted]")

    async def _process_message(self, message: str) -> str | None:
        if not self.agent:
            return None

        assistant_streaming = False

        final_response: str | None = None

        async for event in self.agent.run(message):

            # The user message is already added, so this shows what goes to the model.
            if event.type == AgentEventType.AGENT_START:
                self.tui.print_context(
                    self.agent.context_manager.messages,
                    title="Context before chat",
                )

            
            # This execute on stream chunk text delta 
            if event.type == AgentEventType.TEXT_DELTA:
                content = event.data.get("content", "")
                
                if not assistant_streaming:
                    self.tui.begin_assistant()
                    assistant_streaming = True
                    
                # us chunk ko turant screen pe print karta hai, bina newline ke (end=""). Isliye words ek ke baad ek jud ke dikhte hain, jaise ChatGPT mein.
                self.tui.stream_assistant_delta(content)
                
            # This will execute when no new chunk text delta 
            elif event.type == AgentEventType.TEXT_COMPLETE:
                
                final_response = event.data.get("content")
                if assistant_streaming:
                    self.tui.end_assistant()
                    assistant_streaming = False
                
            
            elif event.type == AgentEventType.AGENT_ERROR:
                error = event.data.get("error" , "Unknown error")    
                console.print(f"\n[error]Error : {error}[/error] ")

        # Show the context after every chat so we can see what is stored.
        self.tui.print_context(
            self.agent.context_manager.messages, title="Context after chat"
        )

        return final_response


@click.command()
@click.argument("prompt", required=False)
def main(prompt: str | None) -> None:
    cli = CLI()
    if prompt:
        # Single mode: run the prompt once and exit.
        print("This is the user prompt ----- ", prompt)
        result = asyncio.run(cli.run_single(prompt))
        if result is None:
            sys.exit(1)
    else:
        # Interactive mode: no prompt given, so keep chatting until the user exits.
        asyncio.run(cli.run_interactive())
    # print("Outside AsyncGenerator")


if __name__ == "__main__":
    main()
