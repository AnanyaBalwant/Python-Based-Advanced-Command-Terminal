#!/usr/bin/env python3
"""
Enhanced Advanced Python Terminal
A highly efficient, correct, and extensible terminal with Python backend.
Features improved natural language processing, plugin system, and better error handling.
"""

import os
import sys
import subprocess
import shutil
import psutil
import json
import re
import logging
import threading
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional, Callable, Union
import argparse
from dataclasses import dataclass
from enum import Enum
import configparser

# Handle readline import for cross-platform compatibility
try:
    import readline
    HAS_READLINE = True
except ImportError:
    HAS_READLINE = False
    # Create a mock readline module for Windows compatibility
    class MockReadline:
        @staticmethod
        def set_history_length(length):
            pass
        
        @staticmethod
        def parse_and_bind(binding):
            pass
        
        @staticmethod
        def set_completer(completer):
            pass
        
        @staticmethod
        def read_history_file(filename):
            pass
        
        @staticmethod
        def write_history_file(filename):
            pass
        
        @staticmethod
        def add_history(line):
            pass
        
        @staticmethod
        def get_current_history_length():
            return 0
        
        @staticmethod
        def get_history_item(index):
            return ""
    
    readline = MockReadline()

# Enhanced history and completion system
class HistoryManager:
    """Enhanced history management with search and filtering"""
    
    def __init__(self, max_history=1000):
        self.max_history = max_history
        self.history = []
        self.history_index = -1
        self.search_results = []
        self.search_mode = False
    
    def add_command(self, command):
        """Add command to history"""
        if command and command.strip():
            # Remove duplicates
            if command in self.history:
                self.history.remove(command)
            self.history.append(command.strip())
            
            # Limit history size
            if len(self.history) > self.max_history:
                self.history.pop(0)
            
            self.history_index = len(self.history)
    
    def get_history(self, limit=20):
        """Get recent history"""
        return self.history[-limit:] if self.history else []
    
    def search_history(self, query):
        """Search through command history"""
        if not query:
            return []
        
        query_lower = query.lower()
        results = [cmd for cmd in self.history if query_lower in cmd.lower()]
        return results[-10:]  # Return last 10 matches
    
    def get_previous(self):
        """Get previous command in history"""
        if not self.history:
            return ""
        
        if self.history_index > 0:
            self.history_index -= 1
            return self.history[self.history_index]
        return ""
    
    def get_next(self):
        """Get next command in history"""
        if not self.history:
            return ""
        
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            return self.history[self.history_index]
        elif self.history_index == len(self.history) - 1:
            self.history_index += 1
            return ""
        return ""
    
    def reset_index(self):
        """Reset history index to current position"""
        self.history_index = len(self.history)


class EnhancedCompleter:
    """Enhanced auto-completion with better suggestions"""
    
    def __init__(self, terminal):
        self.terminal = terminal
        self.completion_matches = []
        self.completion_index = 0
    
    def complete(self, text, state):
        """Enhanced completion function"""
        if state == 0:
            # Reset completion state
            self.completion_matches = []
            self.completion_index = 0
            
            # Get completion options
            self.completion_matches = self._get_completions(text)
        
        if state < len(self.completion_matches):
            return self.completion_matches[state]
        return None
    
    def _get_completions(self, text):
        """Get completion options for given text with fuzzy matching"""
        options = []
        
        # Command completion with fuzzy matching
        for cmd_name, cmd_info in self.terminal.commands.items():
            if self._fuzzy_match(text, cmd_name):
                options.append(cmd_name)
        
        # Alias completion with fuzzy matching
        for alias, cmd_name in self.terminal.aliases.items():
            if self._fuzzy_match(text, alias):
                options.append(alias)
        
        # File/directory completion
        if ' ' in text:
            parts = text.split()
            if len(parts) > 1:
                prefix = ' '.join(parts[:-1]) + ' '
                suffix = parts[-1]
                options.extend(self._get_file_completions(prefix, suffix))
        
        # History completion (if text starts with !)
        if text.startswith('!'):
            history_query = text[1:]
            if history_query:
                history_matches = self.terminal.history_manager.search_history(history_query)
                options.extend([f"!{match}" for match in history_matches])
        
        # Command suggestions based on context
        if not options and text:
            options.extend(self._get_command_suggestions(text))
        
        return sorted(set(options))
    
    def _fuzzy_match(self, query, text):
        """Fuzzy matching for better completion suggestions"""
        if not query:
            return True
        
        query = query.lower()
        text = text.lower()
        
        # Exact match
        if text.startswith(query):
            return True
        
        # Fuzzy match - check if all characters in query appear in order in text
        query_idx = 0
        for char in text:
            if query_idx < len(query) and char == query[query_idx]:
                query_idx += 1
                if query_idx == len(query):
                    return True
        
        return False
    
    def _get_command_suggestions(self, text):
        """Get command suggestions based on partial input"""
        suggestions = []
        text_lower = text.lower()
        
        # Common command patterns
        if 'edit' in text_lower or 'nano' in text_lower or 'vim' in text_lower:
            suggestions.extend(['nano', 'vi', 'vim', 'emacs'])
        
        if 'download' in text_lower or 'curl' in text_lower or 'wget' in text_lower:
            suggestions.extend(['curl', 'wget'])
        
        if 'compress' in text_lower or 'zip' in text_lower or 'archive' in text_lower:
            suggestions.extend(['zip', 'unzip', 'tar'])
        
        if 'search' in text_lower or 'find' in text_lower or 'grep' in text_lower:
            suggestions.extend(['find', 'grep', 'search'])
        
        if 'list' in text_lower or 'show' in text_lower or 'ls' in text_lower:
            suggestions.extend(['ls', 'list', 'dir'])
        
        if 'create' in text_lower or 'make' in text_lower or 'new' in text_lower:
            suggestions.extend(['mkdir', 'touch', 'nano'])
        
        if 'remove' in text_lower or 'delete' in text_lower or 'rm' in text_lower:
            suggestions.extend(['rm', 'del'])
        
        if 'copy' in text_lower or 'cp' in text_lower:
            suggestions.extend(['cp', 'copy'])
        
        if 'move' in text_lower or 'mv' in text_lower:
            suggestions.extend(['mv', 'move'])
        
        # Filter suggestions based on actual available commands
        available_commands = list(self.terminal.commands.keys()) + list(self.terminal.aliases.keys())
        return [s for s in suggestions if s in available_commands]
    
    def _get_file_completions(self, prefix, suffix):
        """Get file and directory completions"""
        options = []
        
        try:
            dir_path = os.path.dirname(suffix) or '.'
            base_name = os.path.basename(suffix)
            
            # Get current directory if relative path
            if not os.path.isabs(dir_path):
                dir_path = os.path.join(self.terminal.current_dir, dir_path)
            
            if os.path.exists(dir_path):
                for item in os.listdir(dir_path):
                    if item.startswith(base_name):
                        full_path = os.path.join(dir_path, item)
                        relative_path = os.path.relpath(full_path, self.terminal.current_dir)
                        
                        if os.path.isdir(full_path):
                            options.append(prefix + relative_path + '/')
                        else:
                            options.append(prefix + relative_path)
        except (OSError, PermissionError):
            pass
        
        return options


