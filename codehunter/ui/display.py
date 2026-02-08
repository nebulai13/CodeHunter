"""Rich terminal display for CodeHunter."""

from typing import List, Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.syntax import Syntax
from rich.text import Text
from rich.markdown import Markdown
from rich import box

console = Console()


def print_banner():
    """Print the CodeHunter welcome banner."""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║   ██████╗ ██████╗ ██████╗ ███████╗    ██╗  ██╗██╗   ██╗  ║
║  ██╔════╝██╔═══██╗██╔══██╗██╔════╝    ██║  ██║██║   ██║  ║
║  ██║     ██║   ██║██║  ██║█████╗█████╗███████║██║   ██║  ║
║  ██║     ██║   ██║██║  ██║██╔══╝╚════╝██╔══██║██║   ██║  ║
║  ╚██████╗╚██████╔╝██████╔╝███████╗    ██║  ██║╚██████╔╝  ║
║   ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝    ╚═╝  ╚═╝ ╚═════╝   ║
║                                                           ║
║     🔍 Intelligent Code Snippet Discovery Assistant       ║
╚═══════════════════════════════════════════════════════════╝
"""
    console.print(banner, style="bold cyan")


def print_welcome(language: Optional[str] = None, project_info: Optional[dict] = None):
    """Print welcome message with context."""
    if language:
        lang_display = f"[bold green]{language.title()}[/bold green]"
    else:
        lang_display = "[yellow]Not set[/yellow]"
    
    info = f"Language: {lang_display}"
    if project_info:
        if project_info.get("framework"):
            info += f" | Framework: [cyan]{project_info['framework']}[/cyan]"
        if project_info.get("files"):
            info += f" | Files: [dim]{project_info['files']}[/dim]"
    
    console.print(f"\n{info}")
    console.print("[dim]Type 'help' for commands, 'quit' to exit[/dim]\n")


def print_error(message: str):
    """Print an error message."""
    console.print(f"[bold red]✗[/bold red] {message}")


def print_success(message: str):
    """Print a success message."""
    console.print(f"[bold green]✓[/bold green] {message}")


def print_info(message: str):
    """Print an info message."""
    console.print(f"[bold blue]ℹ[/bold blue] {message}")


def print_warning(message: str):
    """Print a warning message."""
    console.print(f"[bold yellow]⚠[/bold yellow] {message}")


class SearchResult:
    """Represents a single search result."""
    def __init__(
        self,
        title: str,
        source: str,
        url: str,
        code: str,
        language: str,
        score: int = 0,
        tags: List[str] = None,
        description: str = "",
        source_type: str = "github",  # github, stackoverflow, etc.
    ):
        self.title = title
        self.source = source
        self.url = url
        self.code = code
        self.language = language
        self.score = score
        self.tags = tags or []
        self.description = description
        self.source_type = source_type


def print_search_results(results: List[SearchResult], query: str):
    """Print search results in a beautiful format."""
    if not results:
        print_warning(f"No results found for: {query}")
        return
    
    console.print(f"\n[bold]Search results for:[/bold] [cyan]{query}[/cyan]\n")
    
    for i, result in enumerate(results, 1):
        # Source icon
        source_icons = {
            "github": "🐙",
            "stackoverflow": "📚",
            "docs": "📖",
        }
        icon = source_icons.get(result.source_type, "📄")
        
        # Score color
        if result.score >= 80:
            score_style = "bold green"
        elif result.score >= 50:
            score_style = "yellow"
        else:
            score_style = "dim"
        
        # Header
        header = Text()
        header.append(f"{i}. ", style="bold white")
        header.append(f"{icon} ", style="")
        header.append(f"[{result.source}] ", style="dim")
        header.append(result.title, style="bold")
        if result.score:
            header.append(f" ({result.score}% match)", style=score_style)
        
        console.print(header)
        
        # Tags
        if result.tags:
            tags_text = " ".join([f"[dim]#{tag}[/dim]" for tag in result.tags[:5]])
            console.print(f"   {tags_text}")
        
        # Description
        if result.description:
            desc = result.description[:150] + "..." if len(result.description) > 150 else result.description
            console.print(f"   [dim]{desc}[/dim]")
        
        # Code preview (first 10 lines)
        code_lines = result.code.strip().split('\n')[:10]
        code_preview = '\n'.join(code_lines)
        if len(result.code.strip().split('\n')) > 10:
            code_preview += "\n..."
        
        syntax = Syntax(
            code_preview,
            result.language,
            theme="monokai",
            line_numbers=True,
            word_wrap=True,
        )
        panel = Panel(
            syntax,
            border_style="dim",
            padding=(0, 1),
        )
        console.print(panel)
        
        # Clickable link
        console.print(f"   [link={result.url}][blue underline]{result.url}[/blue underline][/link]")
        console.print(f"   [dim][[/dim][green]c{i}[/green][dim] copy][/dim] [dim][[/dim][blue]o{i}[/blue][dim] open][/dim] [dim][[/dim][yellow]s{i}[/yellow][dim] show full][/dim]")
        console.print()


def print_code_snippet(code: str, language: str, title: str = ""):
    """Print a full code snippet."""
    syntax = Syntax(
        code,
        language,
        theme="monokai",
        line_numbers=True,
        word_wrap=True,
    )
    if title:
        panel = Panel(syntax, title=title, border_style="green")
    else:
        panel = Panel(syntax, border_style="green")
    console.print(panel)


def print_language_list(languages: dict, active: List[str], primary: Optional[str]):
    """Print available and active languages."""
    table = Table(title="Languages", box=box.ROUNDED)
    table.add_column("Language", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Extensions", style="dim")
    
    for lang_id, lang_info in languages.items():
        status_parts = []
        if lang_id in active:
            status_parts.append("active")
        if lang_id == primary:
            status_parts.append("primary")
        
        status = ", ".join(status_parts) if status_parts else "-"
        status_style = "green" if status_parts else "dim"
        
        table.add_row(
            lang_info["name"],
            f"[{status_style}]{status}[/{status_style}]",
            ", ".join(lang_info["extensions"]),
        )
    
    console.print(table)


def print_help():
    """Print help information."""
    help_text = """
