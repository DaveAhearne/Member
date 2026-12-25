from prompt_toolkit import prompt
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.keys import Keys

from rich.console import Console
from rich.panel import Panel
from rich.table import Table


from prompt_toolkit import prompt
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.keys import Keys

from rich.console import Console, RenderableType
from rich.panel import Panel
from rich.table import Table

import os
import sys
import shutil

from prompt_toolkit.data_structures import Size
from prompt_toolkit.output.vt100 import Vt100_Output
from prompt_toolkit.shortcuts import PromptSession

from member.ui.input import create_prompt_session

def create_terminal_output() -> Vt100_Output:
    def get_size() -> Size:
        size = shutil.get_terminal_size(fallback=(80, 24))
        return Size(rows=size.lines, columns=size.columns)

    return Vt100_Output(
        stdout=sys.stdout,
        get_size=get_size,
        term=os.environ.get("TERM"),
        enable_cpr=False,
    )

def select_option(
    console: Console,
    title: str,
    options: list[str],
    footer: RenderableType | None = None,
) -> str | None:
    if not options or len(options) > 9:
        raise ValueError("Provide between 1 and 9 options.")

    table = Table.grid(padding=(0, 2))
    table.add_column(justify="right", style="bold cyan")
    table.add_column(style="white")

    for number, option in enumerate(options, start=1):
        table.add_row(str(number), option)

    console.print(
        Panel(
            table,
            title=f"[bold]{title}[/]",
            border_style="cyan",
            padding=(1, 3),
        )
    )

    if footer is not None:
        console.print(footer)

    console.print("[dim]Press a number to select · Esc to cancel[/dim]")

    bindings = KeyBindings()

    for number, option in enumerate(options, start=1):
        def select(event, value=option):
            event.app.exit(result=value)

        bindings.add(str(number), eager=True)(select)

    @bindings.add("escape", eager=True)
    def cancel(event):
        event.app.exit(result=None)

    @bindings.add("enter", eager=True)
    def ignore_enter(event):
        event.app.output.bell()

    @bindings.add(Keys.Any, eager=True)
    def ignore_other_keys(event):
        event.app.output.bell()

    @bindings.add("c-c", eager=True)
    def interrupt(event):
        event.app.exit(exception=KeyboardInterrupt())

    result = create_prompt_session().prompt(
        "› ",
        key_bindings=bindings,
    )

    if result is not None and result not in options:
        raise RuntimeError(f"Unexpected menu result: {result!r}")

    return result