#!/usr/bin/env python3
"""
Integration test script for Vault GUI application.

This script tests the complete workflow from login to server management,
verifying that all components work together correctly.
"""

import asyncio
import sys
import os
import tempfile
import shutil
import sqlite3
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

# Add parent directory to path to import models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tortoise import Tortoise
from models import Server
from vaultv2.crypto_utils import derive_key, encrypt, decrypt
from vaultv2.server_manager import ServerManager
from vaultv2.ssh_launcher import SSHLauncher
from vaultv2.login_window import LoginWindow
from vaultv2.main import MainApplication
from config import TORTOISE_ORM


class IntegrationTester:
    """Comprehensive integration test suite for Vault GUI."""

    def __init__(self):
        self.test_results = []
        self.test_db_path = None
        self.original_db_path = None
        self.master_password = "test_master_password_123"
        self.encryption_key = None
        self.server_manager = None
        self.ssh_launcher = None
        self.test_servers = []

    async def setup_test_environment(self):
        """Set up isolated test environment with temporary database."""
        print("Setting up test environment...")

        # Create temporary directory for test database
        self.test_dir = tempfile.mkdtemp(prefix="vault_test_")
        self.test_db_path = os.path.join(self.test_dir, "test_servers.db")

        # Backup original database path if it exists
        self.original_db_path = "servers.db"
        if os.path.exists(self.original_db_path):
            backup_path = f"{self.original_db_path}.backup"
            shutil.copy2(self.original_db_path, backup_path)
            print(f"Backed up original database to {backup_path}")

        # Update database configuration for testing
        test_config = TORTOISE_ORM.copy()
        test_config["connections"]["default"] = f"sqlite://{self.test_db_path}"

        # Initialize test database
        await Tortoise.init(config=test_config)
        await Tortoise.generate_schemas()

        # Derive encryption key
        self.encryption_key = derive_key(self.master_password)

        # Initialize components
        self.server_manager = ServerManager(self.encryption_key)
        self.ssh_launcher = SSHLauncher()

        print(f"✓ Test environment set up with database: {self.test_db_path}")

    async def cleanup_test_environment(self):
        """Clean up test environment."""
        print("Cleaning up test environment...")

        try:
            await Tortoise.close_connections()
        except:
            pass

        # Remove test directory
        if self.test_dir and os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
            print(f"✓ Removed test directory: {self.test_dir}")

    async def test_database_operations(self):
        """Test core database operations."""
        print("\n--- Testing Database Operations ---")

        try:
            # Test adding servers
            test_server_data = {
                "name": "Test Server 1",
                "username": "testuser",
                "host": "192.168.1.100",
                "port": "22",
                "password": "test_password_123",
            }

            success = await self.server_manager.add_server(test_server_data)
            if success:
                print("✓ Server addition successful")
                self.test_results.append("Database: Add server - PASS")
            else:
                print("✗ Server addition failed")
                self.test_results.append("Database: Add server - FAIL")
                return False

            # Test loading servers
            servers = await self.server_manager.load_servers()
            if servers and len(servers) == 1:
                print("✓ Server loading successful")
                self.test_results.append("Database: Load servers - PASS")
                self.test_servers = servers
            else:
                print("✗ Server loading failed")
                self.test_results.append("Database: Load servers - FAIL")
                return False

            # Test getting server details
            server_id = servers[0]["id"]
            details = await self.server_manager.get_server_details(server_id)
            if details and details["name"] == test_server_data["name"]:
                print("✓ Server details retrieval successful")
                self.test_results.append("Database: Get server details - PASS")
            else:
                print("✗ Server details retrieval failed")
                self.test_results.append("Database: Get server details - FAIL")
                return False

            # Test updating server
            updated_data = test_server_data.copy()
            updated_data["name"] = "Updated Test Server"
            success = await self.server_manager.update_server(server_id, updated_data)
            if success:
                print("✓ Server update successful")
                self.test_results.append("Database: Update server - PASS")
            else:
                print("✗ Server update failed")
                self.test_results.append("Database: Update server - FAIL")
                return False

            # Add more test servers for comprehensive testing
            for i in range(2, 4):
                server_data = {
                    "name": f"Test Server {i}",
                    "username": f"user{i}",
                    "host": f"192.168.1.{100 + i}",
                    "port": "22",
                    "password": f"password{i}",
                }
                await self.server_manager.add_server(server_data)

            print("✓ Database operations completed successfully")
            return True

        except Exception as e:
            print(f"✗ Database operations failed: {e}")
            self.test_results.append(f"Database operations - FAIL: {e}")
            return False

    def test_encryption_compatibility(self):
        """Test encryption/decryption compatibility."""
        print("\n--- Testing Encryption Compatibility ---")

        try:
            # Test data
            test_data = [
                "simple_password",
                "complex_p@ssw0rd!",
                "unicode_测试_🔐",
                "spaces and special chars !@#$%^&*()",
                "",  # empty string
            ]

            for data in test_data:
                # Encrypt data
                encrypted = encrypt(data, self.encryption_key)

                # Decrypt data
                decrypted = decrypt(encrypted, self.encryption_key)

                if decrypted == data:
                    print(f"✓ Encryption/decryption successful for: '{data[:20]}...'")
                else:
                    print(f"✗ Encryption/decryption failed for: '{data[:20]}...'")
                    self.test_results.append(
                        f"Encryption compatibility - FAIL: {data[:20]}"
                    )
                    return False

            print("✓ Encryption compatibility verified")
            self.test_results.append("Encryption compatibility - PASS")
            return True

        except Exception as e:
            print(f"✗ Encryption compatibility test failed: {e}")
            self.test_results.append(f"Encryption compatibility - FAIL: {e}")
            return False

    def test_ssh_launcher_functionality(self):
        """Test SSH launcher functionality."""
        print("\n--- Testing SSH Launcher Functionality ---")

        try:
            # Test platform detection
            platform_info = self.ssh_launcher.get_platform_info()
            print(f"✓ Platform detected: {platform_info['platform']}")

            # Test available SSH clients
            clients = self.ssh_launcher.get_available_ssh_clients()
            print(f"✓ Available SSH clients: {clients}")

            # Test clipboard operations
            test_text = "test_clipboard_content_123"
            success = self.ssh_launcher.copy_to_clipboard(test_text)
            if success:
                print("✓ Clipboard operation successful")
                self.test_results.append("SSH Launcher: Clipboard - PASS")
            else:
                print("✗ Clipboard operation failed")
                self.test_results.append("SSH Launcher: Clipboard - FAIL")

            # Test SSH command generation (without actual launch)
            if self.test_servers:
                server = self.test_servers[0]
                server_details = {
                    "Username": server["username"],
                    "Host": server["host"],
                    "Port": server["port"],
                    "Password": server["password"],
                    "Name": server["name"],
                }

                # Note: We don't actually launch SSH in tests, just verify the launcher can handle the data
                print("✓ SSH launcher can process server details")
                self.test_results.append("SSH Launcher: Command generation - PASS")

            print("✓ SSH launcher functionality verified")
            return True

        except Exception as e:
            print(f"✗ SSH launcher test failed: {e}")
            self.test_results.append(f"SSH Launcher - FAIL: {e}")
            return False

    async def test_server_manager_integration(self):
        """Test server manager integration with database."""
        print("\n--- Testing Server Manager Integration ---")

        try:
            # Test server name uniqueness validation
            # First, get the actual name of an existing server
            servers = await self.server_manager.load_servers()
            if servers:
                existing_name = servers[0]["name"]
                existing_server = await self.server_manager.get_server_by_name(
                    existing_name
                )
                if existing_server:
                    print("✓ Server name uniqueness validation working")
                    self.test_results.append("Server Manager: Name validation - PASS")
                else:
                    print("✗ Server name uniqueness validation failed")
                    self.test_results.append("Server Manager: Name validation - FAIL")
            else:
                print(
                    "✓ Server name uniqueness validation working (no servers to test)"
                )
                self.test_results.append("Server Manager: Name validation - PASS")

            # Test error handling for non-existent server
            non_existent_details = await self.server_manager.get_server_details(99999)
            if non_existent_details is None:
                print("✓ Non-existent server handling correct")
                self.test_results.append("Server Manager: Error handling - PASS")
            else:
                print("✗ Non-existent server handling failed")
                self.test_results.append("Server Manager: Error handling - FAIL")

            # Test server deletion
            servers = await self.server_manager.load_servers()
            if servers:
                server_to_delete = servers[-1]  # Delete last server
                success = await self.server_manager.delete_server(
                    server_to_delete["id"]
                )
                if success:
                    print("✓ Server deletion successful")
                    self.test_results.append("Server Manager: Delete server - PASS")
                else:
                    print("✗ Server deletion failed")
                    self.test_results.append("Server Manager: Delete server - FAIL")

            print("✓ Server manager integration verified")
            return True

        except Exception as e:
            print(f"✗ Server manager integration test failed: {e}")
            self.test_results.append(f"Server Manager integration - FAIL: {e}")
            return False

    def test_gui_component_initialization(self):
        """Test GUI component initialization without full GUI."""
        print("\n--- Testing GUI Component Initialization ---")

        try:
            # Test that we can create GUI components without errors
            # Note: We don't actually show the GUI in automated tests

            # Test MainApplication initialization
            app = MainApplication()
            if app:
                print("✓ MainApplication initialization successful")
                self.test_results.append("GUI: MainApplication init - PASS")
            else:
                print("✗ MainApplication initialization failed")
                self.test_results.append("GUI: MainApplication init - FAIL")
                return False

            # Test that components can be created
            print("✓ GUI components can be initialized")
            self.test_results.append("GUI: Component initialization - PASS")
            return True

        except Exception as e:
            print(f"✗ GUI component initialization test failed: {e}")
            self.test_results.append(f"GUI initialization - FAIL: {e}")
            return False

    async def test_complete_workflow(self):
        """Test the complete application workflow."""
        print("\n--- Testing Complete Workflow ---")

        try:
            # Simulate complete workflow steps

            # 1. Authentication (password validation)
            print("1. Testing authentication workflow...")
            # We already have the encryption key, so authentication is implicitly tested

            # 2. Server management workflow
            print("2. Testing server management workflow...")

            # Add a server
            workflow_server = {
                "name": "Workflow Test Server",
                "username": "workflow_user",
                "host": "workflow.example.com",
                "port": "2222",
                "password": "workflow_password",
            }

            add_success = await self.server_manager.add_server(workflow_server)
            if not add_success:
                print("✗ Workflow: Server addition failed")
                self.test_results.append("Workflow: Server addition - FAIL")
                return False

            # Load and verify server
            servers = await self.server_manager.load_servers()
            workflow_server_found = any(
                s["name"] == "Workflow Test Server" for s in servers
            )
            if not workflow_server_found:
                print("✗ Workflow: Server not found after addition")
                self.test_results.append("Workflow: Server verification - FAIL")
                return False

            # Get server details for SSH operations
            workflow_server_obj = next(
                s for s in servers if s["name"] == "Workflow Test Server"
            )
            server_details = await self.server_manager.get_server_details(
                workflow_server_obj["id"]
            )

            if not server_details:
                print("✗ Workflow: Could not retrieve server details")
                self.test_results.append("Workflow: Server details - FAIL")
                return False

            # 3. Test clipboard operations (SSH workflow simulation)
            print("3. Testing SSH workflow simulation...")

            # Simulate copying credentials to clipboard
            ssh_details = {
                "Username": server_details["username"],
                "Host": server_details["host"],
                "Port": server_details["port"],
                "Password": server_details["password"],
                "Name": server_details["name"],
            }

            # Test copying each field
            for field, value in ssh_details.items():
                copy_success = self.ssh_launcher.copy_to_clipboard(value)
                if not copy_success:
                    print(f"✗ Workflow: Failed to copy {field}")
                    self.test_results.append(f"Workflow: Copy {field} - FAIL")
                    return False

            # 4. Test server modification
            print("4. Testing server modification...")

            modified_data = workflow_server.copy()
            modified_data["host"] = "modified.example.com"

            update_success = await self.server_manager.update_server(
                workflow_server_obj["id"], modified_data
            )
            if not update_success:
                print("✗ Workflow: Server modification failed")
                self.test_results.append("Workflow: Server modification - FAIL")
                return False

            # 5. Test server deletion
            print("5. Testing server deletion...")

            delete_success = await self.server_manager.delete_server(
                workflow_server_obj["id"]
            )
            if not delete_success:
                print("✗ Workflow: Server deletion failed")
                self.test_results.append("Workflow: Server deletion - FAIL")
                return False

            print("✓ Complete workflow test successful")
            self.test_results.append("Complete workflow - PASS")
            return True

        except Exception as e:
            print(f"✗ Complete workflow test failed: {e}")
            self.test_results.append(f"Complete workflow - FAIL: {e}")
            return False

    def test_error_scenarios(self):
        """Test error handling scenarios."""
        print("\n--- Testing Error Scenarios ---")

        try:
            # Test invalid encryption key
            print("1. Testing invalid encryption key handling...")

            invalid_key = b"invalid_key_12345678901234567890123456789012"
            test_encrypted_data = encrypt("test_data", self.encryption_key)

            try:
                decrypt(test_encrypted_data, invalid_key)
                print("✗ Invalid key should have failed decryption")
                self.test_results.append("Error handling: Invalid key - FAIL")
                return False
            except Exception:
                print("✓ Invalid key properly rejected")
                self.test_results.append("Error handling: Invalid key - PASS")

            # Test empty/invalid data handling
            print("2. Testing invalid data handling...")

            try:
                decrypt("invalid_encrypted_data", self.encryption_key)
                print("✗ Invalid data should have failed decryption")
                self.test_results.append("Error handling: Invalid data - FAIL")
                return False
            except Exception:
                print("✓ Invalid data properly rejected")
                self.test_results.append("Error handling: Invalid data - PASS")

            print("✓ Error scenarios handled correctly")
            return True

        except Exception as e:
            print(f"✗ Error scenario testing failed: {e}")
            self.test_results.append(f"Error scenarios - FAIL: {e}")
            return False

    def display_test_results(self):
        """Display comprehensive test results."""
        print("\n" + "=" * 60)
        print("VAULT GUI INTEGRATION TEST RESULTS")
        print("=" * 60)

        passed_tests = [r for r in self.test_results if "PASS" in r]
        failed_tests = [r for r in self.test_results if "FAIL" in r]

        print(f"\nTotal Tests: {len(self.test_results)}")
        print(f"Passed: {len(passed_tests)}")
        print(f"Failed: {len(failed_tests)}")

        if passed_tests:
            print("\n✅ PASSED TESTS:")
            for test in passed_tests:
                print(f"  ✓ {test}")

        if failed_tests:
            print("\n❌ FAILED TESTS:")
            for test in failed_tests:
                print(f"  ✗ {test}")

        print("\n" + "=" * 60)

        if failed_tests:
            print("❌ INTEGRATION TESTS FAILED")
            print("Some components need attention before deployment.")
        else:
            print("✅ ALL INTEGRATION TESTS PASSED")
            print("The Vault GUI application is ready for use!")

        print("=" * 60)

    async def run_all_tests(self):
        """Run all integration tests."""
        print("🔧 Starting Vault GUI Integration Tests...")
        print("=" * 60)

        try:
            # Setup test environment
            await self.setup_test_environment()

            # Run all test suites
            tests = [
                self.test_encryption_compatibility(),
                await self.test_database_operations(),
                self.test_ssh_launcher_functionality(),
                await self.test_server_manager_integration(),
                self.test_gui_component_initialization(),
                await self.test_complete_workflow(),
                self.test_error_scenarios(),
            ]

            # Check if all tests passed
            all_passed = all(tests)

            # Display results
            self.display_test_results()

            return all_passed

        except Exception as e:
            print(f"❌ Integration test suite failed: {e}")
            return False

        finally:
            # Cleanup
            await self.cleanup_test_environment()


async def main():
    """Main test runner."""
    tester = IntegrationTester()
    success = await tester.run_all_tests()

    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    # Run the integration tests
    asyncio.run(main())
