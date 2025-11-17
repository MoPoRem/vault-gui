#!/usr/bin/env python3
"""
Test script for clipboard functionality in the Vault GUI application.

This script tests the clipboard operations to ensure they work correctly
across different field types and handle errors appropriately.
"""

import sys
import os

# Add parent directory to path to import from root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vaultv2.ssh_launcher import SSHLauncher
import pyperclip


def test_clipboard_operations():
    """Test clipboard operations with different data types."""
    print("Testing clipboard operations...")

    launcher = SSHLauncher()

    # Test data
    test_cases = [
        ("username", "testuser"),
        ("password", "complex_p@ssw0rd!"),
        ("host", "192.168.1.100"),
        ("port", "22"),
        ("special_chars", "test@domain.com:8080"),
        ("unicode", "tëst_ünïcødé"),
        ("empty", ""),
        ("spaces", "  spaced text  "),
    ]

    success_count = 0
    total_tests = len(test_cases)

    for field_name, test_value in test_cases:
        try:
            # Test copying to clipboard
            success = launcher.copy_to_clipboard(test_value)

            if success:
                # Verify the value was copied correctly
                clipboard_content = pyperclip.paste()

                if clipboard_content == test_value:
                    print(f"✓ {field_name}: Successfully copied and verified")
                    success_count += 1
                else:
                    print(f"✗ {field_name}: Copy succeeded but content mismatch")
                    print(f"  Expected: '{test_value}'")
                    print(f"  Got: '{clipboard_content}'")
            else:
                print(f"✗ {field_name}: Failed to copy to clipboard")

        except Exception as e:
            print(f"✗ {field_name}: Exception occurred - {e}")

    print(f"\nTest Results: {success_count}/{total_tests} tests passed")

    if success_count == total_tests:
        print("All clipboard tests passed! ✓")
        return True
    else:
        print("Some clipboard tests failed! ✗")
        return False


def test_error_handling():
    """Test error handling for clipboard operations."""
    print("\nTesting error handling...")

    launcher = SSHLauncher()

    # Test with None value
    try:
        result = launcher.copy_to_clipboard(None)
        if not result:
            print("✓ Correctly handled None value")
        else:
            print("✗ Should have failed with None value")
    except Exception as e:
        print(f"✓ Correctly raised exception for None value: {e}")

    # Test with very large string
    try:
        large_string = "x" * 100000  # 100KB string
        result = launcher.copy_to_clipboard(large_string)
        if result:
            print("✓ Successfully handled large string")
        else:
            print("✗ Failed to handle large string")
    except Exception as e:
        print(f"✗ Exception with large string: {e}")


if __name__ == "__main__":
    print("Vault GUI Clipboard Test Suite")
    print("=" * 40)

    # Test basic clipboard operations
    basic_tests_passed = test_clipboard_operations()

    # Test error handling
    test_error_handling()

    print("\n" + "=" * 40)
    if basic_tests_passed:
        print("Clipboard functionality is working correctly!")
        sys.exit(0)
    else:
        print("Clipboard functionality has issues that need to be addressed.")
        sys.exit(1)
