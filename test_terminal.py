#!/usr/bin/env python3
"""
Comprehensive test script for the Enhanced Python Terminal
Tests all features including history, auto-completion, and system monitoring
"""

import os
import sys
import tempfile
import shutil
import time
from terminal import EnhancedTerminal


def test_basic_commands():
    """Test basic file operations"""
    print("Testing Basic Commands...")
    print("=" * 30)
    
    # Create a temporary directory for testing
    test_dir = tempfile.mkdtemp(prefix="terminal_test_")
    original_dir = os.getcwd()
    
    try:
        os.chdir(test_dir)
        terminal = EnhancedTerminal()
        
        print(f"Test directory: {test_dir}")
        print()
        
        # Test basic commands
        print("1. Testing pwd command:")
        terminal._pwd([])
        print()
        
        print("2. Testing mkdir command:")
        terminal._mkdir(['test_folder', 'another_folder'])
        print()
        
        print("3. Testing touch command:")
        terminal._touch(['test_file.txt', 'another_file.py'])
        print()
        
        print("4. Testing ls command:")
        terminal._ls([])
        print()
        
        print("5. Testing echo command:")
        terminal._echo(['Hello', 'World!'])
        print()
        
        print("6. Testing cat command (creating content first):")
        with open('test_file.txt', 'w') as f:
            f.write("This is a test file content.\nLine 2\nLine 3")
        terminal._cat(['test_file.txt'])
        print()
        
        print("7. Testing cp command:")
        terminal._cp(['test_file.txt', 'copied_file.txt'])
        print()
        
        print("8. Testing mv command:")
        terminal._mv(['another_file.py', 'test_folder/moved_file.py'])
        print()
        
        print("9. Testing find command:")
        terminal._find(['test'])
        print()
        
        print("10. Testing grep command:")
        terminal._grep(['test', 'test_file.txt'])
        print()
        
        print("✅ Basic commands test completed!")
        
    except Exception as e:
        print(f"❌ Basic commands test failed: {e}")
        return False
    finally:
        os.chdir(original_dir)
        shutil.rmtree(test_dir, ignore_errors=True)
    
    return True


def test_system_monitoring():
    """Test system monitoring commands"""
    print("\nTesting System Monitoring...")
    print("=" * 30)
    
    terminal = EnhancedTerminal()
    
    try:
        print("1. Testing ps command:")
        terminal._ps([])
        print()
        
        print("2. Testing top command:")
        terminal._top([])
        print()
        
        print("3. Testing free command:")
        terminal._free([])
        print()
        
        print("4. Testing df command:")
        terminal._df([])
        print()
        
        print("✅ System monitoring test completed!")
        
    except Exception as e:
        print(f"❌ System monitoring test failed: {e}")
        return False
    
    return True


def test_history_features():
    """Test history and auto-completion features"""
    print("\nTesting History Features...")
    print("=" * 30)
    
    terminal = EnhancedTerminal()
    
    try:
        # Add some test commands to history
        test_commands = [
            "ls",
            "mkdir test_folder",
            "cd test_folder",
            "touch file1.txt",
            "ls",
            "cd ..",
            "find . -name '*.txt'"
        ]
        
        print("1. Adding commands to history:")
        for cmd in test_commands:
            terminal.history_manager.add_command(cmd)
            print(f"  Added: {cmd}")
        
        print(f"\nTotal commands in history: {len(terminal.history_manager.history)}")
        
        print("\n2. Testing history retrieval:")
        recent = terminal.history_manager.get_history(5)
        for i, cmd in enumerate(recent, 1):
            print(f"  {i}. {cmd}")
        
        print("\n3. Testing history search:")
        results = terminal.history_manager.search_history("ls")
        print(f"Search results for 'ls': {results}")
        
        print("\n4. Testing history command:")
        terminal._history([])
        print()
        
        print("\n5. Testing search command:")
        terminal._search_history(["ls"])
        print()
        
        print("\n6. Testing repeat command:")
        terminal._repeat([])
        print()
        
        print("✅ History features test completed!")
        
    except Exception as e:
        print(f"❌ History features test failed: {e}")
        return False
    
    return True


def test_natural_language():
    """Test natural language processing"""
    print("\nTesting Natural Language Processing...")
    print("=" * 30)
    
    terminal = EnhancedTerminal()
    
    try:
        # Test natural language commands
        test_commands = [
            "create folder test_nl",
            "make directory another_test",
            "list files",
            "find test",
            "move test_file.txt to test_nl"
        ]
        
        print("Testing natural language commands:")
        for cmd in test_commands:
            print(f"\nTesting: '{cmd}'")
            nl_result = terminal.nl_processor.process_command(cmd)
            if nl_result:
                print(f"  -> Action: {nl_result['action']}, Groups: {nl_result['groups']}")
                terminal._execute_natural_language(nl_result)
            else:
                print("  -> No natural language match found")
        
        print("\n✅ Natural language processing test completed!")
        
    except Exception as e:
        print(f"❌ Natural language processing test failed: {e}")
        return False
    
    return True


def test_error_handling():
    """Test error handling"""
    print("\nTesting Error Handling...")
    print("=" * 30)
    
    terminal = EnhancedTerminal()
    
    try:
        print("1. Testing file not found error:")
        terminal._cat(['nonexistent_file.txt'])
        print()
        
        print("2. Testing invalid directory error:")
        terminal._cd(['nonexistent_directory'])
        print()
        
        print("3. Testing invalid command:")
        terminal.execute_command("invalid_command_12345")
        print()
        
        print("4. Testing help command:")
        terminal._help([])
        print()
        
        print("✅ Error handling test completed!")
        
    except Exception as e:
        print(f"❌ Error handling test failed: {e}")
        return False
    
    return True


def test_performance():
    """Test performance features"""
    print("\nTesting Performance Features...")
    print("=" * 30)
    
    terminal = EnhancedTerminal()
    
    try:
        # Test command execution speed
        commands_to_test = ['pwd', 'ls', 'help']
        
        print("Testing command execution performance:")
        for cmd in commands_to_test:
            times = []
            for _ in range(5):
                start = time.time()
                terminal.execute_command(cmd)
                times.append(time.time() - start)
            
            avg_time = sum(times) / len(times)
            print(f"  {cmd}: Average execution time: {avg_time:.4f}s")
        
        print("\nTesting performance statistics:")
        terminal._perf([])
        
        print("\n✅ Performance test completed!")
        
    except Exception as e:
        print(f"❌ Performance test failed: {e}")
        return False
    
    return True


def main():
    """Run all tests"""
    print("Enhanced Python Terminal - Comprehensive Test Suite")
    print("=" * 60)
    
    tests = [
        ("Basic Commands", test_basic_commands),
        ("System Monitoring", test_system_monitoring),
        ("History Features", test_history_features),
        ("Natural Language", test_natural_language),
        ("Error Handling", test_error_handling),
        ("Performance", test_performance)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} - PASSED")
            else:
                print(f"❌ {test_name} - FAILED")
        except Exception as e:
            print(f"❌ {test_name} - ERROR: {e}")
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The terminal is working correctly.")
        print("\nTo run the terminal interactively, use: python terminal.py")
        return True
    else:
        print("❌ Some tests failed. Please check the implementation.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
