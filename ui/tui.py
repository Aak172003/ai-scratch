from rich.text import Text
from rich.rule import Rule
from rich.table import Table
from rich.console import Console
from rich.theme import Theme

AGENT_THEME = Theme(
    {
        # General
        "info": "cyan",
        "warning": "yellow",
        "error": "bright_red bold",
        "success": "green",
        "dim": "dim",
        "muted": "grey50",
        "border": "grey35",
        "highlight": "bold cyan",
        # Roles
        "user": "bright_blue bold",
        "assistant": "bright_white",
        # Tools
        "tool": "bright_magenta bold",
        "tool.read": "cyan",
        "tool.write": "yellow",
        "tool.shell": "magenta",
        "tool.network": "bright_blue",
        "tool.memory": "green",
        "tool.mcp": "bright_cyan",
        # Code Blocks
        "code": "white",
    }
)

# It's going to be a global singleton instance.
_console: Console | None = None


def get_console() -> Console:
    # Because we want only a single instance present in the program.
    global _console
    if _console is None:
        _console = Console(theme=AGENT_THEME, highlight=False)

    return _console


class TUI:
    def __init__(self, console: Console | None = None) -> None:
        self.console = console or get_console()
        self._assistant_stream_open = False
        
    def begin_assistant(self)->None:
        # so that we go on a new line
        self.console.print()
        
        self.console.print(Rule(
            Text(
                "Assistant" , style="assistant"
            )
        ))
        self.console.print()
        self._assistant_stream_open = True
        
        
    def end_assistant(self)->None:
        if self._assistant_stream_open:
            self.console.print()
        self._assistant_stream_open = False
        
    # us chunk ko turant screen pe print karta hai, bina newline ke (end=""). Isliye words ek ke baad ek jud ke dikhte hain, jaise ChatGPT mein.
    def stream_assistant_delta(self, content: str) -> None:
        self.console.print(content, end="", markup=False)

    def print_context(self, items: list, title: str = "Context messages") -> None:
        """Show every message stored in the context, with its token count."""
        if not items:
            self.console.print(f"\n[muted]{title}: empty[/muted]")
            return

        table = Table(title=title, border_style="border")
        table.add_column("#", style="muted", justify="right")
        table.add_column("Role", style="highlight")
        table.add_column("Content")
        table.add_column("Tokens", justify="right")

        total_tokens = 0
        for index, item in enumerate(items, start=1):
            preview = item.content.replace("\n", " ")
            if len(preview) > 80:
                preview = preview[:80] + "..."
            tokens = item.token_count or 0
            total_tokens += tokens
            table.add_row(str(index), item.role, preview, str(tokens))

        self.console.print()
        self.console.print(table)
        self.console.print(
            f"[muted]Total messages: {len(items)} | Total tokens: {total_tokens}[/muted]"
        )
