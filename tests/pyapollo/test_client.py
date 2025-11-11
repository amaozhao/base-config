"""Tests for ApolloClient (synchronous) class"""

import unittest
import time
from unittest.mock import patch, MagicMock

from basiconfig.pyapollo.client import ApolloClient


class TestApolloClient(unittest.TestCase):
    """Test cases for synchronous ApolloClient"""

    def setUp(self):
        """Set up test fixtures"""
        self.meta_server_address = "http://localhost:8080"
        self.app_id = "test-app"

    @patch("basiconfig.pyapollo.client.requests.get")
    def test_client_initialization_with_parameters(self, mock_get):
        """Test ApolloClient initialization with direct parameters"""
        # Mock the config server discovery
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"homepageUrl": "http://localhost:8080"}
        ]
        mock_get.return_value = mock_response
        
        client = ApolloClient(
            meta_server_address=self.meta_server_address,
            app_id=self.app_id,
            cluster="default",
            env="DEV",
            namespaces=["application"]
        )
        
        self.assertEqual(client._meta_server_address, self.meta_server_address)
        self.assertEqual(client._app_id, self.app_id)
        self.assertEqual(client._cluster, "default")

    @patch("basiconfig.pyapollo.client.requests.get")
    def test_singleton_pattern(self, mock_get):
        """Test that ApolloClient implements singleton pattern"""
        # Mock the config server discovery
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"homepageUrl": "http://localhost:8080"}
        ]
        mock_get.return_value = mock_response
        
        client1 = ApolloClient(
            meta_server_address=self.meta_server_address,
            app_id=self.app_id
        )
        client2 = ApolloClient(
            meta_server_address=self.meta_server_address,
            app_id=self.app_id
        )
        
        # Should be the same instance
        self.assertIs(client1, client2)

    @patch("basiconfig.pyapollo.client.requests.get")
    def test_get_value(self, mock_get):
        """Test get_value method"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"homepageUrl": "http://localhost:8080"}
        ]
        mock_get.return_value = mock_response
        
        client = ApolloClient(
            meta_server_address=self.meta_server_address,
            app_id=self.app_id
        )
        
        # Manually set cache for testing
        client._cache["application"] = {
            "db.url": "jdbc:mysql://localhost:3306/test",
            "db.user": "root"
        }
        
        # Test get existing value
        value = client.get_value("db.url", namespace="application")
        self.assertEqual(value, "jdbc:mysql://localhost:3306/test")
        
        # Test get non-existing value with default
        value = client.get_value("non-existing", default_val="default", namespace="application")
        self.assertEqual(value, "default")

    @patch("basiconfig.pyapollo.client.requests.get")
    def test_get_json_value(self, mock_get):
        """Test get_json_value method"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"homepageUrl": "http://localhost:8080"}
        ]
        mock_get.return_value = mock_response
        
        client = ApolloClient(
            meta_server_address=self.meta_server_address,
            app_id=self.app_id
        )
        
        # Manually set cache with JSON value
        client._cache["application"] = {
            "server.config": '{"port": 8080, "host": "localhost"}'
        }
        
        # Test get JSON value
        json_value = client.get_json_value("server.config", namespace="application")
        self.assertIsInstance(json_value, dict)
        self.assertEqual(json_value["port"], 8080)
        self.assertEqual(json_value["host"], "localhost")

    @patch("basiconfig.pyapollo.client.requests.get")
    def test_polling_thread_lifecycle(self, mock_get):
        """Test polling thread start and stop"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"homepageUrl": "http://localhost:8080"}
        ]
        mock_get.return_value = mock_response
        
        client = ApolloClient(
            meta_server_address=self.meta_server_address,
            app_id=self.app_id,
            cycle_time=1
        )
        
        # Stop polling thread
        client.stop_polling_thread()
        
        # Wait a bit for thread to stop
        time.sleep(0.5)

    @patch("basiconfig.pyapollo.client.requests.get")
    def test_update_cache(self, mock_get):
        """Test update_cache method"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"homepageUrl": "http://localhost:8080"}
        ]
        mock_get.return_value = mock_response
        
        client = ApolloClient(
            meta_server_address=self.meta_server_address,
            app_id=self.app_id
        )
        
        # Update cache
        new_config = {"key1": "value1", "key2": "value2"}
        client.update_cache("application", new_config)
        
        # Verify cache was updated
        self.assertEqual(client._cache["application"], new_config)


if __name__ == "__main__":
    unittest.main()