class CommandType(Enum):
    """Command type enumeration"""
    FILE_OP = "file_operation"
    SYSTEM = "system"
    UTILITY = "utility"
    AI = "ai"
    PLUGIN = "plugin"


@dataclass
class CommandInfo:
    """Command information structure"""
    name: str
    description: str
    usage: str
    command_type: CommandType
    handler: Callable
    aliases: List[str] = None
    min_args: int = 0
    max_args: int = -1  # -1 means unlimited
    requires_args: bool = False


class PluginManager:
    """Plugin management system for extensibility"""
    
    def __init__(self):
        self.plugins: Dict[str, Dict[str, Any]] = {}
        self.plugin_commands: Dict[str, CommandInfo] = {}
    
    def register_plugin(self, name: str, commands: List[CommandInfo], metadata: Dict[str, Any] = None):
        """Register a plugin with its commands"""
        self.plugins[name] = {
            'commands': commands,
            'metadata': metadata or {},
            'loaded_at': datetime.now()
        }
        
        for cmd in commands:
            self.plugin_commands[cmd.name] = cmd
            if cmd.aliases:
                for alias in cmd.aliases:
                    self.plugin_commands[alias] = cmd
    
    def get_plugin_commands(self) -> Dict[str, CommandInfo]:
        """Get all plugin commands"""
        return self.plugin_commands.copy()
    
    def unregister_plugin(self, name: str):
        """Unregister a plugin"""
        if name in self.plugins:
            for cmd in self.plugins[name]['commands']:
                if cmd.name in self.plugin_commands:
                    del self.plugin_commands[cmd.name]
                if cmd.aliases:
                    for alias in cmd.aliases:
                        if alias in self.plugin_commands:
                            del self.plugin_commands[alias]
            del self.plugins[name]


class ConfigurationManager:
    """Configuration management system"""
    
    def __init__(self, config_file: str = "terminal_config.ini"):
        self.config_file = config_file
        self.config = configparser.ConfigParser()
        self.load_config()
    
    def load_config(self):
        """Load configuration from file"""
        if os.path.exists(self.config_file):
            self.config.read(self.config_file)
        else:
            self.create_default_config()
    
    def create_default_config(self):
        """Create default configuration"""
        self.config['TERMINAL'] = {
            'prompt_color': 'green',
            'show_path': 'true',
            'max_history': '1000',
            'timeout': '30',
            'auto_save_history': 'true'
        }
        self.config['AI'] = {
            'enable_natural_language': 'true',
            'confidence_threshold': '0.7'
        }
        self.config['LOGGING'] = {
            'level': 'INFO',
            'log_file': 'terminal.log',
            'max_log_size': '10485760'  # 10MB
        }
        self.save_config()
    
    def save_config(self):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            self.config.write(f)
    
    def get(self, section: str, key: str, fallback: Any = None):
        """Get configuration value"""
        return self.config.get(section, key, fallback=fallback)
    
    def set(self, section: str, key: str, value: Any):
        """Set configuration value"""
        if not self.config.has_section(section):
            self.config.add_section(section)
        self.config.set(section, key, str(value))


class NaturalLanguageProcessor:
    """Enhanced natural language processing with better pattern matching"""
    
    def __init__(self):
        self.patterns = {
            'create_folder': [
                r'create\s+(?:a\s+)?folder\s+(?:named\s+)?(\w+)',
                r'make\s+(?:a\s+)?directory\s+(?:named\s+)?(\w+)',
                r'new\s+folder\s+(?:named\s+)?(\w+)',
                r'mkdir\s+(\w+)'
            ],
            'create_file': [
                r'create\s+(?:a\s+)?file\s+(?:named\s+)?(\w+\.\w+)',
                r'make\s+(?:a\s+)?file\s+(?:named\s+)?(\w+\.\w+)',
                r'new\s+file\s+(?:named\s+)?(\w+\.\w+)',
                r'touch\s+(\w+\.\w+)'
            ],
            'move_file': [
                r'move\s+(\w+\.\w+)\s+to\s+(\w+)',
                r'put\s+(\w+\.\w+)\s+in\s+(\w+)',
                r'transfer\s+(\w+\.\w+)\s+to\s+(\w+)',
                r'mv\s+(\w+\.\w+)\s+(\w+)'
            ],
            'list_files': [
                r'list\s+(?:all\s+)?files?',
                r'show\s+(?:all\s+)?files?',
                r'what\s+files?\s+(?:are\s+)?(?:in\s+)?(?:this\s+)?directory',
                r'ls'
            ],
            'find_file': [
                r'find\s+(?:file\s+)?(\w+)',
                r'search\s+for\s+(\w+)',
                r'look\s+for\s+(\w+)',
                r'locate\s+(\w+)'
            ],
            'delete_file': [
                r'delete\s+(\w+\.\w+)',
                r'remove\s+(\w+\.\w+)',
                r'rm\s+(\w+\.\w+)'
            ],
            'delete_folder': [
                r'delete\s+(?:folder\s+)?(\w+)',
                r'remove\s+(?:folder\s+)?(\w+)',
                r'rm\s+(\w+)'
            ]
        }
    
    def process_command(self, command: str) -> Optional[Dict[str, Any]]:
        """Process natural language command and return action details"""
        command_lower = command.lower().strip()
        
        for action, patterns in self.patterns.items():
            for pattern in patterns:
                match = re.search(pattern, command_lower)
                if match:
                    return {
                        'action': action,
                        'groups': match.groups(),
                        'confidence': 0.9,
                        'original_command': command
                    }
        
        return None


