# CodeHunter

```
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
```

**CodeHunter** is a terminal-based intelligent code discovery platform that helps developers find, evaluate, and integrate code snippets seamlessly into their workflow. Stop context-switching between your editor and browser — find the code you need without leaving the terminal.

## ✨ Features

### 🌍 Multi-Language Support
Support for 12+ programming languages with automatic project detection:
- **Java** (Maven, Gradle)
- **Python** (pip, Poetry, setuptools)
- **JavaScript/TypeScript** (npm, yarn)
- **Go** (go modules)
- **Rust** (Cargo)
- **C#** (.NET)
- **C++** (CMake, Make)
- **PHP** (Composer)
- **Ruby** (Bundler)
- **Kotlin** (Gradle)
- **Swift** (Swift Package Manager)

### 🔎 Smart Search
- Search **GitHub repositories** for relevant code
- Search **Stack Overflow** for Q&A with code examples
- Results ranked by relevance, quality, and recency
- Language-aware filtering for precise results

### 🎯 Context-Aware
- Auto-detects your project's language from build files
- Identifies frameworks (Spring Boot, Django, React, etc.)
- Counts source files and maps project structure
- Tailors search results to your tech stack

### 💻 Interactive REPL
- Beautiful terminal UI with **Rich** formatting
- Syntax-highlighted code previews
- Command history with autocomplete
- Keyboard shortcuts for efficiency

### 🔗 Seamless Integration
- **Clickable links** — open sources directly in browser
- **One-command copy** — paste snippets instantly
- **Quick shortcuts** — `c1`, `o1`, `s1` for rapid workflow

### ⚡ Easy Language Switching
Perfect for polyglot developers and multi-language projects:
```
[Java] > lang python
✓ Switched to Python

[Python] > lang add javascript
✓ Added JavaScript to active languages
```

---

## 📦 Installation

### Quick Install (Recommended)

```bash
# Clone and install
git clone https://github.com/yourusername/CodeHunter.git
cd CodeHunter
./install.sh
```

### Manual Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/CodeHunter.git
cd CodeHunter

# Install with pip
pip3 install -e .

# Or install dependencies manually
pip3 install rich prompt-toolkit click httpx pyyaml pyperclip
```

### Requirements

- **Python 3.9+**
- **pip** or **pip3**
- Terminal with Unicode support (most modern terminals)

### Verify Installation

```bash
codehunter --version
# Output: CodeHunter v1.0.0
```

---

## 🚀 Quick Start

### Start the Interactive REPL

```bash
codehunter
```

On first run, you'll be guided through setup:
1. Select your primary programming language
2. CodeHunter auto-detects your project context
3. Start searching!

### Initialize for a Specific Language

```bash
codehunter init --language java
```

### Quick Search from Command Line

```bash
codehunter search "sql database manager for logs"
codehunter search "react hooks form validation" --language javascript
```

---

## 📖 Command Reference

### Search & Discovery

| Command | Description | Example |
|---------|-------------|---------|
| `search <query>` | Search for code snippets | `search spring boot rest api` |
| `s <query>` | Shortcut for search | `s database connection pool` |

### Result Actions

| Command | Description | Example |
|---------|-------------|---------|
| `copy <n>` | Copy snippet #n to clipboard | `copy 1` |
| `c<n>` | Shortcut for copy | `c1` |
| `open <n>` | Open source URL in browser | `open 2` |
| `o<n>` | Shortcut for open | `o2` |
| `show <n>` | Show full code for snippet | `show 3` |
| `s<n>` | Shortcut for show | `s3` |

### Language Management

| Command | Description | Example |
|---------|-------------|---------|
| `lang` | Show current language | `lang` |
| `lang <language>` | Switch primary language | `lang python` |
| `lang add <language>` | Add to active languages | `lang add typescript` |
| `lang remove <language>` | Remove from active | `lang remove java` |
| `lang list` | List all available languages | `lang list` |

### Context & Analysis

| Command | Description | Example |
|---------|-------------|---------|
| `context` | Show project context | `context` |
| `context scan` | Re-scan project files | `context scan` |

### Settings

| Command | Description | Example |
|---------|-------------|---------|
| `settings` | Show all settings | `settings` |
| `settings set <key> <value>` | Set a config value | `settings set search.result_limit 20` |
| `settings get <key>` | Get a config value | `settings get primary_language` |
| `settings reset` | Reset to defaults | `settings reset` |

### General

| Command | Description |
|---------|-------------|
| `help` | Show help message |
| `clear` / `cls` | Clear the screen |
| `quit` / `exit` / `q` | Exit CodeHunter |

---

## 💡 Usage Examples

### Example 1: Finding a Database Repository Pattern

```
$ codehunter

