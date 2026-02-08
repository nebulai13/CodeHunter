"""CLI entry point for CodeHunter."""

import click
from pathlib import Path

from .repl import run_repl
from .config import settings, SUPPORTED_LANGUAGES
from .context import get_project_context
from .ui import (
    console,
    print_banner,
    print_success,
    print_error,
    print_info,
    print_context,
)


@click.group(invoke_without_command=True)
@click.option('--version', '-v', is_flag=True, help='Show version')
@click.pass_context
def main(ctx, version):
    """
    CodeHunter - Intelligent Code Snippet Discovery Assistant
    
    Run without arguments to start the interactive REPL.
    """
    if version:
        from codehunter import __version__
        console.print(f"CodeHunter v{__version__}")
        return
    
    if ctx.invoked_subcommand is None:
        run_repl()


@main.command()
@click.option('--language', '-l', type=click.Choice(list(SUPPORTED_LANGUAGES.keys())),
              help='Primary programming language')
@click.option('--scan/--no-scan', default=True, help='Auto-detect project context')
def init(language, scan):
    """Initialize CodeHunter for your project."""
    print_banner()
    console.print("\n[bold]Initializing CodeHunter...[/bold]\n")
    
    if language:
        settings.primary_language = language
        print_success(f"Primary language: {SUPPORTED_LANGUAGES[language]['name']}")
    
    if scan:
        console.print("[dim]Scanning project...[/dim]")
        context = get_project_context()
        
        if context.get("build_system"):
            print_success(f"Build system: {context['build_system']}")
        if context.get("frameworks"):
            print_info(f"Frameworks: {', '.join(context['frameworks'])}")
        if context.get("language") and not language:
            settings.primary_language = context["language"]
            print_success(f"Detected language: {SUPPORTED_LANGUAGES[context['language']]['name']}")
    
    print_success("CodeHunter initialized!")
    print_info("Run 'codehunter' to start the interactive REPL")


@main.command()
@click.argument('query', nargs=-1, required=True)
@click.option('--language', '-l', type=click.Choice(list(SUPPORTED_LANGUAGES.keys())),
              help='Programming language filter')
@click.option('--limit', '-n', default=5, help='Number of results')
def search(query, language, limit):
    """Search for code snippets from the command line."""
    from .search import aggregate_search_sync
    from .ui import print_search_results
    
    query_str = " ".join(query)
    lang = language or settings.primary_language
    
    console.print(f"[dim]Searching: {query_str}[/dim]")
    
    with console.status("[bold cyan]Searching...[/bold cyan]"):
        results = aggregate_search_sync(
            query=query_str,
            language=lang,
            limit=limit,
            github_api_key=settings.get("api_keys.github"),
        )
    
    print_search_results(results, query_str)
    
    if results:
        print_info(f"\nTip: Run 'codehunter' for interactive mode with copy/open features")


@main.command()
def context():
    """Show current project context."""
    project_context = get_project_context()
    
    context_display = {
        "Primary Language": settings.primary_language or "-",
        "Active Languages": ", ".join(settings.active_languages) or "-",
        "Build System": project_context.get("build_system") or "-",
        "Detected Language": project_context.get("language") or "-",
        "Frameworks": ", ".join(project_context.get("frameworks", [])) or "-",
        "Project Type": project_context.get("project_type") or "-",
        "Source Files": project_context.get("file_count", 0),
        "Project Path": project_context.get("project_path", str(Path.cwd())),
    }
    print_context(context_display)


@main.command()
@click.argument('key', required=False)
@click.argument('value', required=False)
@click.option('--set', 'set_value', is_flag=True, help='Set a configuration value')
@click.option('--reset', is_flag=True, help='Reset to defaults')
def config(key, value, set_value, reset):
    """View or modify configuration."""
    from .ui import print_settings
    
    if reset:
        settings.reset()
        print_success("Configuration reset to defaults")
        return
    
    if set_value and key and value:
        # Parse value type
        if value.lower() == "true":
            value = True
        elif value.lower() == "false":
            value = False
        elif value.isdigit():
            value = int(value)
        
        settings.set(key, value)
        print_success(f"Set {key} = {value}")
        return
    
    if key:
        val = settings.get(key)
        console.print(f"{key} = {val}")
        return
    
    # Show all settings
    console.print("\n[bold]Current Configuration[/bold]\n")
    print_settings(settings._config)


@main.command()
@click.argument('language')
def lang(language):
    """Set the primary programming language."""
    language = language.lower()
    
    if language == "list":
        from .ui import print_language_list
        print_language_list(SUPPORTED_LANGUAGES, settings.active_languages, settings.primary_language)
        return
    
    if language not in SUPPORTED_LANGUAGES:
        print_error(f"Unknown language: {language}")
        print_info("Available: " + ", ".join(SUPPORTED_LANGUAGES.keys()))
        return
    
    settings.primary_language = language
    print_success(f"Primary language set to: {SUPPORTED_LANGUAGES[language]['name']}")


if __name__ == "__main__":
    main()
