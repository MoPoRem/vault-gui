#!/usr/bin/env python3
"""
Simple cross-platform test for Vault GUI application.
"""

import platform
import subprocess
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from vaultv2.ssh_launcher import SSHLauncher

    print("✓ SSH Launcher imported successfully")
except ImportError as e:
    print(f"✗ Failed to import SSH Launcher: {e}")
    sys.exit(1)


def test_platform_detection():
    """Test platform detection."""
    print(f"Platform: {platform.system()}")
    print(f"Release: {platform.release()}")
    print(f"Python: {platform.python_version()}")

    launcher = SSHLauncher()
    print(f"Detected platform: {launcher.platform}")

    return True


def test_windows_compatibility():
    """Test Windows-specific functionality."""
    if platform.system() != "Windows":
        print("⚠ Skipping Windows tests on non-Windows platform")
        return True

    print("\n--- Testing Windows Compatibility ---")

    # Test CMD
    try:
        result = subprocess.run(
            ["cmd", "/c", "echo", "test"],
            capture_output=True,
            timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if result.returncode == 0:
            print("✓ CMD available")
        else:
            print("✗ CMD not working")
    except Exception as e:
        print(f"✗ CMD test failed: {e}")

    # Test PowerShell
    try:
        result = subprocess.run(
            ["powershell", "-Command", "Write-Output 'test'"],
            capture_output=True,
            timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if result.returncode == 0:
            print("✓ PowerShell available")
        else:
            print("✗ PowerShell not working")
    except Exception as e:
        print(f"✗ PowerShell test failed: {e}")

    # Test SSH clients
    launcher = SSHLauncher()
    clients = launcher.get_available_ssh_clients()
    print(f"✓ Available SSH clients: {clients}")

    return True


def test_clipboard():
    """Test clipboard functionality."""
    print("\n--- Testing Clipboard ---")

    launcher = SSHLauncher()

    test_text = "test_clipboard_content"
    success = launcher.copy_to_clipboard(test_text)

    if success:
        print("✓ Clipboard operation successful")
        return True
    else:
        print("✗ Clipboard operation failed")
        return False


def main():
    """Run simple cross-platform tests."""
    print("🔧 Simple Cross-Platform Test")
    print("=" * 40)

    tests = [
        test_platform_detection(),
        test_windows_compatibility(),
        test_clipboard(),
    ]

    passed = sum(1 for test in tests if test)
    total = len(tests)

    print(f"\nResults: {passed}/{total} tests passed")

    if passed == total:
        print("✅ All tests passed!")
        return True
    else:
        print("❌ Some tests failed!")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