[bold cyan]CodeHunter Commands[/bold cyan]

[bold]Search & Discovery:[/bold]
  [green]search[/green] <query>         Search for code snippets
  [green]s[/green] <query>              Shortcut for search
  
[bold]Result Actions:[/bold]
  [green]copy[/green] <n>               Copy snippet #n to clipboard
  [green]c<n>[/green]                   Shortcut (e.g., c1, c2)
  [green]open[/green] <n>               Open source URL in browser
  [green]o<n>[/green]                   Shortcut (e.g., o1, o2)
  [green]show[/green] <n>               Show full code for snippet #n
  [green]s<n>[/green]                   Shortcut (e.g., s1, s2)

[bold]Language Management:[/bold]
  [green]lang[/green]                   Show current language
  [green]lang[/green] <language>        Switch primary language
  [green]lang add[/green] <language>    Add language to active list
  [green]lang remove[/green] <language> Remove language from active
  [green]lang list[/green]              List all available languages

[bold]Context & Analysis:[/bold]
  [green]context[/green]                Show project context
  [green]context scan[/green]           Re-scan project files
  [green]analyze[/green] [file]         Analyze code for suggestions

[bold]Settings:[/bold]
  [green]settings[/green]               Show current settings
  [green]settings set[/green] <k> <v>   Set a configuration value
  [green]settings reset[/green]         Reset to defaults

[bold]Other:[/bold]
  [green]help[/green]                   Show this help message
  [green]clear[/green]                  Clear the screen
  [green]quit[/green] / [green]exit[/green]           Exit CodeHunter

[dim]Examples:[/dim]
  search sql database manager for log files
  lang java
  copy 1
  settings set search.result_limit 20
"""
    console.print(help_text)


def print_settings(config: dict, indent: int = 0):
    """Print settings in a tree format."""
    for key, value in config.items():
        prefix = "  " * indent
        if isinstance(value, dict):
            console.print(f"{prefix}[cyan]{key}[/cyan]:")
            print_settings(value, indent + 1)
        else:
            if value is None:
                value_str = "[dim]not set[/dim]"
            elif isinstance(value, bool):
                value_str = f"[green]{value}[/green]" if value else f"[red]{value}[/red]"
            elif isinstance(value, list):
                value_str = f"[yellow]{', '.join(map(str, value)) or 'empty'}[/yellow]"
            else:
                value_str = f"[white]{value}[/white]"
            console.print(f"{prefix}[cyan]{key}[/cyan]: {value_str}")


def print_context(context: dict):
    """Print project context information."""
    table = Table(title="Project Context", box=box.ROUNDED)
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="white")
    
    for key, value in context.items():
        if isinstance(value, list):
            value = ", ".join(map(str, value)) or "-"
        elif value is None:
            value = "-"
        table.add_row(key.replace("_", " ").title(), str(value))
    
    console.print(table)


def prompt_language_selection(languages: dict) -> Optional[str]:
    """Interactive language selection prompt."""
    console.print("\n[bold]Select your primary programming language:[/bold]\n")
    
    lang_list = list(languages.items())
    for i, (lang_id, lang_info) in enumerate(lang_list, 1):
        console.print(f"  [green]{i}.[/green] {lang_info['name']}")
    
    console.print(f"  [green]{len(lang_list) + 1}.[/green] Other (specify)")
    console.print()
    
    return lang_list  # Return for CLI to handle selection


def clear_screen():
    """Clear the terminal screen."""
    console.clear()
