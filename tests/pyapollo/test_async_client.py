"""Tests for AsyncApolloClient (asynchronous) class"""

import unittest
from unittest.mock import patch, AsyncMock, MagicMock

from basiconfig.pyapollo.async_client import AsyncApolloClient


class TestAsyncApolloClient(unittest.IsolatedAsyncioTestCase):
    """Test cases for asynchronous AsyncApolloClient"""

    def setUp(self):
        """Set up test fixtures"""
        self.meta_server_address = "http://localhost:8080"
        self.app_id = "test-app"

    @patch("basiconfig.pyapollo.async_client.httpx.AsyncClient")
    async def test_client_initialization_with_parameters(self, mock_client_class):
        """Test AsyncApolloClient initialization with direct parameters"""
        mock_client = AsyncMock()
        mock_client_class.return_value = mock_client
        
        # Mock the config server response
        service_response = MagicMock()
        service_response.status_code = 200
        service_response.json.return_value = [
            {"homepageUrl": "http://localhost:8080"}
        ]
        
        config_response = MagicMock()
        config_response.status_code = 200
        config_response.json.return_value = {
            "configurations": {},
            "releaseKey": "test-key"
        }
        
        # Mock get method to return responses directly
        async def mock_get(*args, **kwargs):
            if "services/config" in args[0]:
                return service_response
            else:
                return config_response
        
        mock_client.get.side_effect = mock_get
        
        client = AsyncApolloClient(
            meta_server_address=self.meta_server_address,
            app_id=self.app_id,
            cluster="default",
            env="DEV",
            namespaces=["application"]
        )
        
        self.assertEqual(client._meta_server_address, self.meta_server_address)
        self.assertEqual(client._app_id, self.app_id)
        self.assertEqual(client._cluster, "default")

    @patch("basiconfig.pyapollo.async_client.httpx.AsyncClient")
    async def test_async_context_manager(self, mock_client_class):
        """Test AsyncApolloClient as async context manager"""
        mock_client = AsyncMock()
        mock_client_class.return_value = mock_client
        
        # Create proper mock responses with MagicMock (not AsyncMock) for response objects
        service_response = MagicMock()
        service_response.status_code = 200
        service_response.json.return_value = [
            {"homepageUrl": "http://localhost:8080"}
        ]
        
        config_response = MagicMock()
        config_response.status_code = 200
        config_response.json.return_value = {
            "appId": self.app_id,
            "cluster": "default",
            "namespaceName": "application",
            "configurations": {}
        }
        
        # Mock get method to return responses directly (not wrapped in async)
        async def mock_get(*args, **kwargs):
            # Return different responses based on URL
            if "services/config" in args[0]:
                return service_response
            else:
                return config_response
        
        mock_client.get.side_effect = mock_get
        
        async with AsyncApolloClient(
            meta_server_address=self.meta_server_address,
            app_id=self.app_id
        ) as client:
            self.assertIsNotNone(client)
            self.assertEqual(client._meta_server_address, self.meta_server_address)
        
        # Verify session was closed
        mock_client.aclose.assert_called()

    @patch("basiconfig.pyapollo.async_client.httpx.AsyncClient")
    async def test_get_value(self, mock_client_class):
        """Test async get_value method"""
        mock_client = AsyncMock()
        mock_client_class.return_value = mock_client
        
        client = AsyncApolloClient(
            meta_server_address=self.meta_server_address,
            app_id=self.app_id
        )
        
        # Manually set cache for testing
        client._cache["application"] = {
            "db.url": "jdbc:mysql://localhost:3306/test",
            "db.user": "root"
        }
        
        # Test get existing value
        value = await client.get_value("db.url", namespace="application")
        self.assertEqual(value, "jdbc:mysql://localhost:3306/test")
        
        # Test get non-existing value with default
        value = await client.get_value("non-existing", default_val="default", namespace="application")
        self.assertEqual(value, "default")

    @patch("basiconfig.pyapollo.async_client.httpx.AsyncClient")
    async def test_get_json_value(self, mock_client_class):
        """Test async get_json_value method"""
        mock_client = AsyncMock()
        mock_client_class.return_value = mock_client
        
        client = AsyncApolloClient(
            meta_server_address=self.meta_server_address,
            app_id=self.app_id
        )
        
        # Manually set cache with JSON value
        client._cache["application"] = {
            "server.config": '{"port": 8080, "host": "localhost"}'
        }
        
        # Test get JSON value
        json_value = await client.get_json_value("server.config", namespace="application")
        self.assertIsInstance(json_value, dict)
        self.assertEqual(json_value["port"], 8080)
        self.assertEqual(json_value["host"], "localhost")

    @patch("basiconfig.pyapollo.async_client.httpx.AsyncClient")
    async def test_update_cache(self, mock_client_class):
        """Test async update_cache method"""
        mock_client = AsyncMock()
        mock_client_class.return_value = mock_client
        
        client = AsyncApolloClient(
            meta_server_address=self.meta_server_address,
            app_id=self.app_id
        )
        
        # Update cache
        new_config = {"key1": "value1", "key2": "value2"}
        await client.update_cache("application", new_config)
        
        # Verify cache was updated
        self.assertEqual(client._cache["application"], new_config)

    @patch("basiconfig.pyapollo.async_client.httpx.AsyncClient")
    async def test_polling_lifecycle(self, mock_client_class):
        """Test async polling start and stop"""
        mock_client = AsyncMock()
        mock_client_class.return_value = mock_client
        
        service_response = MagicMock()
        service_response.status_code = 200
        service_response.json.return_value = [
            {"homepageUrl": "http://localhost:8080"}
        ]
        
        config_response = MagicMock()
        config_response.status_code = 200
        config_response.json.return_value = {
            "configurations": {},
            "releaseKey": "test-key"
        }
        
        # Mock get method to return responses directly
        async def mock_get(*args, **kwargs):
            if "services/config" in args[0]:
                return service_response
            else:
                return config_response
        
        mock_client.get.side_effect = mock_get
        
        client = AsyncApolloClient(
            meta_server_address=self.meta_server_address,
            app_id=self.app_id,
            cycle_time=1
        )
        
        # Start polling
        await client.start_polling()
        
        # Stop polling
        await client.stop_polling()
        
        # Verify polling task is None
        self.assertIsNone(client._polling_task)

    @patch("basiconfig.pyapollo.async_client.httpx.AsyncClient")
    async def test_local_cache_file_operations(self, mock_client_class):
        """Test async local cache file operations"""
        import tempfile
        import os
        
        mock_client = AsyncMock()
        mock_client_class.return_value = mock_client
        
        with tempfile.TemporaryDirectory() as tmpdir:
            client = AsyncApolloClient(
                meta_server_address=self.meta_server_address,
                app_id=self.app_id,
                cache_file_dir_path=tmpdir
            )
            
            # Test update local file cache
            data = {"key1": "value1", "key2": "value2"}
            await client.update_local_file_cache("test-key", data, "application")
            
            # Verify file was written
            cache_file = os.path.join(
                tmpdir,
                f"{self.app_id}_configuration_application.txt"
            )
            self.assertTrue(os.path.exists(cache_file))
            
            # Test get local file cache
            cached_data = await client.get_local_file_cache("application")
            self.assertEqual(cached_data, data)


if __name__ == "__main__":
    unittest.main()
