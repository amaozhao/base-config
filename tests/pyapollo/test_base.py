"""Tests for ApolloClientBase class"""

import unittest
from unittest.mock import patch

from basiconfig.pyapollo.base import ApolloClientBase


class TestApolloClientBase(unittest.TestCase):
    """Test cases for ApolloClientBase static methods"""

    def test_sign_string(self):
        """Test _sign_string method"""
        string_to_sign = "1234567890\n/configs/test-app/default/application"
        secret = "test-secret"
        
        signature = ApolloClientBase._sign_string(string_to_sign, secret)
        
        # Signature should be a base64 encoded string
        self.assertIsInstance(signature, str)
        self.assertTrue(len(signature) > 0)
        
        # Same input should produce same output (deterministic)
        signature2 = ApolloClientBase._sign_string(string_to_sign, secret)
        self.assertEqual(signature, signature2)

    def test_sign_string_different_secrets(self):
        """Test that different secrets produce different signatures"""
        string_to_sign = "1234567890\n/configs/test-app/default/application"
        
        sig1 = ApolloClientBase._sign_string(string_to_sign, "secret1")
        sig2 = ApolloClientBase._sign_string(string_to_sign, "secret2")
        
        self.assertNotEqual(sig1, sig2)

    def test_url_to_path_with_query(self):
        """Test _url_to_path_with_query method"""
        url1 = "http://localhost:8080/configs/test-app/default/application"
        result1 = ApolloClientBase._url_to_path_with_query(url1)
        self.assertEqual(result1, "/configs/test-app/default/application")
        
        url2 = "http://localhost:8080/configs/test-app/default/application?released=true"
        result2 = ApolloClientBase._url_to_path_with_query(url2)
        self.assertEqual(result2, "/configs/test-app/default/application?released=true")
        
        url3 = "http://localhost:8080"
        result3 = ApolloClientBase._url_to_path_with_query(url3)
        self.assertEqual(result3, "/")

    def test_build_http_headers(self):
        """Test _build_http_headers method"""
        client = ApolloClientBase()
        
        url = "http://localhost:8080/configs/test-app/default/application"
        app_id = "test-app"
        secret = "test-secret"
        
        headers = client._build_http_headers(url, app_id, secret)
        
        # Check required headers are present
        self.assertIn("Authorization", headers)
        self.assertIn("Timestamp", headers)
        
        # Authorization should start with "Apollo"
        self.assertTrue(headers["Authorization"].startswith("Apollo"))
        
        # Timestamp should be a valid number string
        self.assertTrue(headers["Timestamp"].isdigit())

    def test_get_local_ip_address_with_ip(self):
        """Test _get_local_ip_address when IP is provided"""
        ip = "192.168.1.100"
        result = ApolloClientBase._get_local_ip_address(ip)
        self.assertEqual(result, ip)

    def test_get_local_ip_address_without_ip(self):
        """Test _get_local_ip_address when IP is None"""
        result = ApolloClientBase._get_local_ip_address(None)
        
        # Should return either a valid IP or the fallback
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)
        
        # Should be either a valid IP format or the fallback IP
        parts = result.split(".")
        if result != "127.0.0.1":
            # If not fallback, should be valid IP-like string
            self.assertEqual(len(parts), 4)

    @patch("socket.socket")
    def test_get_local_ip_address_fallback(self, mock_socket):
        """Test _get_local_ip_address falls back to 127.0.0.1 on error"""
        # Make socket.socket raise an exception
        mock_socket.side_effect = Exception("Socket error")
        
        result = ApolloClientBase._get_local_ip_address(None)
        
        # Should return fallback IP
        self.assertEqual(result, "127.0.0.1")

    def test_write_and_read_file(self):
        """Test _write_file and _read_file methods"""
        import tempfile
        import os
        
        # Create a temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            temp_file = f.name
        
        try:
            # Test write
            content = '{"test": "data", "key": "value"}'
            ApolloClientBase._write_file(temp_file, content)
            
            # Test read
            read_content = ApolloClientBase._read_file(temp_file)
            
            self.assertEqual(content, read_content)
        finally:
            # Clean up
            if os.path.exists(temp_file):
                os.remove(temp_file)

    def test_init_cache_file_dir_path_default(self):
        """Test _init_cache_file_dir_path with default path"""
        client = ApolloClientBase()
        client._cache_file_dir_path = None
        
        client._init_cache_file_dir_path(None)
        
        # Should have set a cache directory path
        self.assertIsNotNone(client._cache_file_dir_path)
        self.assertTrue(client._cache_file_dir_path.endswith("config"))  # type: ignore

    def test_init_cache_file_dir_path_custom(self):
        """Test _init_cache_file_dir_path with custom path"""
        import tempfile
        
        with tempfile.TemporaryDirectory() as tmpdir:
            client = ApolloClientBase()
            client._cache_file_dir_path = None
            
            client._init_cache_file_dir_path(tmpdir)
            
            self.assertEqual(client._cache_file_dir_path, tmpdir)


if __name__ == "__main__":
    unittest.main()
