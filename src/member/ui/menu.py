from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from prompt_toolkit import prompt
from prompt_toolkit.key_binding import KeyBindings


def select_option(
    console: Console,
    title: str,
    options: list[str],
) -> str:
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

    console.print("[dim]Press a number to select.[/dim]")

    bindings = KeyBindings()

    for number, option in enumerate(options, start=1):
        def select(event, value=option):
            event.app.exit(result=value)

        bindings.add(str(number), eager=True)(select)

    @bindings.add("c-c", eager=True)
    def cancel(event):
        event.app.exit(exception=KeyboardInterrupt)

    return prompt("> ", key_bindings=bindings)