#!/usr/bin/env bash
#
# CodeHunter Installation Script
# https://github.com/yourusername/CodeHunter
#
# Usage:
#   ./install.sh [options]
#
# Options:
#   --user      Install for current user only (default)
#   --system    Install system-wide (requires sudo)
#   --dev       Install with development dependencies
#   --uninstall Remove CodeHunter
#   --help      Show this help message
#

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color
BOLD='\033[1m'

# Configuration
CODEHUNTER_VERSION="1.0.0"
MIN_PYTHON_VERSION="3.9"
INSTALL_MODE="user"
DEV_MODE=false

# Print banner
print_banner() {
    echo -e "${CYAN}"
    cat << 'EOF'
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
EOF
    echo -e "${NC}"
    echo -e "${BOLD}CodeHunter Installer v${CODEHUNTER_VERSION}${NC}"
    echo ""
}

# Print colored messages
info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

success() {
    echo -e "${GREEN}✓${NC} $1"
}

warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

error() {
    echo -e "${RED}✗${NC} $1"
}

# Show help
show_help() {
    cat << EOF
${BOLD}CodeHunter Installation Script${NC}

${BOLD}Usage:${NC}
    ./install.sh [options]

${BOLD}Options:${NC}
    --user      Install for current user only (default)
    --system    Install system-wide (requires sudo)
    --dev       Install with development dependencies
    --uninstall Remove CodeHunter
    --help      Show this help message

${BOLD}Examples:${NC}
    ./install.sh              # Standard user installation
    ./install.sh --dev        # Install with dev dependencies
    sudo ./install.sh --system  # System-wide installation
    ./install.sh --uninstall  # Remove CodeHunter

${BOLD}Requirements:${NC}
    - Python ${MIN_PYTHON_VERSION} or higher
    - pip or pip3
    - Internet connection (for dependencies)

EOF
}

# Check if command exists
command_exists() {
    command -v "$1" &> /dev/null
}

# Get Python command
get_python_cmd() {
    if command_exists python3; then
        echo "python3"
    elif command_exists python; then
        echo "python"
    else
        echo ""
    fi
}

# Get pip command
get_pip_cmd() {
    if command_exists pip3; then
        echo "pip3"
    elif command_exists pip; then
        echo "pip"
    else
        echo ""
    fi
}

# Compare version numbers
version_ge() {
    # Returns 0 if $1 >= $2
    printf '%s\n%s\n' "$2" "$1" | sort -V -C
}