[Java] > search sql database manager for log files

Searching for: sql database manager for log files
Language: Java

1. 📚 [Stack Overflow] How to create Splash screen with transparent... (83% match)
   #java #javafx #splash-screen
   Score: 45 | Answers: 3
╭─────────────────────────────────────────────────────────────────────╮
│ @Repository                                                         │
│ public interface LogRepository extends JpaRepository<Log, Long> {   │
│     List<Log> findByTimestampBetween(LocalDateTime start, end);     │
│     @Query("SELECT l FROM Log l WHERE l.level = :level")            │
│     List<Log> findByLevel(@Param("level") String level);            │
│ }                                                                   │
╰─────────────────────────────────────────────────────────────────────╯
   https://stackoverflow.com/questions/12345678/...
   [c1 copy] [o1 open] [s1 show full]

[Java] > c1
✓ Snippet #1 copied to clipboard

[Java] > o1
ℹ Opening: https://stackoverflow.com/questions/12345678/...
```

### Example 2: Multi-Language Project

```
[Java] > lang list
╭────────────┬─────────────────┬─────────────────────╮
│ Language   │ Status          │ Extensions          │
├────────────┼─────────────────┼─────────────────────┤
│ Java       │ active, primary │ .java               │
│ Python     │ -               │ .py                 │
│ JavaScript │ -               │ .js, .jsx           │
│ ...        │                 │                     │
╰────────────┴─────────────────┴─────────────────────╯

[Java] > lang add python
✓ Added Python to active languages

[Java] > lang python
✓ Switched to Python

[Python] > search flask rest api authentication
...
```

### Example 3: Project Context Detection

```
[Python] > context
╭───────────────────┬─────────────────────────────────────────╮
│ Property          │ Value                                   │
├───────────────────┼─────────────────────────────────────────┤
│ Primary Language  │ python                                  │
│ Active Languages  │ python, java                            │
│ Build System      │ poetry                                  │
│ Detected Language │ python                                  │
│ Frameworks        │ Django, Pytest                          │
│ Project Type      │ web                                     │
│ Source Files      │ 156                                     │
│ Project Path      │ /home/user/myproject                    │
╰───────────────────┴─────────────────────────────────────────╯
```

### Example 4: JavaFX Splash Screen

```
[Java] > search javafx splash screen logo animation

1. 📚 [Stack Overflow] How to create Splash screen with transparent... (83% match)
   #java #javafx #splash-screen
   
2. 🐙 [GitHub] FXSplash/SplashScreen.java (76% match)
   Repository with animated splash screen examples
   
3. 📚 [Stack Overflow] JavaFX preloader for splash screen (71% match)

[Java] > s1
╭─ SplashScreen.java ─────────────────────────────────────────────────╮
│ public class SplashScreen extends Application {                     │
│     @Override                                                       │
│     public void start(Stage primaryStage) {                         │
│         ImageView splash = new ImageView(new Image("logo.png"));    │
│         StackPane root = new StackPane(splash);                     │
│         Scene scene = new Scene(root, 600, 400);                    │
│         primaryStage.setScene(scene);                               │
│         primaryStage.initStyle(StageStyle.UNDECORATED);             │
│         primaryStage.show();                                        │
│                                                                     │
│         // Fade transition                                          │
│         FadeTransition fade = new FadeTransition(                   │
│             Duration.seconds(3), root);                             │
│         fade.setFromValue(1.0);                                     │
│         fade.setToValue(0.0);                                       │
│         fade.setOnFinished(e -> loadMainApp(primaryStage));         │
│         fade.play();                                                │
│     }                                                               │
│ }                                                                   │
╰─────────────────────────────────────────────────────────────────────╯

Source: https://stackoverflow.com/questions/14972199/...

[Java] > c1
✓ Snippet #1 copied to clipboard
```

---

## ⚙️ Configuration

Configuration is stored in `~/.codehunter/config.yaml`:

```yaml
# CodeHunter Configuration
version: "1.0"

# Primary programming language
primary_language: java

# All active languages for multi-lang projects
active_languages:
  - java
  - python

# Search settings
search:
  result_limit: 10           # Max results to show
  sources:                   # Enabled search sources
    - github
    - stackoverflow
  min_quality_score: 50      # Minimum score (0-100)

# Caching settings
cache:
  enabled: true
  ttl_days: 7                # Cache expiry in days

# UI settings
ui:
  theme: default
  show_line_numbers: true

# API keys (optional, for higher rate limits)
api_keys:
  github: null               # GitHub personal access token
```

### Setting Configuration via CLI

```bash
# Set a value
codehunter config --set search.result_limit 20

