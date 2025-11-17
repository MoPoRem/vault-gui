"""
Server data operations and list management.

This module provides the ServerManager class that handles server data
operations including loading, adding, deleting, and managing server credentials.
"""

import sys
import os
from typing import List, Dict, Optional

# Add parent directory to path to import models
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tortoise import Tortoise
from tortoise.exceptions import DoesNotExist
from models import Server
from vaultv2.crypto_utils import encrypt, decrypt
from config import TORTOISE_ORM


class ServerManager:
    """Handles server data operations and list management."""

    def __init__(self, encryption_key: bytes):
        """
        Initialize server manager with encryption key.

        Args:
            encryption_key: Encryption key for server data
        """
        self.encryption_key = encryption_key
        self._initialized = False

    async def initialize_db(self):
        """Initialize database connection and schemas."""
        if not self._initialized:
            await Tortoise.init(config=TORTOISE_ORM)
            await Tortoise.generate_schemas()
            self._initialized = True

    async def close_db(self):
        """Close database connections."""
        if self._initialized:
            await Tortoise.close_connections()
            self._initialized = False

    async def load_servers(self) -> List[Dict]:
        """
        Fetch and decrypt server list.

        Returns:
            List of server data dictionaries with decrypted fields
        """
        await self.initialize_db()

        servers = await Server.all()
        server_list = []

        for server in servers:
            try:
                server_data = {
                    "id": server.id,
                    "name": server.name,  # Name is not encrypted
                    "username": decrypt(server.username, self.encryption_key),
                    "host": decrypt(server.host, self.encryption_key),
                    "port": decrypt(server.port, self.encryption_key),
                    "password": decrypt(server.password, self.encryption_key),
                }
                server_list.append(server_data)
            except Exception as e:
                # Skip servers that can't be decrypted (wrong key)
                print(f"Warning: Could not decrypt server {server.id}: {e}")
                continue

        return server_list

    async def add_server(self, server_data: Dict) -> bool:
        """
        Create new encrypted server entry.

        Args:
            server_data: Dictionary containing server details
                        (name, username, host, port, password)

        Returns:
            True if server was added successfully, False otherwise
        """
        try:
            await self.initialize_db()

            # Encrypt sensitive fields
            encrypted_username = encrypt(server_data["username"], self.encryption_key)
            encrypted_host = encrypt(server_data["host"], self.encryption_key)
            encrypted_port = encrypt(server_data["port"], self.encryption_key)
            encrypted_password = encrypt(server_data["password"], self.encryption_key)

            # Create new server record
            await Server.create(
                name=server_data["name"],
                username=encrypted_username,
                host=encrypted_host,
                port=encrypted_port,
                password=encrypted_password,
            )

            return True

        except Exception as e:
            print(f"Error adding server: {e}")
            return False

    async def delete_server(self, server_id: int) -> bool:
        """
        Remove server from database.

        Args:
            server_id: ID of server to delete

        Returns:
            True if server was deleted successfully, False otherwise
        """
        try:
            await self.initialize_db()

            server = await Server.get(id=server_id)
            await server.delete()

            return True

        except DoesNotExist:
            print(f"Server with ID {server_id} not found")
            return False
        except Exception as e:
            print(f"Error deleting server: {e}")
            return False

    async def get_server_details(self, server_id: int) -> Optional[Dict]:
        """
        Decrypt and return server details.

        Args:
            server_id: ID of server to retrieve

        Returns:
            Dictionary containing decrypted server details or None if not found
        """
        try:
            await self.initialize_db()

            server = await Server.get(id=server_id)

            server_details = {
                "id": server.id,
                "name": server.name,
                "username": decrypt(server.username, self.encryption_key),
                "host": decrypt(server.host, self.encryption_key),
                "port": decrypt(server.port, self.encryption_key),
                "password": decrypt(server.password, self.encryption_key),
            }

            return server_details

        except DoesNotExist:
            print(f"Server with ID {server_id} not found")
            return None
        except Exception as e:
            print(f"Error retrieving server details: {e}")
            return None

    async def update_server(self, server_id: int, server_data: Dict) -> bool:
        """
        Update existing server with new data.

        Args:
            server_id: ID of server to update
            server_data: Dictionary containing updated server details

        Returns:
            True if server was updated successfully, False otherwise
        """
        try:
            await self.initialize_db()

            server = await Server.get(id=server_id)

            # Update fields
            server.name = server_data["name"]
            server.username = encrypt(server_data["username"], self.encryption_key)
            server.host = encrypt(server_data["host"], self.encryption_key)
            server.port = encrypt(server_data["port"], self.encryption_key)
            server.password = encrypt(server_data["password"], self.encryption_key)

            await server.save()

            return True

        except DoesNotExist:
            print(f"Server with ID {server_id} not found")
            return False
        except Exception as e:
            print(f"Error updating server: {e}")
            return False

    async def get_server_by_name(self, name: str) -> Optional[Server]:
        """
        Get server by name for uniqueness validation.

        Args:
            name: Server name to search for

        Returns:
            Server object if found, None otherwise
        """
        try:
            await self.initialize_db()
            server = await Server.filter(name=name).first()
            return server
        except Exception as e:
            print(f"Error searching for server by name: {e}")
            return None

    def refresh_list(self):
        """
        Update server list display.

        Note: This method is intended to be called by GUI components
        to trigger a refresh of the server list display. The actual
        refresh logic will be implemented in the GUI components.
        """
        # This method serves as a placeholder for GUI refresh operations
        # The actual implementation will depend on the GUI framework
        pass