class EnhancedTerminal:
    """Enhanced terminal with improved efficiency, correctness, and extensibility"""
    
    def __init__(self, config_file: str = "terminal_config.ini"):
        self.current_dir = os.getcwd()
        self.history_file = os.path.expanduser("~/.terminal_history")
        self.config = ConfigurationManager(config_file)
        self.plugin_manager = PluginManager()
        self.nl_processor = NaturalLanguageProcessor()
        
        # Enhanced history and completion
        self.history_manager = HistoryManager(int(self.config.get('TERMINAL', 'max_history', '1000')))
        self.completer = EnhancedCompleter(self)
        
        # Setup logging
        self.setup_logging()
        
        # Command registry with enhanced structure
        self.commands: Dict[str, CommandInfo] = {}
        self.aliases: Dict[str, str] = {}
        
        # Performance monitoring
        self.command_times: Dict[str, List[float]] = {}
        self.command_counts: Dict[str, int] = {}
        
        # Initialize commands
        self._initialize_commands()
        self._load_plugins()
        
        # Setup readline
        self.load_history()
        self.setup_readline()
        
        self.logger.info("Enhanced Terminal initialized successfully")
    
    def setup_logging(self):
        """Setup logging system"""
        log_level = getattr(logging, self.config.get('LOGGING', 'level', 'INFO').upper())
        log_file = self.config.get('LOGGING', 'log_file', 'terminal.log')
        
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger('Terminal')
    
    def _initialize_commands(self):
        """Initialize all built-in commands with enhanced structure"""
        commands = [
            # File Operations
            CommandInfo('ls', 'List directory contents', 'ls [directory]', CommandType.FILE_OP, self._ls, ['list', 'dir'], 0, 1),
            CommandInfo('cd', 'Change directory', 'cd [directory]', CommandType.FILE_OP, self._cd, ['chdir'], 0, 1),
            CommandInfo('pwd', 'Print working directory', 'pwd', CommandType.FILE_OP, self._pwd, ['cwd'], 0, 0),
            CommandInfo('mkdir', 'Create directory', 'mkdir <directory>', CommandType.FILE_OP, self._mkdir, ['md'], 1, -1, True),
            CommandInfo('rm', 'Remove file or directory', 'rm <file/dir>', CommandType.FILE_OP, self._rm, ['del', 'remove'], 1, -1, True),
            CommandInfo('cat', 'Display file contents', 'cat <file>', CommandType.FILE_OP, self._cat, ['type', 'read'], 1, -1, True),
            CommandInfo('echo', 'Echo text', 'echo <text>', CommandType.FILE_OP, self._echo, ['print'], 0, -1),
            CommandInfo('touch', 'Create empty file', 'touch <file>', CommandType.FILE_OP, self._touch, ['newfile'], 1, -1, True),
            CommandInfo('cp', 'Copy file or directory', 'cp <src> <dest>', CommandType.FILE_OP, self._cp, ['copy'], 2, 2, True),
            CommandInfo('mv', 'Move or rename file/directory', 'mv <src> <dest>', CommandType.FILE_OP, self._mv, ['move', 'ren'], 2, 2, True),
            CommandInfo('find', 'Find files by name', 'find <pattern>', CommandType.FILE_OP, self._find, ['search'], 1, 1, True),
            CommandInfo('grep', 'Search text in file', 'grep <pattern> <file>', CommandType.FILE_OP, self._grep, ['search'], 2, 2, True),
            
            # Text Editors
            CommandInfo('nano', 'Nano text editor', 'nano <file>', CommandType.FILE_OP, self._nano, ['edit'], 1, 1, True),
            CommandInfo('vi', 'Vi text editor', 'vi <file>', CommandType.FILE_OP, self._vi, ['vim'], 1, 1, True),
            CommandInfo('vim', 'Vim text editor', 'vim <file>', CommandType.FILE_OP, self._vim, ['vi'], 1, 1, True),
            CommandInfo('emacs', 'Emacs text editor', 'emacs <file>', CommandType.FILE_OP, self._emacs, ['em'], 1, 1, True),
            
            # Network Commands
            CommandInfo('ping', 'Ping a host', 'ping <host>', CommandType.SYSTEM, self._ping, ['test'], 1, 1, True),
            CommandInfo('curl', 'Download from URL', 'curl <url>', CommandType.SYSTEM, self._curl, ['download'], 1, 1, True),
            CommandInfo('wget', 'Download file', 'wget <url>', CommandType.SYSTEM, self._wget, ['get'], 1, 1, True),
            
            # Compression Commands
            CommandInfo('zip', 'Create zip archive', 'zip <archive> <files>', CommandType.FILE_OP, self._zip, ['compress'], 2, -1, True),
            CommandInfo('unzip', 'Extract zip archive', 'unzip <archive>', CommandType.FILE_OP, self._unzip, ['extract'], 1, 1, True),
            CommandInfo('tar', 'Create/extract tar archive', 'tar <options> <archive> <files>', CommandType.FILE_OP, self._tar, ['archive'], 2, -1, True),
            
            # Additional File Operations
            CommandInfo('head', 'Show first lines of file', 'head <file> [n]', CommandType.FILE_OP, self._head, ['top'], 1, 2, True),
            CommandInfo('tail', 'Show last lines of file', 'tail <file> [n]', CommandType.FILE_OP, self._tail, ['bottom'], 1, 2, True),
            CommandInfo('wc', 'Count lines, words, characters', 'wc <file>', CommandType.FILE_OP, self._wc, ['count'], 1, 1, True),
            CommandInfo('sort', 'Sort lines in file', 'sort <file>', CommandType.FILE_OP, self._sort, ['order'], 1, 1, True),
            CommandInfo('uniq', 'Remove duplicate lines', 'uniq <file>', CommandType.FILE_OP, self._uniq, ['unique'], 1, 1, True),
            CommandInfo('diff', 'Compare two files', 'diff <file1> <file2>', CommandType.FILE_OP, self._diff, ['compare'], 2, 2, True),
            
            # System Monitoring
            CommandInfo('ps', 'Show running processes', 'ps', CommandType.SYSTEM, self._ps, ['processes'], 0, 0),
            CommandInfo('top', 'Show system resource usage', 'top', CommandType.SYSTEM, self._top, ['resources'], 0, 0),
            CommandInfo('free', 'Show memory usage', 'free', CommandType.SYSTEM, self._free, ['memory'], 0, 0),
            CommandInfo('df', 'Show disk space usage', 'df', CommandType.SYSTEM, self._df, ['disk'], 0, 0),
            
            # Utilities
            CommandInfo('history', 'Show command history', 'history', CommandType.UTILITY, self._history, ['hist'], 0, 0),
            CommandInfo('clear', 'Clear the screen', 'clear', CommandType.UTILITY, self._clear, ['cls'], 0, 0),
            CommandInfo('help', 'Show help information', 'help [command]', CommandType.UTILITY, self._help, ['?'], 0, 1),
            CommandInfo('exit', 'Exit terminal', 'exit', CommandType.UTILITY, self._exit, ['quit', 'bye'], 0, 0),
            CommandInfo('config', 'Manage configuration', 'config <get|set> <key> [value]', CommandType.UTILITY, self._config, ['settings'], 1, 3, True),
            CommandInfo('perf', 'Show performance statistics', 'perf', CommandType.UTILITY, self._perf, ['performance', 'stats'], 0, 0),
            CommandInfo('plugins', 'Manage plugins', 'plugins <list|load|unload> [name]', CommandType.UTILITY, self._plugins, ['extensions'], 1, 2, True),
            CommandInfo('search', 'Search command history', 'search <query>', CommandType.UTILITY, self._search_history, ['find'], 1, 1, True),
            CommandInfo('repeat', 'Repeat last command', 'repeat [n]', CommandType.UTILITY, self._repeat, ['!!'], 0, 1),
        ]
        
        for cmd in commands:
            self.commands[cmd.name] = cmd
            if cmd.aliases:
                for alias in cmd.aliases:
                    self.aliases[alias] = cmd.name
    
    def _load_plugins(self):
        """Load available plugins"""
        # Example plugin loading - can be extended
        plugins_dir = Path("plugins")
        if plugins_dir.exists():
            for plugin_file in plugins_dir.glob("*.py"):
                try:
                    # Plugin loading logic would go here
                    pass
                except Exception as e:
                    self.logger.error(f"Failed to load plugin {plugin_file}: {e}")
    
    def setup_readline(self):
        """Setup readline for command history and auto-completion"""
        if HAS_READLINE:
            readline.set_history_length(int(self.config.get('TERMINAL', 'max_history', '1000')))
            readline.parse_and_bind("tab: complete")
            readline.parse_and_bind("set editing-mode emacs")
            readline.parse_and_bind("set completion-ignore-case on")
            readline.parse_and_bind("set show-all-if-ambiguous on")
            readline.parse_and_bind("set completion-query-items 100")
            readline.set_completer(self.completer.complete)
        else:
            self.logger.warning("Command history and auto-completion not available on this platform")
    
    def load_history(self):
        """Load command history from file"""
        if HAS_READLINE and self.config.get('TERMINAL', 'auto_save_history', 'true').lower() == 'true':
            try:
                if os.path.exists(self.history_file):
                    readline.read_history_file(self.history_file)
                    # Load into our history manager
                    for i in range(readline.get_current_history_length()):
                        cmd = readline.get_history_item(i + 1)
                        if cmd:
                            self.history_manager.add_command(cmd)
            except Exception as e:
                self.logger.error(f"Failed to load history: {e}")

    def save_history(self):
        """Save command history to file"""
        if HAS_READLINE and self.config.get('TERMINAL', 'auto_save_history', 'true').lower() == 'true':
            try:
                readline.write_history_file(self.history_file)
            except Exception as e:
                self.logger.error(f"Failed to save history: {e}")
        
        # Also save to our custom history file
        try:
            with open(self.history_file + '.custom', 'w') as f:
                for cmd in self.history_manager.history:
                    f.write(cmd + '\n')
        except Exception as e:
            self.logger.error(f"Failed to save custom history: {e}")
    
    
    def run(self):
        """Main terminal loop with enhanced error handling"""
        self.logger.info("Starting Enhanced Terminal")
        print("Welcome to Enhanced Advanced Python Terminal!")
        print("Type 'help' for available commands or 'exit' to quit.")
        print("-" * 60)
        
        while True:
            try:
                # Get user input with enhanced prompt
                prompt = self._get_prompt()
                command = input(prompt).strip()
                
                if not command:
                    continue
                
                # Add to history
                if HAS_READLINE:
                    readline.add_history(command)
                
                # Add to our history manager
                self.history_manager.add_command(command)
                
                # Log command
                self.logger.info(f"Command executed: {command}")
                
                # Parse and execute command with timing
                start_time = time.time()
                self.execute_command(command)
                execution_time = time.time() - start_time
                
                # Track performance
                self._track_performance(command.split()[0], execution_time)
                
            except KeyboardInterrupt:
                print("\nUse 'exit' or 'quit' to close the terminal.")
            except EOFError:
                print("\nGoodbye!")
                break
            except Exception as e:
                self.logger.error(f"Unexpected error: {e}")
                print(f"Error: {e}")
        
        self.save_history()
        self.logger.info("Terminal session ended")
    
    def _get_prompt(self):
        """Get formatted prompt based on configuration"""
        if self.config.get('TERMINAL', 'show_path', 'true').lower() == 'true':
            path = os.path.basename(self.current_dir)
            color = self.config.get('TERMINAL', 'prompt_color', 'green')
            return f"\033[92m{path}\033[0m$ " if color == 'green' else f"{path}$ "
        return "$ "
    
    def _track_performance(self, command: str, execution_time: float):
        """Track command performance"""
        if command not in self.command_times:
            self.command_times[command] = []
            self.command_counts[command] = 0
        
        self.command_times[command].append(execution_time)
        self.command_counts[command] += 1
        
        # Keep only last 100 execution times
        if len(self.command_times[command]) > 100:
            self.command_times[command] = self.command_times[command][-100:]
    
    def execute_command(self, command: str):
        """Enhanced command execution with better error handling"""
        parts = command.split()
        if not parts:
            return
        
        cmd = parts[0].lower()
        args = parts[1:]
        
        # Check aliases
        if cmd in self.aliases:
            cmd = self.aliases[cmd]
        
        # Check for AI-powered natural language commands
        if self.config.get('AI', 'enable_natural_language', 'true').lower() == 'true':
            nl_result = self.nl_processor.process_command(command)
            if nl_result and nl_result['confidence'] >= float(self.config.get('AI', 'confidence_threshold', '0.7')):
                self._execute_natural_language(nl_result)
                return
        
        # Execute built-in commands
        if cmd in self.commands:
            cmd_info = self.commands[cmd]
            try:
                # Validate arguments
                if not self._validate_args(cmd_info, args):
                    return
                
                cmd_info.handler(args)
            except Exception as e:
                self.logger.error(f"Error executing '{cmd}': {e}")
                print(f"Error executing '{cmd}': {e}")
        else:
            # Try to execute as system command
            try:
                timeout = int(self.config.get('TERMINAL', 'timeout', '30'))
                result = subprocess.run(command, shell=True, capture_output=True, 
                                     text=True, cwd=self.current_dir, timeout=timeout)
                if result.stdout:
                    print(result.stdout)
                if result.stderr:
                    print(f"Error: {result.stderr}")
                if result.returncode != 0:
                    print(f"Command failed with exit code {result.returncode}")
            except subprocess.TimeoutExpired:
                print(f"Command timed out after {timeout} seconds")
            except Exception as e:
                print(f"Command not found: {cmd}")
    
    def _validate_args(self, cmd_info: CommandInfo, args: List[str]) -> bool:
        """Validate command arguments"""
        if cmd_info.requires_args and len(args) < cmd_info.min_args:
            print(f"Usage: {cmd_info.usage}")
            return False
        
        if cmd_info.max_args != -1 and len(args) > cmd_info.max_args:
            print(f"Too many arguments. Usage: {cmd_info.usage}")
            return False
        
        return True
    
    def _execute_natural_language(self, nl_result: Dict[str, Any]):
        """Execute natural language command"""
        action = nl_result['action']
        groups = nl_result['groups']
        
        try:
            if action == 'create_folder':
                self._mkdir([groups[0]])
            elif action == 'create_file':
                self._touch([groups[0]])
            elif action == 'move_file':
                self._mv([groups[0], groups[1]])
            elif action == 'list_files':
                self._ls([])
            elif action == 'find_file':
                self._find([groups[0]])
            elif action == 'delete_file':
                self._rm([groups[0]])
            elif action == 'delete_folder':
                self._rm([groups[0]])
            else:
                print("I didn't understand that command. Try rephrasing or use 'help' for available commands.")
        except Exception as e:
            self.logger.error(f"Error executing natural language command: {e}")
            print(f"Error: {e}")
    
    # Enhanced command implementations with better error handling and logging
    def _ls(self, args: List[str]):
        """List directory contents with enhanced formatting"""
        path = args[0] if args else self.current_dir
        try:
            items = os.listdir(path)
            items.sort()
            
            # Enhanced formatting with colors and details
            for item in items:
                item_path = os.path.join(path, item)
                if os.path.isdir(item_path):
                    print(f"\033[94m{item}/\033[0m")  # Blue for directories
                elif os.access(item_path, os.X_OK):
                    print(f"\033[92m{item}\033[0m")  # Green for executables
                else:
                    print(item)
        except FileNotFoundError:
            print(f"Directory not found: {path}")
        except PermissionError:
            print(f"Permission denied: {path}")
        except Exception as e:
            self.logger.error(f"Error listing directory {path}: {e}")
            print(f"Error: {e}")
    
    def _cd(self, args: List[str]):
        """Change directory with enhanced error handling"""
        if not args:
            new_dir = os.path.expanduser("~")
        else:
            new_dir = args[0]
        
        try:
            if os.path.isabs(new_dir):
                os.chdir(new_dir)
            else:
                os.chdir(os.path.join(self.current_dir, new_dir))
            self.current_dir = os.getcwd()
            self.logger.info(f"Changed directory to: {self.current_dir}")
        except FileNotFoundError:
            print(f"Directory not found: {new_dir}")
        except NotADirectoryError:
            print(f"Not a directory: {new_dir}")
        except PermissionError:
            print(f"Permission denied: {new_dir}")
        except Exception as e:
            self.logger.error(f"Error changing directory to {new_dir}: {e}")
            print(f"Error: {e}")
    
    def _pwd(self, args: List[str]):
        """Print working directory"""
        print(self.current_dir)
    
    def _mkdir(self, args: List[str]):
        """Create directory with enhanced error handling"""
        for dir_name in args:
            try:
                os.makedirs(dir_name, exist_ok=True)
                print(f"Created directory: {dir_name}")
                self.logger.info(f"Created directory: {dir_name}")
            except Exception as e:
                self.logger.error(f"Error creating directory '{dir_name}': {e}")
                print(f"Error creating directory '{dir_name}': {e}")
    
    def _rm(self, args: List[str]):
        """Remove file or directory with enhanced safety"""
        for item in args:
            try:
                if os.path.isdir(item):
                    # Ask for confirmation for directories
                    response = input(f"Remove directory '{item}' and all contents? (y/N): ")
                    if response.lower() in ['y', 'yes']:
                        shutil.rmtree(item)
                        print(f"Removed directory: {item}")
                        self.logger.info(f"Removed directory: {item}")
                    else:
                        print("Operation cancelled")
                else:
                    os.remove(item)
                    print(f"Removed file: {item}")
                    self.logger.info(f"Removed file: {item}")
            except FileNotFoundError:
                print(f"File or directory not found: {item}")
            except Exception as e:
                self.logger.error(f"Error removing '{item}': {e}")
                print(f"Error removing '{item}': {e}")
    
    def _cat(self, args: List[str]):
        """Display file contents with enhanced formatting"""
        for file_path in args:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    print(f"=== {file_path} ===")
                    print(content)
                    if not content.endswith('\n'):
                        print()
            except FileNotFoundError:
                print(f"File not found: {file_path}")
            except Exception as e:
                self.logger.error(f"Error reading file '{file_path}': {e}")
                print(f"Error reading file '{file_path}': {e}")
    
    def _echo(self, args: List[str]):
        """Echo text with enhanced formatting"""
        print(' '.join(args))
    
    def _touch(self, args: List[str]):
        """Create empty file with enhanced error handling"""
        for file_path in args:
            try:
                Path(file_path).touch()
                print(f"Created file: {file_path}")
                self.logger.info(f"Created file: {file_path}")
            except Exception as e:
                self.logger.error(f"Error creating file '{file_path}': {e}")
                print(f"Error creating file '{file_path}': {e}")
    
    def _cp(self, args: List[str]):
        """Copy file or directory with enhanced error handling"""
        src, dest = args[0], args[1]
        try:
            if os.path.isdir(src):
                shutil.copytree(src, dest)
                print(f"Copied directory '{src}' to '{dest}'")
            else:
                shutil.copy2(src, dest)
                print(f"Copied file '{src}' to '{dest}'")
            self.logger.info(f"Copied '{src}' to '{dest}'")
        except Exception as e:
            self.logger.error(f"Error copying '{src}' to '{dest}': {e}")
            print(f"Error copying '{src}' to '{dest}': {e}")
    
    def _mv(self, args: List[str]):
        """Move or rename file or directory with enhanced error handling"""
        src, dest = args[0], args[1]
        try:
            shutil.move(src, dest)
            print(f"Moved '{src}' to '{dest}'")
            self.logger.info(f"Moved '{src}' to '{dest}'")
        except Exception as e:
            self.logger.error(f"Error moving '{src}' to '{dest}': {e}")
            print(f"Error moving '{src}' to '{dest}': {e}")
    
    def _find(self, args: List[str]):
        """Find files by name with enhanced search"""
        pattern = args[0]
        found_files = []
        
        try:
            for root, dirs, files in os.walk(self.current_dir):
                for file in files:
                    if pattern.lower() in file.lower():
                        found_files.append(os.path.join(root, file))
            
            if found_files:
                print(f"Found {len(found_files)} file(s) matching '{pattern}':")
                for file in found_files:
                    print(f"  {file}")
            else:
                print(f"No files found matching '{pattern}'")
        except Exception as e:
            self.logger.error(f"Error searching for '{pattern}': {e}")
            print(f"Error: {e}")
    
    def _grep(self, args: List[str]):
        """Search for text in files with enhanced formatting"""
        pattern, file_path = args[0], args[1]
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    if pattern in line:
                        print(f"{file_path}:{line_num}: {line.strip()}")
        except FileNotFoundError:
            print(f"File not found: {file_path}")
        except Exception as e:
            self.logger.error(f"Error searching in '{file_path}': {e}")
            print(f"Error searching in '{file_path}': {e}")
    
    # Text Editor Commands
    def _nano(self, args: List[str]):
        """Nano text editor"""
        file_path = args[0]
        try:
            # Check if nano is available
            result = subprocess.run(['nano', '--version'], capture_output=True, text=True)
            if result.returncode == 0:
                subprocess.run(['nano', file_path])
            else:
                # Fallback to simple text editor
                self._simple_editor(file_path, 'nano')
        except FileNotFoundError:
            print("Nano not found. Using simple text editor...")
            self._simple_editor(file_path, 'nano')
        except Exception as e:
            print(f"Error opening nano: {e}")
    
    def _vi(self, args: List[str]):
        """Vi text editor"""
        file_path = args[0]
        try:
            subprocess.run(['vi', file_path])
        except FileNotFoundError:
            print("Vi not found. Using simple text editor...")
            self._simple_editor(file_path, 'vi')
        except Exception as e:
            print(f"Error opening vi: {e}")
    
    def _vim(self, args: List[str]):
        """Vim text editor"""
        file_path = args[0]
        try:
            subprocess.run(['vim', file_path])
        except FileNotFoundError:
            print("Vim not found. Using simple text editor...")
            self._simple_editor(file_path, 'vim')
        except Exception as e:
            print(f"Error opening vim: {e}")
    
    def _emacs(self, args: List[str]):
        """Emacs text editor"""
        file_path = args[0]
        try:
            subprocess.run(['emacs', file_path])
        except FileNotFoundError:
            print("Emacs not found. Using simple text editor...")
            self._simple_editor(file_path, 'emacs')
        except Exception as e:
            print(f"Error opening emacs: {e}")
    
    def _simple_editor(self, file_path: str, editor_name: str):
        """Simple text editor fallback"""
        print(f"Simple {editor_name} editor for {file_path}")
        print("Enter text (type 'END' on a new line to finish):")
        
        lines = []
        while True:
            line = input()
            if line.strip() == 'END':
                break
            lines.append(line)
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lines))
            print(f"File saved: {file_path}")
        except Exception as e:
            print(f"Error saving file: {e}")
    
    # Network Commands
    def _ping(self, args: List[str]):
        """Ping a host"""
        host = args[0]
        try:
            if os.name == 'nt':  # Windows
                subprocess.run(['ping', '-n', '4', host])
            else:  # Unix-like
                subprocess.run(['ping', '-c', '4', host])
        except Exception as e:
            print(f"Error pinging {host}: {e}")
    
    def _curl(self, args: List[str]):
        """Download from URL using curl"""
        url = args[0]
        try:
            subprocess.run(['curl', '-O', url])
        except FileNotFoundError:
            print("Curl not found. Using Python requests...")
            self._download_with_requests(url)
        except Exception as e:
            print(f"Error downloading {url}: {e}")
    
    def _wget(self, args: List[str]):
        """Download file using wget"""
        url = args[0]
        try:
            subprocess.run(['wget', url])
        except FileNotFoundError:
            print("Wget not found. Using Python requests...")
            self._download_with_requests(url)
        except Exception as e:
            print(f"Error downloading {url}: {e}")
    
    def _download_with_requests(self, url: str):
        """Download file using Python requests"""
        try:
            import requests
            response = requests.get(url)
            filename = url.split('/')[-1] or 'downloaded_file'
            with open(filename, 'wb') as f:
                f.write(response.content)
            print(f"Downloaded: {filename}")
        except ImportError:
            print("Requests library not available. Please install with: pip install requests")
        except Exception as e:
            print(f"Error downloading with requests: {e}")
    
    # Compression Commands
    def _zip(self, args: List[str]):
        """Create zip archive"""
        archive_name = args[0]
        files = args[1:]
        try:
            import zipfile
            with zipfile.ZipFile(archive_name, 'w') as zipf:
                for file in files:
                    if os.path.isfile(file):
                        zipf.write(file)
                    elif os.path.isdir(file):
                        for root, dirs, files_in_dir in os.walk(file):
                            for f in files_in_dir:
                                zipf.write(os.path.join(root, f))
            print(f"Created zip archive: {archive_name}")
        except Exception as e:
            print(f"Error creating zip archive: {e}")
    
    def _unzip(self, args: List[str]):
        """Extract zip archive"""
        archive_name = args[0]
        try:
            import zipfile
            with zipfile.ZipFile(archive_name, 'r') as zipf:
                zipf.extractall()
            print(f"Extracted zip archive: {archive_name}")
        except Exception as e:
            print(f"Error extracting zip archive: {e}")
    
    def _tar(self, args: List[str]):
        """Create/extract tar archive"""
        options = args[0]
        archive_name = args[1]
        files = args[2:] if len(args) > 2 else []
        
        try:
            if 'x' in options:  # Extract
                subprocess.run(['tar', options, archive_name])
                print(f"Extracted tar archive: {archive_name}")
            else:  # Create
                cmd = ['tar', options, archive_name] + files
                subprocess.run(cmd)
                print(f"Created tar archive: {archive_name}")
        except Exception as e:
            print(f"Error with tar command: {e}")
    
    # Additional File Operations
    def _head(self, args: List[str]):
        """Show first lines of file"""
        file_path = args[0]
        n = int(args[1]) if len(args) > 1 else 10
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for i, line in enumerate(f):
                    if i >= n:
                        break
                    print(line.rstrip())
        except FileNotFoundError:
            print(f"File not found: {file_path}")
        except Exception as e:
            print(f"Error reading file: {e}")
    
    def _tail(self, args: List[str]):
        """Show last lines of file"""
        file_path = args[0]
        n = int(args[1]) if len(args) > 1 else 10
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                for line in lines[-n:]:
                    print(line.rstrip())
        except FileNotFoundError:
            print(f"File not found: {file_path}")
        except Exception as e:
            print(f"Error reading file: {e}")
    
    def _wc(self, args: List[str]):
        """Count lines, words, characters in file"""
        file_path = args[0]
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.count('\n')
                words = len(content.split())
                chars = len(content)
                print(f"{lines:8d} {words:8d} {chars:8d} {file_path}")
        except FileNotFoundError:
            print(f"File not found: {file_path}")
        except Exception as e:
            print(f"Error reading file: {e}")
    
    def _sort(self, args: List[str]):
        """Sort lines in file"""
        file_path = args[0]
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                lines.sort()
                for line in lines:
                    print(line.rstrip())
        except FileNotFoundError:
            print(f"File not found: {file_path}")
        except Exception as e:
            print(f"Error reading file: {e}")
    
    def _uniq(self, args: List[str]):
        """Remove duplicate lines"""
        file_path = args[0]
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                seen = set()
                for line in lines:
                    if line not in seen:
                        print(line.rstrip())
                        seen.add(line)
        except FileNotFoundError:
            print(f"File not found: {file_path}")
        except Exception as e:
            print(f"Error reading file: {e}")
    
    def _diff(self, args: List[str]):
        """Compare two files"""
        file1, file2 = args[0], args[1]
        try:
            with open(file1, 'r', encoding='utf-8') as f1, open(file2, 'r', encoding='utf-8') as f2:
                lines1 = f1.readlines()
                lines2 = f2.readlines()
                
                max_lines = max(len(lines1), len(lines2))
                for i in range(max_lines):
                    line1 = lines1[i].rstrip() if i < len(lines1) else ""
                    line2 = lines2[i].rstrip() if i < len(lines2) else ""
                    
                    if line1 != line2:
                        print(f"Line {i+1}:")
                        print(f"< {line1}")
                        print(f"> {line2}")
                        print()
        except FileNotFoundError as e:
            print(f"File not found: {e}")
        except Exception as e:
            print(f"Error comparing files: {e}")
    
    # System monitoring commands with enhanced formatting
    def _ps(self, args: List[str]):
        """Show running processes with enhanced formatting"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
                processes.append(proc.info)
            
            print(f"{'PID':<8} {'Name':<20} {'Status':<10} {'CPU%':<8} {'Memory%':<10}")
            print("-" * 60)
            for proc in sorted(processes, key=lambda x: x['cpu_percent'], reverse=True)[:15]:
                print(f"{proc['pid']:<8} {proc['name']:<20} {proc['status']:<10} {proc['cpu_percent']:<8.1f} {proc['memory_percent']:<10.1f}")
        except Exception as e:
            self.logger.error(f"Error getting process information: {e}")
            print(f"Error getting process information: {e}")
    
    def _top(self, args: List[str]):
        """Show system resource usage with enhanced formatting"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            print(f"CPU Usage: {cpu_percent}% ({cpu_count} cores)")
            
            # Memory usage
            memory = psutil.virtual_memory()
            print(f"Memory Usage: {memory.percent}% ({memory.used // (1024**3)}GB / {memory.total // (1024**3)}GB)")
            
            # Disk usage
            disk = psutil.disk_usage('/')
            print(f"Disk Usage: {disk.percent}% ({disk.used // (1024**3)}GB / {disk.total // (1024**3)}GB)")
            
            # Load average (Unix-like systems)
            if hasattr(psutil, 'getloadavg'):
                load_avg = psutil.getloadavg()
                print(f"Load Average: {load_avg[0]:.2f}, {load_avg[1]:.2f}, {load_avg[2]:.2f}")
            
        except Exception as e:
            self.logger.error(f"Error getting system information: {e}")
            print(f"Error getting system information: {e}")
    
    def _free(self, args: List[str]):
        """Show memory usage with enhanced formatting"""
        try:
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            print("Memory Information:")
            print(f"Total: {memory.total // (1024**3)}GB")
            print(f"Available: {memory.available // (1024**3)}GB")
            print(f"Used: {memory.used // (1024**3)}GB ({memory.percent}%)")
            print(f"Free: {memory.free // (1024**3)}GB")
            print(f"Swap Total: {swap.total // (1024**3)}GB")
            print(f"Swap Used: {swap.used // (1024**3)}GB ({swap.percent}%)")
            
        except Exception as e:
            self.logger.error(f"Error getting memory information: {e}")
            print(f"Error getting memory information: {e}")
    
    def _df(self, args: List[str]):
        """Show disk space usage with enhanced formatting"""
        try:
            print("Filesystem Usage:")
            print(f"{'Device':<20} {'Total':<10} {'Used':<10} {'Free':<10} {'Use%':<8} {'Mount'}")
            print("-" * 70)
            
            for partition in psutil.disk_partitions():
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    total_gb = usage.total // (1024**3)
                    used_gb = usage.used // (1024**3)
                    free_gb = usage.free // (1024**3)
                    percent = usage.percent
                    
                    print(f"{partition.device:<20} {total_gb:<10} {used_gb:<10} {free_gb:<10} {percent:<8.1f} {partition.mountpoint}")
                except PermissionError:
                    continue
                    
        except Exception as e:
            self.logger.error(f"Error getting disk information: {e}")
            print(f"Error getting disk information: {e}")
    
    # Utility commands with enhanced functionality
    def _history(self, args: List[str]):
        """Show command history with enhanced formatting"""
        try:
            if args and args[0] == 'search':
                # Search history
                if len(args) < 2:
                    print("Usage: history search <query>")
                    return
                
                query = ' '.join(args[1:])
                results = self.history_manager.search_history(query)
                
                if results:
                    print(f"History search results for '{query}':")
                    print("-" * 50)
                    for i, cmd in enumerate(results, 1):
                        print(f"{i:4d}  {cmd}")
                else:
                    print(f"No commands found matching '{query}'")
                return
            
            # Show recent history
            limit = 20
            if args and args[0].isdigit():
                limit = int(args[0])
            
            history_commands = self.history_manager.get_history(limit)
            
            if history_commands:
                print(f"Command History (showing last {len(history_commands)} commands):")
                print("-" * 50)
                for i, cmd in enumerate(history_commands, 1):
                    print(f"{i:4d}  {cmd}")
            else:
                print("No command history available")
                
        except Exception as e:
            self.logger.error(f"Error getting history: {e}")
            print(f"Error getting history: {e}")
    
    def _clear(self, args: List[str]):
        """Clear the screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def _help(self, args: List[str]):
        """Show help information with enhanced formatting"""
        if args:
            # Show help for specific command
            cmd_name = args[0].lower()
            if cmd_name in self.commands:
                cmd_info = self.commands[cmd_name]
                print(f"Command: {cmd_info.name}")
                print(f"Description: {cmd_info.description}")
                print(f"Usage: {cmd_info.usage}")
                if cmd_info.aliases:
                    print(f"Aliases: {', '.join(cmd_info.aliases)}")
            else:
                print(f"Command '{cmd_name}' not found")
        else:
            # Show all commands
            print("Enhanced Advanced Python Terminal - Available Commands:")
            print("=" * 60)
            
            categories = {
                'File Operations': [cmd for cmd in self.commands.values() if cmd.command_type == CommandType.FILE_OP and cmd.name in ['ls', 'cd', 'pwd', 'mkdir', 'rm', 'cat', 'echo', 'touch', 'cp', 'mv', 'find', 'grep', 'head', 'tail', 'wc', 'sort', 'uniq', 'diff']],
                'Text Editors': [cmd for cmd in self.commands.values() if cmd.name in ['nano', 'vi', 'vim', 'emacs']],
                'Network Commands': [cmd for cmd in self.commands.values() if cmd.name in ['ping', 'curl', 'wget']],
                'Compression': [cmd for cmd in self.commands.values() if cmd.name in ['zip', 'unzip', 'tar']],
                'System Monitoring': [cmd for cmd in self.commands.values() if cmd.command_type == CommandType.SYSTEM],
                'Utilities': [cmd for cmd in self.commands.values() if cmd.command_type == CommandType.UTILITY],
            }
            
            for category, commands in categories.items():
                print(f"\n{category}:")
                for cmd in commands:
                    print(f"  {cmd.name:<12} - {cmd.description}")
                    if cmd.aliases:
                        print(f"    Aliases: {', '.join(cmd.aliases)}")
            
            print(f"\nHistory Features:")
            print("  Enhanced command history and auto-completion!")
            print("  Features:")
            print("    - Tab completion for commands, files, and directories")
            print("    - History search with 'search <query>' or 'history search <query>'")
            print("    - Repeat commands with 'repeat' or '!!'")
            print("    - History completion with '!<partial_command>'")
            print("    - Arrow keys for history navigation")
            
            print(f"\nAI Features:")
            print("  Natural language commands supported!")
            print("  Examples:")
            print("    'create folder test'")
            print("    'move file1.txt to test'")
            print("    'list files'")
            print("    'find myfile.txt'")
    
    def _config(self, args: List[str]):
        """Manage configuration"""
        if len(args) < 2:
            print("Usage: config <get|set> <key> [value]")
            return
        
        action, key = args[0], args[1]
        
        if action == 'get':
            value = self.config.get('TERMINAL', key, 'Not found')
            print(f"{key} = {value}")
        elif action == 'set':
            if len(args) < 3:
                print("Usage: config set <key> <value>")
                return
            value = args[2]
            self.config.set('TERMINAL', key, value)
            self.config.save_config()
            print(f"Set {key} = {value}")
        else:
            print("Usage: config <get|set> <key> [value]")
    
    def _perf(self, args: List[str]):
        """Show performance statistics"""
        print("Performance Statistics:")
        print("-" * 40)
        
        for cmd, times in self.command_times.items():
            if times:
                avg_time = sum(times) / len(times)
                total_calls = self.command_counts[cmd]
                print(f"{cmd:<12} - Calls: {total_calls:4d}, Avg: {avg_time:.4f}s")
    
    def _plugins(self, args: List[str]):
        """Manage plugins"""
        action = args[0]
        
        if action == 'list':
            if self.plugin_manager.plugins:
                print("Loaded Plugins:")
                for name, info in self.plugin_manager.plugins.items():
                    print(f"  {name} - {info['metadata'].get('version', 'Unknown')}")
            else:
                print("No plugins loaded")
        else:
            print("Usage: plugins <list|load|unload> [name]")
    
    def _search_history(self, args: List[str]):
        """Search command history"""
        query = ' '.join(args)
        results = self.history_manager.search_history(query)
        
        if results:
            print(f"History search results for '{query}':")
            print("-" * 50)
            for i, cmd in enumerate(results, 1):
                print(f"{i:4d}  {cmd}")
        else:
            print(f"No commands found matching '{query}'")
    
    def _repeat(self, args: List[str]):
        """Repeat last command or command from history"""
        try:
            if not args:
                # Repeat last command
                if self.history_manager.history:
                    last_cmd = self.history_manager.history[-1]
                    print(f"Repeating: {last_cmd}")
                    self.execute_command(last_cmd)
                else:
                    print("No commands in history to repeat")
            else:
                # Repeat command by number
                try:
                    cmd_num = int(args[0])
                    if 1 <= cmd_num <= len(self.history_manager.history):
                        cmd = self.history_manager.history[cmd_num - 1]
                        print(f"Repeating command {cmd_num}: {cmd}")
                        self.execute_command(cmd)
                    else:
                        print(f"Command number {cmd_num} not found in history")
                except ValueError:
                    print("Invalid command number")
        except Exception as e:
            self.logger.error(f"Error repeating command: {e}")
            print(f"Error: {e}")
    
    def _exit(self, args: List[str]):
        """Exit the terminal"""
        print("Goodbye!")
        self.logger.info("Terminal session ended by user")
        sys.exit(0)


def main():
    """Main function with enhanced argument parsing"""
    parser = argparse.ArgumentParser(description='Enhanced Advanced Python Terminal')
    parser.add_argument('--version', action='version', version='Enhanced Terminal v2.0')
    parser.add_argument('--config', help='Configuration file path', default='terminal_config.ini')
    parser.add_argument('--log-level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'], 
                       help='Set logging level', default='INFO')
    args = parser.parse_args()
    
    # Set up terminal with configuration
    terminal = EnhancedTerminal(args.config)
    
    # Override log level if specified
    if args.log_level:
        terminal.config.set('LOGGING', 'level', args.log_level)
        terminal.setup_logging()
    
    terminal.run()


if __name__ == "__main__":
    main()