# Check Python version
check_python() {
    info "Checking Python installation..."
    
    PYTHON_CMD=$(get_python_cmd)
    
    if [ -z "$PYTHON_CMD" ]; then
        error "Python not found. Please install Python ${MIN_PYTHON_VERSION} or higher."
        echo ""
        echo "Installation instructions:"
        echo "  macOS:   brew install python3"
        echo "  Ubuntu:  sudo apt install python3 python3-pip"
        echo "  Fedora:  sudo dnf install python3 python3-pip"
        echo "  Windows: https://www.python.org/downloads/"
        exit 1
    fi
    
    PYTHON_VERSION=$($PYTHON_CMD -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
    
    if ! version_ge "$PYTHON_VERSION" "$MIN_PYTHON_VERSION"; then
        error "Python ${PYTHON_VERSION} found, but ${MIN_PYTHON_VERSION}+ is required."
        exit 1
    fi
    
    success "Python ${PYTHON_VERSION} found ($PYTHON_CMD)"
}

# Check pip
check_pip() {
    info "Checking pip installation..."
    
    PIP_CMD=$(get_pip_cmd)
    
    if [ -z "$PIP_CMD" ]; then
        warning "pip not found. Attempting to install..."
        PYTHON_CMD=$(get_python_cmd)
        $PYTHON_CMD -m ensurepip --upgrade 2>/dev/null || {
            error "Could not install pip. Please install manually:"
            echo "  $PYTHON_CMD -m pip install --upgrade pip"
            exit 1
        }
        PIP_CMD="$PYTHON_CMD -m pip"
    fi
    
    PIP_VERSION=$($PIP_CMD --version | awk '{print $2}')
    success "pip ${PIP_VERSION} found ($PIP_CMD)"
}

# Check if running in project directory
check_project_dir() {
    if [ ! -f "pyproject.toml" ]; then
        error "pyproject.toml not found. Please run this script from the CodeHunter directory."
        echo ""
        echo "Example:"
        echo "  cd /path/to/CodeHunter"
        echo "  ./install.sh"
        exit 1
    fi
    
    if [ ! -d "codehunter" ]; then
        error "codehunter/ directory not found. Please run this script from the CodeHunter directory."
        exit 1
    fi
}

# Install CodeHunter
install_codehunter() {
    info "Installing CodeHunter..."
    
    PIP_CMD=$(get_pip_cmd)
    PYTHON_CMD=$(get_python_cmd)
    
    # Build pip install command
    INSTALL_CMD="$PIP_CMD install"
    
    if [ "$INSTALL_MODE" = "user" ]; then
        INSTALL_CMD="$INSTALL_CMD --user"
    fi
    
    if [ "$DEV_MODE" = true ]; then
        INSTALL_CMD="$INSTALL_CMD -e '.[dev]'"
    else
        INSTALL_CMD="$INSTALL_CMD -e ."
    fi
    
    echo ""
    info "Running: $INSTALL_CMD"
    echo ""
    
    # Run installation
    eval $INSTALL_CMD
    
    if [ $? -eq 0 ]; then
        success "CodeHunter installed successfully!"
    else
        error "Installation failed. Please check the errors above."
        exit 1
    fi
}

# Uninstall CodeHunter
uninstall_codehunter() {
    info "Uninstalling CodeHunter..."
    
    PIP_CMD=$(get_pip_cmd)
    
    $PIP_CMD uninstall codehunter -y 2>/dev/null || {
        warning "CodeHunter may not be installed or already removed."
    }
    
    # Remove config directory
    if [ -d "$HOME/.codehunter" ]; then
        read -p "Remove configuration directory (~/.codehunter)? [y/N] " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            rm -rf "$HOME/.codehunter"
            success "Configuration directory removed"
        else
            info "Configuration directory kept"
        fi
    fi
    
    success "CodeHunter uninstalled"
}

# Setup PATH if needed
setup_path() {
    info "Checking PATH configuration..."
    
    # Common user bin directories
    USER_BIN_DIRS=(
        "$HOME/.local/bin"
        "$HOME/Library/Python/3.9/bin"
        "$HOME/Library/Python/3.10/bin"
        "$HOME/Library/Python/3.11/bin"
        "$HOME/Library/Python/3.12/bin"
    )
    
    PATH_UPDATED=false
    
    for DIR in "${USER_BIN_DIRS[@]}"; do
        if [ -d "$DIR" ] && [[ ":$PATH:" != *":$DIR:"* ]]; then
            warning "$DIR is not in your PATH"
            PATH_UPDATED=true
        fi
    done
    
    if [ "$PATH_UPDATED" = true ]; then
        echo ""
        warning "You may need to add the following to your shell config (~/.bashrc, ~/.zshrc):"
        echo ""
        echo -e "  ${CYAN}export PATH=\"\$PATH:\$HOME/.local/bin\"${NC}"
        echo ""
        echo "Then reload your shell: source ~/.bashrc (or ~/.zshrc)"
        echo ""
    fi
}

# Verify installation
verify_installation() {
    info "Verifying installation..."
    
    PYTHON_CMD=$(get_python_cmd)
    
    # Try to import the module
    if $PYTHON_CMD -c "import codehunter" 2>/dev/null; then
        success "CodeHunter module importable"
    else
        error "Could not import codehunter module"
        exit 1
    fi
    
    # Check version
    VERSION=$($PYTHON_CMD -c "from codehunter import __version__; print(__version__)" 2>/dev/null)
    if [ -n "$VERSION" ]; then
        success "CodeHunter v${VERSION} installed"
    fi
    
    # Try running the CLI
    if $PYTHON_CMD -m codehunter --version &>/dev/null; then
        success "CLI working: python3 -m codehunter"
    fi
    
    # Check if codehunter command is available
    if command_exists codehunter; then
        success "Command 'codehunter' available in PATH"
    else
        warning "Command 'codehunter' not in PATH. Use: python3 -m codehunter"
    fi
}

# Print post-install instructions
print_instructions() {
    echo ""
    echo -e "${GREEN}${BOLD}Installation Complete!${NC}"
    echo ""
    echo -e "${BOLD}Quick Start:${NC}"
    echo ""
    echo "  Start the interactive REPL:"
    echo -e "    ${CYAN}codehunter${NC}  or  ${CYAN}python3 -m codehunter${NC}"
    echo ""
    echo "  Quick search from command line:"
    echo -e "    ${CYAN}codehunter search \"your query here\"${NC}"
    echo ""
    echo "  Initialize for a specific language:"
    echo -e "    ${CYAN}codehunter init --language java${NC}"
    echo ""
    echo "  Show help:"
    echo -e "    ${CYAN}codehunter --help${NC}"
    echo ""
    echo -e "${BOLD}Configuration:${NC}"
    echo "  Config file: ~/.codehunter/config.yaml"
    echo "  History:     ~/.codehunter/history.txt"
    echo ""
    echo -e "${BOLD}Documentation:${NC}"
    echo "  README:      $(pwd)/README.md"
    echo "  Repository:  https://github.com/yourusername/CodeHunter"
    echo ""
    echo -e "${CYAN}Happy coding! 🚀${NC}"
    echo ""
}

# Main installation flow
main() {
    print_banner
    
    # Parse arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            --user)
                INSTALL_MODE="user"
                shift
                ;;
            --system)
                INSTALL_MODE="system"
                shift
                ;;
            --dev)
                DEV_MODE=true
                shift
                ;;
            --uninstall)
                uninstall_codehunter
                exit 0
                ;;
            --help|-h)
                show_help
                exit 0
                ;;
            *)
                error "Unknown option: $1"
                echo "Use --help for usage information."
                exit 1
                ;;
        esac
    done
    
    info "Installation mode: ${INSTALL_MODE}"
    if [ "$DEV_MODE" = true ]; then
        info "Development dependencies: enabled"
    fi
    echo ""
    
    # Run checks
    check_project_dir
    check_python
    check_pip
    
    echo ""
    
    # Install
    install_codehunter
    
    # Setup PATH
    if [ "$INSTALL_MODE" = "user" ]; then
        setup_path
    fi
    
    # Verify
    verify_installation
    
    # Instructions
    print_instructions
}

# Run main
main "$@"
