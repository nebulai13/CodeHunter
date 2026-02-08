"""Main REPL for CodeHunter."""

import os
import sys
import re
import webbrowser
from typing import List, Optional
from pathlib import Path

from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.styles import Style

from .config import settings, SUPPORTED_LANGUAGES
from .ui import (
    console,
    print_banner,
    print_welcome,
    print_error,
    print_success,
    print_info,
    print_warning,
    print_search_results,
    print_code_snippet,
    print_language_list,
    print_help,
    print_settings,
    print_context,
    clear_screen,
    copy_snippet,
    SearchResult,
)
from .search import aggregate_search_sync
from .context import get_project_context


# Command completions
COMMANDS = [
    "search", "s",
    "copy", "open", "show",
    "lang", "language",
    "context",
    "settings",
    "help", "?",
    "clear", "cls",
    "quit", "exit", "q",
]

# Style for prompt
PROMPT_STYLE = Style.from_dict({
    "prompt": "ansicyan bold",
    "": "ansiwhite",
})


class CodeHunterREPL:
    """Interactive REPL for CodeHunter."""
    
    def __init__(self):
        self.session: Optional[PromptSession] = None
        self.last_results: List[SearchResult] = []
        self.project_context: dict = {}
        self._setup_session()
    
    def _setup_session(self):
        """Initialize the prompt session."""
        # Ensure history file directory exists
        settings.config_dir.mkdir(parents=True, exist_ok=True)
        
        # Create completer with commands and languages
        completions = COMMANDS + list(SUPPORTED_LANGUAGES.keys())
        completer = WordCompleter(completions, ignore_case=True)
        
        self.session = PromptSession(
            history=FileHistory(str(settings.history_file)),
            auto_suggest=AutoSuggestFromHistory(),
            completer=completer,
            style=PROMPT_STYLE,
        )
    
    def _get_prompt(self) -> str:
        """Generate the prompt string."""
        lang = settings.primary_language
        if lang:
            lang_display = SUPPORTED_LANGUAGES.get(lang, {}).get("name", lang.title())
            return f"[{lang_display}] > "
        return "> "
    
    def run_init_wizard(self):
        """Run the initialization wizard for first-time setup."""
        console.print("\n[bold cyan]Welcome to CodeHunter![/bold cyan]")
        console.print("Let's set up your coding environment.\n")
        
        # Language selection
        console.print("[bold]Select your primary programming language:[/bold]\n")
        
        lang_list = list(SUPPORTED_LANGUAGES.items())
        for i, (lang_id, lang_info) in enumerate(lang_list, 1):
            console.print(f"  [green]{i:2}.[/green] {lang_info['name']}")
        
        console.print()
        
        while True:
            try:
                choice = self.session.prompt("Your choice (1-12): ").strip()
                if choice.isdigit():
                    idx = int(choice) - 1
                    if 0 <= idx < len(lang_list):
                        lang_id = lang_list[idx][0]
                        settings.primary_language = lang_id
                        print_success(f"Primary language set to: {SUPPORTED_LANGUAGES[lang_id]['name']}")
                        break
                else:
                    # Try direct language name
                    lang_lower = choice.lower()
                    if lang_lower in SUPPORTED_LANGUAGES:
                        settings.primary_language = lang_lower
                        print_success(f"Primary language set to: {SUPPORTED_LANGUAGES[lang_lower]['name']}")
                        break
                
                print_error("Invalid choice. Please enter a number or language name.")
            except (KeyboardInterrupt, EOFError):
                return False
        
        # Auto-detect project
        console.print("\n[bold]Detecting project context...[/bold]")
        self.project_context = get_project_context()
        
        if self.project_context.get("build_system"):
            print_success(f"Detected: {self.project_context['build_system'].title()} project")
            if self.project_context.get("frameworks"):
                print_info(f"Frameworks: {', '.join(self.project_context['frameworks'])}")
            if self.project_context.get("file_count"):
                print_info(f"Source files: {self.project_context['file_count']}")
            
            # Update language if detected
            detected_lang = self.project_context.get("language")
            if detected_lang and detected_lang != settings.primary_language:
                console.print(f"\n[yellow]Detected language ({SUPPORTED_LANGUAGES.get(detected_lang, {}).get('name', detected_lang)}) differs from selected.[/yellow]")
                try:
                    update = self.session.prompt("Use detected language? (y/n): ").strip().lower()
                    if update == 'y':
                        settings.primary_language = detected_lang
                        print_success(f"Updated to: {SUPPORTED_LANGUAGES[detected_lang]['name']}")
                except (KeyboardInterrupt, EOFError):
                    pass
        else:
            print_info("No build system detected. That's okay!")
        
        console.print("\n[bold green]Setup complete![/bold green]")
        console.print("[dim]Type 'help' for available commands.[/dim]\n")
        
        return True
    
    def handle_command(self, command: str) -> bool:
        """
        Handle a REPL command.
        
        Returns:
            False if the REPL should exit, True otherwise.
        """
        command = command.strip()
        if not command:
            return True
        
        # Parse command and arguments
        parts = command.split(maxsplit=1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        
        # Check for shortcuts (c1, o1, s1, etc.)
        shortcut_match = re.match(r'^([cos])(\d+)$', cmd)
        if shortcut_match:
            action, num = shortcut_match.groups()
            num = int(num)
            if action == 'c':
                return self._cmd_copy(str(num))
            elif action == 'o':
                return self._cmd_open(str(num))
            elif action == 's':
                return self._cmd_show(str(num))
        
        # Command dispatch
        commands = {
            "search": self._cmd_search,
            "s": self._cmd_search,
            "copy": self._cmd_copy,
            "open": self._cmd_open,
            "show": self._cmd_show,
            "lang": self._cmd_lang,
            "language": self._cmd_lang,
            "context": self._cmd_context,
            "settings": self._cmd_settings,
            "help": lambda _: print_help() or True,
            "?": lambda _: print_help() or True,
            "clear": lambda _: clear_screen() or True,
            "cls": lambda _: clear_screen() or True,
            "quit": lambda _: False,
            "exit": lambda _: False,
            "q": lambda _: False,
        }
        
        handler = commands.get(cmd)
        if handler:
            return handler(args)
        
        # Unknown command - treat as search
        if len(command) > 2:
            return self._cmd_search(command)
        
        print_error(f"Unknown command: {cmd}")
        print_info("Type 'help' for available commands")
        return True
    
    def _cmd_search(self, query: str) -> bool:
        """Handle search command."""
        if not query:
            print_error("Please provide a search query")
            print_info("Example: search sql database manager for log files")
            return True
        
        language = settings.primary_language
        limit = settings.get("search.result_limit", 10)
        
        console.print(f"[dim]Searching for: {query}[/dim]")
        if language:
            console.print(f"[dim]Language: {SUPPORTED_LANGUAGES.get(language, {}).get('name', language)}[/dim]")
        
        with console.status("[bold cyan]Searching...[/bold cyan]"):
            results = aggregate_search_sync(
                query=query,
                language=language,
                limit=limit,
                github_api_key=settings.get("api_keys.github"),
            )
        
        self.last_results = results
        print_search_results(results, query)
        
        return True
    
    def _cmd_copy(self, args: str) -> bool:
        """Handle copy command."""
        if not args:
            print_error("Please specify a result number")
            print_info("Example: copy 1")
            return True
        
        try:
            num = int(args.split()[0])
        except ValueError:
            print_error("Invalid number")
            return True
        
        if not self.last_results:
            print_error("No search results. Run a search first.")
            return True
        
        if num < 1 or num > len(self.last_results):
            print_error(f"Invalid result number. Choose 1-{len(self.last_results)}")
            return True
        
        result = self.last_results[num - 1]
        copy_snippet(result.code, num)
        
        return True
    
    def _cmd_open(self, args: str) -> bool:
        """Handle open command."""
        if not args:
            print_error("Please specify a result number")
            print_info("Example: open 1")
            return True
        
        try:
            num = int(args.split()[0])
        except ValueError:
            print_error("Invalid number")
            return True
        
        if not self.last_results:
            print_error("No search results. Run a search first.")
            return True
        
        if num < 1 or num > len(self.last_results):
            print_error(f"Invalid result number. Choose 1-{len(self.last_results)}")
            return True
        
        result = self.last_results[num - 1]
        print_info(f"Opening: {result.url}")
        webbrowser.open(result.url)
        
        return True
    
    def _cmd_show(self, args: str) -> bool:
        """Handle show command."""
        if not args:
            print_error("Please specify a result number")
            print_info("Example: show 1")
            return True
        
        try:
            num = int(args.split()[0])
        except ValueError:
            print_error("Invalid number")
            return True
        
        if not self.last_results:
            print_error("No search results. Run a search first.")
            return True
        
        if num < 1 or num > len(self.last_results):
            print_error(f"Invalid result number. Choose 1-{len(self.last_results)}")
            return True
        
        result = self.last_results[num - 1]
        print_code_snippet(result.code, result.language, result.title)
        console.print(f"\n[link={result.url}][blue underline]Source: {result.url}[/blue underline][/link]")
        
        return True
    
    def _cmd_lang(self, args: str) -> bool:
        """Handle language command."""
        args_parts = args.split()
        
        if not args_parts:
            # Show current language
            lang = settings.primary_language
            if lang:
                console.print(f"Primary language: [bold green]{SUPPORTED_LANGUAGES[lang]['name']}[/bold green]")
                active = settings.active_languages
                if len(active) > 1:
                    others = [SUPPORTED_LANGUAGES[l]['name'] for l in active if l != lang]
                    console.print(f"Also active: [cyan]{', '.join(others)}[/cyan]")
            else:
                print_warning("No primary language set. Use 'lang <language>' to set one.")
            return True
        
        subcmd = args_parts[0].lower()
        
        if subcmd == "list":
            print_language_list(SUPPORTED_LANGUAGES, settings.active_languages, settings.primary_language)
            return True
        
        if subcmd == "add":
            if len(args_parts) < 2:
                print_error("Please specify a language")
                return True
            lang = args_parts[1].lower()
            if settings.add_language(lang):
                print_success(f"Added {SUPPORTED_LANGUAGES[lang]['name']} to active languages")
            else:
                print_error(f"Unknown language: {lang}")
                print_info("Use 'lang list' to see available languages")
            return True
        
        if subcmd == "remove":
            if len(args_parts) < 2:
                print_error("Please specify a language")
                return True
            lang = args_parts[1].lower()
            if settings.remove_language(lang):
                print_success(f"Removed {lang} from active languages")
            else:
                print_error(f"Language not in active list: {lang}")
            return True
        
        # Direct language switch
        lang = subcmd
        if lang in SUPPORTED_LANGUAGES:
            settings.primary_language = lang
            print_success(f"Switched to {SUPPORTED_LANGUAGES[lang]['name']}")
        else:
            print_error(f"Unknown language: {lang}")
            print_info("Use 'lang list' to see available languages")
        
        return True
    
    def _cmd_context(self, args: str) -> bool:
        """Handle context command."""
        subcmd = args.strip().lower() if args else ""
        
        if subcmd == "scan":
            console.print("[dim]Scanning project...[/dim]")
            self.project_context = get_project_context()
            print_success("Project context updated")
        
        # Always show context
        context_display = {
            "Primary Language": settings.primary_language or "-",
            "Active Languages": ", ".join(settings.active_languages) or "-",
            "Build System": self.project_context.get("build_system") or "-",
            "Detected Language": self.project_context.get("language") or "-",
            "Frameworks": ", ".join(self.project_context.get("frameworks", [])) or "-",
            "Project Type": self.project_context.get("project_type") or "-",
            "Source Files": self.project_context.get("file_count", 0),
            "Project Path": self.project_context.get("project_path", str(Path.cwd())),
        }
        print_context(context_display)
        
        return True
    
    def _cmd_settings(self, args: str) -> bool:
        """Handle settings command."""
        args_parts = args.split(maxsplit=2)
        
        if not args_parts:
            # Show all settings
            console.print("\n[bold]Current Settings[/bold]\n")
            print_settings(settings._config)
            return True
        
        subcmd = args_parts[0].lower()
        
        if subcmd == "set":
            if len(args_parts) < 3:
                print_error("Usage: settings set <key> <value>")
                print_info("Example: settings set search.result_limit 20")
                return True
            
            key = args_parts[1]
            value = args_parts[2]
            
            # Try to parse value type
            if value.lower() == "true":
                value = True
            elif value.lower() == "false":
                value = False
            elif value.isdigit():
                value = int(value)
            
            settings.set(key, value)
            print_success(f"Set {key} = {value}")
            return True
        
        if subcmd == "reset":
            settings.reset()
            print_success("Settings reset to defaults")
            return True
        
        if subcmd == "get":
            if len(args_parts) < 2:
                print_error("Usage: settings get <key>")
                return True
            key = args_parts[1]
            value = settings.get(key)
            console.print(f"{key} = {value}")
            return True
        
        print_error(f"Unknown settings command: {subcmd}")
        print_info("Available: settings, settings set <k> <v>, settings get <k>, settings reset")
        return True
    
    def run(self):
        """Run the REPL main loop."""
        print_banner()
        
        # Check if initialized
        if not settings.is_initialized:
            if not self.run_init_wizard():
                return
        else:
            # Load project context
            self.project_context = get_project_context()
        
        print_welcome(
            settings.primary_language,
            {
                "framework": ", ".join(self.project_context.get("frameworks", [])),
                "files": self.project_context.get("file_count", 0),
            }
        )
        
        # Main REPL loop
        while True:
            try:
                command = self.session.prompt(self._get_prompt())
                if not self.handle_command(command):
                    print_info("Goodbye! Happy coding! 🚀")
                    break
            except KeyboardInterrupt:
                console.print()  # Newline after ^C
                continue
            except EOFError:
                print_info("Goodbye! Happy coding! 🚀")
                break
            except Exception as e:
                print_error(f"Error: {e}")


def run_repl():
    """Entry point for running the REPL."""
    repl = CodeHunterREPL()
    repl.run()
