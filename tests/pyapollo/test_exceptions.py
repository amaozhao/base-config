"""Tests for Apollo exception classes"""

import pytest

from basiconfig.pyapollo.exceptions import BasicException, ServerNotResponseException


class TestBasicException:
    """Test cases for BasicException"""

    def test_basic_exception_initialization(self):
        """Test BasicException initialization with message"""
        msg = "Test error message"
        exception = BasicException(msg)

        assert exception._msg == msg

    def test_basic_exception_can_be_raised(self):
        """Test BasicException can be raised"""
        msg = "Test error"
        
        with pytest.raises(BasicException) as exc_info:
            raise BasicException(msg)
        
        assert exc_info.value._msg == msg

    def test_basic_exception_is_base_exception(self):
        """Test BasicException inherits from BaseException"""
        exception = BasicException("test")
        
        assert isinstance(exception, BaseException)


class TestServerNotResponseException:
    """Test cases for ServerNotResponseException"""

    def test_server_not_response_exception_initialization(self):
        """Test ServerNotResponseException initialization with message"""
        msg = "Server not responding"
        exception = ServerNotResponseException(msg)

        assert exception._msg == msg

    def test_server_not_response_exception_can_be_raised(self):
        """Test ServerNotResponseException can be raised"""
        msg = "Server timeout"
        
        with pytest.raises(ServerNotResponseException) as exc_info:
            raise ServerNotResponseException(msg)
        
        assert exc_info.value._msg == msg

    def test_server_not_response_exception_inherits_basic_exception(self):
        """Test ServerNotResponseException inherits from BasicException"""
        exception = ServerNotResponseException("test")
        
        assert isinstance(exception, BasicException)
        assert isinstance(exception, BaseException)

    def test_catch_server_not_response_as_basic_exception(self):
        """Test ServerNotResponseException can be caught as BasicException"""
        msg = "Server error"
        
        with pytest.raises(BasicException) as exc_info:
            raise ServerNotResponseException(msg)
        
        assert isinstance(exc_info.value, ServerNotResponseException)
        assert exc_info.value._msg == msg

    def test_different_exception_messages(self):
        """Test exceptions with different messages are distinct"""
        msg1 = "Error 1"
        msg2 = "Error 2"
        
        exception1 = ServerNotResponseException(msg1)
        exception2 = ServerNotResponseException(msg2)

        assert exception1._msg == msg1
        assert exception2._msg == msg2
        assert exception1._msg != exception2._msg