# Get a value
codehunter config search.result_limit

# Reset to defaults
codehunter config --reset
```

---

## 🗂️ Supported Languages

| Language | Extensions | Build Files Detected | Frameworks Detected |
|----------|------------|---------------------|---------------------|
| Java | `.java` | `pom.xml`, `build.gradle` | Spring Boot, Hibernate, JavaFX |
| Python | `.py` | `requirements.txt`, `pyproject.toml`, `setup.py` | Django, Flask, FastAPI, pytest |
| JavaScript | `.js`, `.jsx` | `package.json` | React, Vue, Angular, Express |
| TypeScript | `.ts`, `.tsx` | `tsconfig.json`, `package.json` | React, Angular, NestJS |
| Go | `.go` | `go.mod` | - |
| Rust | `.rs` | `Cargo.toml` | - |
| C# | `.cs` | `.csproj`, `.sln` | .NET, ASP.NET |
| C++ | `.cpp`, `.hpp`, `.cc`, `.h` | `CMakeLists.txt`, `Makefile` | - |
| PHP | `.php` | `composer.json` | Laravel, Symfony |
| Ruby | `.rb` | `Gemfile` | Rails |
| Kotlin | `.kt`, `.kts` | `build.gradle.kts` | Ktor, Android |
| Swift | `.swift` | `Package.swift` | - |

---

## 🔑 API Rate Limits

CodeHunter uses public APIs which have rate limits:

| Source | Unauthenticated | Authenticated |
|--------|-----------------|---------------|
| **GitHub** | 60 requests/hour | 5,000 requests/hour |
| **Stack Overflow** | 300 requests/day | 10,000 requests/day |

### Increasing Rate Limits

For GitHub, create a [Personal Access Token](https://github.com/settings/tokens) and configure:

```bash
# Via CLI
codehunter config --set api_keys.github YOUR_GITHUB_TOKEN

# Or edit ~/.codehunter/config.yaml
api_keys:
  github: ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## 🏗️ Project Structure

```
CodeHunter/
├── codehunter/
│   ├── __init__.py          # Package init
│   ├── __main__.py          # Entry point for `python -m codehunter`
│   ├── cli.py               # Click CLI commands
│   ├── repl.py              # Interactive REPL
│   ├── commands/            # Command implementations
│   ├── search/
│   │   ├── github.py        # GitHub search integration
│   │   ├── stackoverflow.py # Stack Overflow integration
│   │   └── aggregator.py    # Result aggregation & ranking
│   ├── context/
│   │   └── detector.py      # Project detection
│   ├── config/
│   │   └── settings.py      # Configuration management
│   └── ui/
│       ├── display.py       # Rich terminal output
│       └── clipboard.py     # Clipboard operations
├── pyproject.toml           # Project configuration
├── install.sh               # Installation script
└── README.md
```

---

## 🐛 Troubleshooting

### "Command not found: codehunter"

The install directory may not be in your PATH. Try:

```bash
# Run directly with Python
python3 -m codehunter

# Or add to PATH (add to ~/.bashrc or ~/.zshrc)
export PATH="$PATH:$HOME/.local/bin"
export PATH="$PATH:$HOME/Library/Python/3.9/bin"  # macOS
```

### Clipboard not working

On Linux, install `xclip` or `xsel`:

```bash
sudo apt install xclip   # Debian/Ubuntu
sudo dnf install xclip   # Fedora
```

### Rate limit exceeded

You've hit the API rate limit. Options:
1. Wait for the limit to reset
2. Configure a GitHub API token (see API Rate Limits section)
3. Reduce `search.result_limit` in settings

### Unicode display issues

Ensure your terminal supports Unicode. Try:
```bash
export LANG=en_US.UTF-8
```

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Run tests: `pytest`
5. Commit: `git commit -m 'Add amazing feature'`
6. Push: `git push origin feature/amazing-feature`
7. Open a Pull Request

### Development Setup

```bash
git clone https://github.com/yourusername/CodeHunter.git
cd CodeHunter
pip3 install -e ".[dev]"
pytest
```

---

## 📜 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- [Rich](https://github.com/Textualize/rich) - Beautiful terminal formatting
- [prompt-toolkit](https://github.com/prompt-toolkit/python-prompt-toolkit) - Interactive CLI
- [Click](https://github.com/pallets/click) - CLI framework
- [Stack Overflow API](https://api.stackexchange.com/) - Q&A search
- [GitHub API](https://docs.github.com/en/rest) - Code search

---

<p align="center">
  <b>Happy Coding! 🚀</b><br>
  <i>Found a bug? Have a feature request? <a href="https://github.com/yourusername/CodeHunter/issues">Open an issue</a>!</i>
</p>
