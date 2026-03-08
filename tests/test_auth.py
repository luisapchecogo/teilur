"""Tests for Cognito JWT auth."""

from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException

from teilur.auth.cognito import validate_token


class TestValidateToken:
    @patch("teilur.auth.cognito._get_jwks")
    @patch("teilur.auth.cognito.jwt.decode")
    @patch("teilur.auth.cognito.jwt.get_unverified_headers")
    @patch("teilur.auth.cognito.jwk.construct")
    def test_valid_token(self, mock_construct, mock_headers, mock_decode, mock_jwks):
        mock_headers.return_value = {"kid": "test-kid"}
        mock_jwks.return_value = {"keys": [{"kid": "test-kid", "kty": "RSA"}]}
        mock_construct.return_value = MagicMock(to_dict=lambda: {})
        mock_decode.return_value = {
            "sub": "user-123",
            "email": "test@example.com",
            "token_use": "id",
        }

        claims = validate_token("fake-token")
        assert claims["sub"] == "user-123"
        assert claims["email"] == "test@example.com"

    @patch("teilur.auth.cognito._get_jwks")
    @patch("teilur.auth.cognito.jwt.get_unverified_headers")
    def test_invalid_kid_raises(self, mock_headers, mock_jwks):
        mock_headers.return_value = {"kid": "unknown-kid"}
        mock_jwks.return_value = {"keys": [{"kid": "other-kid"}]}

        with pytest.raises(HTTPException) as exc_info:
            validate_token("fake-token")
        assert exc_info.value.status_code == 401

    @patch("teilur.auth.cognito._get_jwks")
    @patch("teilur.auth.cognito.jwt.decode")
    @patch("teilur.auth.cognito.jwt.get_unverified_headers")
    @patch("teilur.auth.cognito.jwk.construct")
    def test_invalid_token_use_raises(self, mock_construct, mock_headers, mock_decode, mock_jwks):
        mock_headers.return_value = {"kid": "test-kid"}
        mock_jwks.return_value = {"keys": [{"kid": "test-kid", "kty": "RSA"}]}
        mock_construct.return_value = MagicMock(to_dict=lambda: {})
        mock_decode.return_value = {
            "sub": "user-123",
            "token_use": "refresh",
        }

        with pytest.raises(HTTPException) as exc_info:
            validate_token("fake-token")
        assert exc_info.value.status_code == 401
