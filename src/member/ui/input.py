import os
import shutil
import sys

from prompt_toolkit import PromptSession
from prompt_toolkit.data_structures import Size
from prompt_toolkit.key_binding import KeyBindings, KeyBindingsBase
from prompt_toolkit.output.vt100 import Vt100_Output

from rich.console import Console


def create_prompt_session() -> PromptSession:
    """Create a prompt session without cursor position requests."""

    def get_size() -> Size:
        size = shutil.get_terminal_size(fallback=(80, 24))
        return Size(rows=size.lines, columns=size.columns)

    output = Vt100_Output(
        stdout=sys.stdout,
        get_size=get_size,
        term=os.environ.get("TERM"),
        enable_cpr=False,
    )

    return PromptSession(output=output)


def prompt_text(
    console: Console,
    message: str,
) -> str | None:
    """
    Read text from the user.

    Returns None when Escape is pressed.
    """

    console.print(
        f"[bold]{message}[/] [dim](Esc to cancel)[/]"
    )

    bindings = KeyBindings()

    @bindings.add("escape", eager=True)
    def cancel(event):
        event.app.exit(result=None)

    session = create_prompt_session()

    return session.prompt(
        "› ",
        key_bindings=bindings,
    )


def wait_for_enter(
    console: Console,
    message: str,
) -> bool:
    """
    Wait for Enter.

    Returns False when Escape is pressed.
    """

    console.print(message)

    bindings = KeyBindings()

    @bindings.add("escape", eager=True)
    def cancel(event):
        event.app.exit(result=False)

    @bindings.add("enter", eager=True)
    def confirm(event):
        event.app.exit(result=True)

    session = create_prompt_session()

    return session.prompt(
        "› ",
        key_bindings=bindings,
    )