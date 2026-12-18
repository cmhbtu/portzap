from typing import Optional
import psutil
import typer
from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table

app = typer.Typer(
    name="portzap",
    help="⚡ Inspect and kill processes occupying local ports.",
    add_completion=False,
)
console = Console()


def get_listening_ports(port_filter: Optional[int] = None) -> list[dict]:
    """Return a deduplicated list of processes listening on TCP/UDP ports."""
    entries = {}
    for conn in psutil.net_connections(kind="inet"):
        if conn.status != psutil.CONN_LISTEN or not conn.laddr:
            continue
        port = conn.laddr.port
        if port_filter and port != port_filter:
            continue

        pid = conn.pid
        key = (port, pid)
        if key in entries:
            continue

        name = "System / Kernel"
        memory_mb = 0.0
        if pid:
            try:
                proc = psutil.Process(pid)
                cmdline = proc.cmdline()
                if cmdline:
                    short_cmd = " ".join(cmdline[:3])
                    name = short_cmd[:35] + ("…" if len(short_cmd) > 35 else "")
                else:
                    name = proc.name()
                memory_mb = proc.memory_info().rss / (1024 * 1024)
            except psutil.AccessDenied:
                name = "Root / Other User (use sudo)"
            except psutil.NoSuchProcess:
                name = "Exited"

        entries[key] = {
            "port": port,
            "pid": pid,
            "name": name,
            "memory_mb": round(memory_mb, 1),
        }

    return sorted(entries.values(), key=lambda x: x["port"])


def kill_process(pid: Optional[int], force: bool = False) -> bool:
    """Terminate or kill a process by PID."""
    if not pid:
        console.print("[red]Cannot kill process: PID unavailable (try running with sudo).[/red]")
        return False
    try:
        proc = psutil.Process(pid)
        if force:
            proc.kill()
        else:
            proc.terminate()
        proc.wait(timeout=3)
        return True
    except psutil.NoSuchProcess:
        console.print(f"[yellow]Process {pid} already exited.[/yellow]")
        return True
    except psutil.AccessDenied:
        console.print(f"[red]Permission denied for PID {pid}. Try running with sudo.[/red]")
        return False
    except psutil.TimeoutExpired:
        proc.kill()
        return True


@app.command()
def main(
    port: Optional[int] = typer.Argument(
        None, help="Optional specific port number to inspect or kill directly."
    ),
    kill: bool = typer.Option(
        False, "--kill", "-k", help="Immediately kill the process on the specified port."
    ),
    force: bool = typer.Option(
        False, "--force", "-f", help="Use SIGKILL instead of SIGTERM."
    ),
):
    """List active local ports and interactively kill processes."""
    results = get_listening_ports(port_filter=port)

    if not results:
        target = f"port {port}" if port else "any local ports"
        console.print(f"[green]✓ No active processes found listening on {target}.[/green]")
        raise typer.Exit()

    if port and kill:
        for item in results:
            if kill_process(item["pid"], force=force):
                console.print(
                    f"[bold green]⚡ Zapped[/bold green] {item['name']} (PID {item['pid']}) on port [cyan]{port}[/cyan]"
                )
        raise typer.Exit()

    table = Table(title="⚡ Active Local Ports", header_style="bold magenta")
    table.add_column("#", style="dim", justify="right")
    table.add_column("Port", style="bold cyan", justify="right")
    table.add_column("PID", style="yellow", justify="right")
    table.add_column("Process", style="green")
    table.add_column("Memory", justify="right")

    for idx, item in enumerate(results, start=1):
        table.add_row(
            str(idx),
            str(item["port"]),
            str(item["pid"] or "-"),
            item["name"],
            f"{item['memory_mb']} MB",
        )

    console.print(table)

    choice = Prompt.ask(
        "\nEnter row [bold]#[/bold] or [bold]port[/bold] to zap (or press Enter to exit)",
        default="",
    ).strip()

    if not choice:
        raise typer.Exit()

    if not choice.isdigit():
        console.print("[red]Invalid input. Please enter a number.[/red]")
        raise typer.Exit(code=1)

    num = int(choice)
    selected = None

    if 1 <= num <= len(results):
        selected = results[num - 1]
    else:
        selected = next((r for r in results if r["port"] == num), None)

    if not selected:
        console.print(f"[red]No matching row or port found for '{num}'.[/red]")
        raise typer.Exit(code=1)

    if kill_process(selected["pid"], force=force):
        console.print(
            f"[bold green]⚡ Zapped[/bold green] {selected['name']} (PID {selected['pid']}) on port [cyan]{selected['port']}[/cyan]"
        )


if __name__ == "__main__":
    app()
