#!/usr/bin/env python3
"""
Advanced Python Terminal - Main Entry Point
Assignment 1 - Terminal Implementation

This is the main entry point for the Advanced Python Terminal assignment.
The terminal provides a comprehensive command-line interface with:
- File operations (ls, cd, mkdir, rm, etc.)
- Text editors (nano, vi, vim, emacs)
- Network commands (ping, curl, wget)
- Compression tools (zip, unzip, tar)
- System monitoring (ps, top, free, df)
- AI-powered natural language processing
- Command history and auto-completion
- Plugin system for extensibility

Author: Assignment 1
Date: 2025
"""

import sys
import os
from terminal import EnhancedTerminal

def main():
    """Main entry point for the terminal application"""
    try:
        # Create and run the enhanced terminal
        terminal = EnhancedTerminal()
        terminal.run()
    except KeyboardInterrupt:
        print("\n\nTerminal interrupted by user. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nFatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
