"""Tests for ApolloSettingsConfig class"""

import os
import tempfile

import pytest
from pydantic import ValidationError

from basiconfig.pyapollo.settings import ApolloSettingsConfig


class TestApolloSettingsConfig:
    """Test cases for ApolloSettingsConfig"""

    def test_settings_with_required_parameters(self):
        """Test settings initialization with required parameters"""
        config = ApolloSettingsConfig(
            meta_server_address="http://localhost:8080",
            app_id="test-app",
            _env_file=None
        )

        assert config.meta_server_address == "http://localhost:8080"
        assert config.app_id == "test-app"
        assert config.cluster == "default"
        assert config.env == "DEV"
        assert config.using_app_secret is False
        assert config.app_secret is None

    def test_settings_with_all_parameters(self):
        """Test settings initialization with all parameters"""
        config = ApolloSettingsConfig(
            meta_server_address="http://localhost:8080",
            app_id="test-app",
            using_app_secret=True,
            app_secret="test-secret",
            cluster="production",
            env="PROD",
            namespaces=["application", "common"],
            ip="192.168.1.100",
            timeout=20,
            cycle_time=60,
            cache_file_dir_path="/tmp/cache",
            _env_file=None
        )

        assert config.meta_server_address == "http://localhost:8080"
        assert config.app_id == "test-app"
        assert config.using_app_secret is True
        assert config.app_secret == "test-secret"
        assert config.cluster == "production"
        assert config.env == "PROD"
        assert config.namespaces == ["application", "common"]
        assert config.ip == "192.168.1.100"
        assert config.timeout == 20
        assert config.cycle_time == 60
        assert config.cache_file_dir_path == "/tmp/cache"

    def test_settings_missing_required_field(self):
        """Test settings initialization fails when missing required field"""
        with pytest.raises(ValidationError) as exc_info:
            ApolloSettingsConfig(meta_server_address="http://localhost:8080", _env_file=None)
        
        assert "app_id" in str(exc_info.value)

    def test_app_secret_validation_when_required(self):
        """Test app_secret validation when using_app_secret is True"""
        with pytest.raises(ValidationError) as exc_info:
            ApolloSettingsConfig(
                meta_server_address="http://localhost:8080",
                app_id="test-app",
                using_app_secret=True,
                _env_file=None
            )
        
        assert "app_secret is required" in str(exc_info.value)

    def test_app_secret_validation_when_provided(self):
        """Test app_secret validation when properly provided"""
        config = ApolloSettingsConfig(
            meta_server_address="http://localhost:8080",
            app_id="test-app",
            using_app_secret=True,
            app_secret="test-secret",
            _env_file=None
        )

        assert config.app_secret == "test-secret"

    def test_namespaces_as_string(self):
        """Test namespaces conversion from single string"""
        config = ApolloSettingsConfig(
            meta_server_address="http://localhost:8080",
            app_id="test-app",
            namespaces="application",
            _env_file=None
        )

        assert config.namespaces == ["application"]

    def test_namespaces_as_comma_separated_string(self):
        """Test namespaces conversion from comma-separated string"""
        config = ApolloSettingsConfig(
            meta_server_address="http://localhost:8080",
            app_id="test-app",
            namespaces="application,common,other",
            _env_file=None
        )

        assert config.namespaces == ["application", "common", "other"]

    def test_namespaces_as_list(self):
        """Test namespaces as list"""
        config = ApolloSettingsConfig(
            meta_server_address="http://localhost:8080",
            app_id="test-app",
            namespaces=["application", "common"],
            _env_file=None
        )

        assert config.namespaces == ["application", "common"]

    def test_namespaces_with_whitespace(self):
        """Test namespaces conversion handles whitespace"""
        config = ApolloSettingsConfig(
            meta_server_address="http://localhost:8080",
            app_id="test-app",
            namespaces="application , common , other",
            _env_file=None
        )

        assert config.namespaces == ["application", "common", "other"]

    def test_from_env_file_method(self):
        """Test loading settings from custom .env file"""
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".env") as f:
            f.write("APOLLO_META_SERVER_ADDRESS=http://test-server:8080\n")
            f.write("APOLLO_APP_ID=test-app-id\n")
            f.write("APOLLO_CLUSTER=test-cluster\n")
            f.write("APOLLO_NAMESPACES=app1,app2\n")
            temp_file = f.name

        try:
            config = ApolloSettingsConfig.from_env_file(temp_file)

            assert config.meta_server_address == "http://test-server:8080"
            assert config.app_id == "test-app-id"
            assert config.cluster == "test-cluster"
            assert config.namespaces == ["app1", "app2"]
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)

    def test_from_env_file_not_found(self):
        """Test from_env_file raises error for non-existent file"""
        with pytest.raises(FileNotFoundError) as exc_info:
            ApolloSettingsConfig.from_env_file("/non/existent/file.env")
        
        assert "Environment file not found" in str(exc_info.value)

    def test_from_env_file_with_override(self):
        """Test from_env_file with parameter override"""
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".env") as f:
            f.write("APOLLO_META_SERVER_ADDRESS=http://test-server:8080\n")
            f.write("APOLLO_APP_ID=test-app-id\n")
            temp_file = f.name

        try:
            config = ApolloSettingsConfig.from_env_file(
                temp_file,
                cluster="override-cluster"
            )

            assert config.meta_server_address == "http://test-server:8080"
            assert config.app_id == "test-app-id"
            assert config.cluster == "override-cluster"
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)

    def test_default_values(self):
        """Test default values are set correctly"""
        config = ApolloSettingsConfig(
            meta_server_address="http://localhost:8080",
            app_id="test-app",
            _env_file=None
        )

        assert config.cluster == "default"
        assert config.env == "DEV"
        assert config.namespaces == ["application"]
        assert config.timeout == 10
        assert config.cycle_time == 30
        assert config.using_app_secret is False

