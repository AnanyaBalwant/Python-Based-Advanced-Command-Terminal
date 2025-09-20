#!/usr/bin/env python3
"""
Example plugin for the Enhanced Terminal
Demonstrates how to create custom commands and extend terminal functionality
"""

from terminal_enhanced import CommandInfo, CommandType
from typing import List
import os
import json
import datetime


def weather_command(args: List[str]):
    """Mock weather command - in a real implementation, this would call a weather API"""
    location = args[0] if args else "current location"
    print(f"Weather for {location}:")
    print("  Temperature: 72°F")
    print("  Condition: Sunny")
    print("  Humidity: 45%")
    print("  Wind: 5 mph NW")


def todo_command(args: List[str]):
    """Simple todo list management"""
    todo_file = "todos.json"
    
    if not args:
        # List todos
        if os.path.exists(todo_file):
            with open(todo_file, 'r') as f:
                todos = json.load(f)
            print("Todo List:")
            for i, todo in enumerate(todos, 1):
                status = "✓" if todo.get('completed', False) else "○"
                print(f"  {i}. {status} {todo['text']}")
        else:
            print("No todos found. Add one with: todo add <text>")
    
    elif args[0] == 'add':
        # Add todo
        if len(args) < 2:
            print("Usage: todo add <text>")
            return
        
        text = ' '.join(args[1:])
        todo = {
            'text': text,
            'created': datetime.datetime.now().isoformat(),
            'completed': False
        }
        
        todos = []
        if os.path.exists(todo_file):
            with open(todo_file, 'r') as f:
                todos = json.load(f)
        
        todos.append(todo)
        
        with open(todo_file, 'w') as f:
            json.dump(todos, f, indent=2)
        
        print(f"Added todo: {text}")
    
    elif args[0] == 'complete':
        # Complete todo
        if len(args) < 2:
            print("Usage: todo complete <number>")
            return
        
        try:
            index = int(args[1]) - 1
            if os.path.exists(todo_file):
                with open(todo_file, 'r') as f:
                    todos = json.load(f)
                
                if 0 <= index < len(todos):
                    todos[index]['completed'] = True
                    with open(todo_file, 'w') as f:
                        json.dump(todos, f, indent=2)
                    print(f"Completed todo: {todos[index]['text']}")
                else:
                    print("Invalid todo number")
            else:
                print("No todos found")
        except ValueError:
            print("Invalid todo number")
    
    else:
        print("Usage: todo [add <text>|complete <number>]")


def calc_command(args: List[str]):
    """Simple calculator command"""
    if not args:
        print("Usage: calc <expression>")
        print("Example: calc 2 + 3 * 4")
        return
    
    try:
        expression = ' '.join(args)
        # Simple evaluation - in production, use a proper math parser
        result = eval(expression)
        print(f"{expression} = {result}")
    except Exception as e:
        print(f"Error calculating: {e}")


def time_command(args: List[str]):
    """Show current time and date"""
    now = datetime.datetime.now()
    print(f"Current time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Timezone: {now.astimezone().tzinfo}")
    print(f"Day of week: {now.strftime('%A')}")


# Plugin commands definition
PLUGIN_COMMANDS = [
    CommandInfo('weather', 'Get weather information', 'weather [location]', 
                CommandType.PLUGIN, weather_command, ['wthr'], 0, 1),
    CommandInfo('todo', 'Manage todo list', 'todo [add <text>|complete <number>]', 
                CommandType.PLUGIN, todo_command, ['tasks'], 0, -1),
    CommandInfo('calc', 'Simple calculator', 'calc <expression>', 
                CommandType.PLUGIN, calc_command, ['calculate'], 1, -1, True),
    CommandInfo('time', 'Show current time', 'time', 
                CommandType.PLUGIN, time_command, ['date'], 0, 0),
]

# Plugin metadata
PLUGIN_METADATA = {
    'name': 'Example Plugin',
    'version': '1.0.0',
    'author': 'Terminal Developer',
    'description': 'Example plugin with weather, todo, calculator, and time commands',
    'commands': len(PLUGIN_COMMANDS)
}
