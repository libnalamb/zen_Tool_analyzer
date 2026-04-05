#!/usr/bin/env python3
"""
Unit tests for Zen Tool Analyzer.
Tests main functions and utilities with mocked external APIs.
"""

import unittest
from unittest.mock import Mock, patch, AsyncMock, MagicMock
import json
from pathlib import Path
import tempfile
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.utils import (
    validate_ethereum_address,
    validate_network_name,
    format_output_json,
    parse_api_response,
    calculate_gas_metrics,
    format_timestamp,
    ValidationError,
    APIError
)


class TestValidationFunctions(unittest.TestCase):
    """Test data validation functions."""

    def test_validate_ethereum_address_valid(self):
        """Test validation of valid Ethereum address."""
        valid_address = '0x742d35Cc6634C0532925a3b844Bc9e7595f42bE5'
        self.assertTrue(validate_ethereum_address(valid_address))

    def test_validate_ethereum_address_invalid_format(self):
        """Test validation rejects invalid format."""
        with self.assertRaises(ValidationError):
            validate_ethereum_address('0xinvalid')

    def test_validate_ethereum_address_non_string(self):
        """Test validation rejects non-string input."""
        with self.assertRaises(ValidationError):
            validate_ethereum_address(12345)

    def test_validate_network_name_valid(self):
        """Test validation of valid network name."""
        self.assertTrue(validate_network_name('ethereum', ['ethereum', 'base', 'zksync']))

    def test_validate_network_name_invalid(self):
        """Test validation rejects invalid network."""
        with self.assertRaises(ValidationError):
            validate_network_name('invalid', ['ethereum', 'base'])


class TestOutputFormatting(unittest.TestCase):
    """Test output formatting functions."""

    def setUp(self):
        """Create temporary directory for test outputs."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_data = {
            'network': 'ethereum',
            'transactions': 1000,
            'active_addresses': 500
        }

    def tearDown(self):
        """Clean up temporary directory."""
        self.temp_dir.cleanup()

    def test_format_output_json_returns_string(self):
        """Test JSON formatting returns valid JSON string."""
        result = format_output_json(self.test_data)
        parsed = json.loads(result)
        self.assertEqual(parsed['network'], 'ethereum')

    def test_format_output_json_saves_file(self):
        """Test JSON formatting saves to file."""
        output_path = os.path.join(self.temp_dir.name, 'output.json')
        format_output_json(self.test_data, output_path)
        self.assertTrue(os.path.exists(output_path))
        with open(output_path) as f:
            data = json.load(f)
        self.assertEqual(data['network'], 'ethereum')

    def test_format_output_json_serialization_error(self):
        """Test JSON formatting handles serialization errors."""
        invalid_data = {'func': lambda x: x}  # Functions cannot be serialized
        with self.assertRaises(APIError):
            format_output_json(invalid_data)


class TestAPIFunctions(unittest.TestCase):
    """Test API-related utility functions."""

    def test_parse_api_response_valid(self):
        """Test parsing valid API response."""
        response = {
            'status': '1',
            'message': 'OK',
            'result': [{'address': '0x123', 'balance': '100'}]
        }
        result = parse_api_response(response, ['result'])
        self.assertEqual(result['status'], '1')

    def test_parse_api_response_missing_key(self):
        """Test parsing response with missing required key."""
        response = {'status': '1', 'message': 'OK'}
        with self.assertRaises(APIError):
            parse_api_response(response, ['result'])

    def test_parse_api_response_error_status(self):
        """Test parsing response with error status."""
        response = {'status': '0', 'message': 'Invalid address'}
        with self.assertRaises(APIError):
            parse_api_response(response, ['message'])

    def test_parse_api_response_non_dict(self):
        """Test parsing non-dictionary response."""
        with self.assertRaises(APIError):
            parse_api_response([1, 2, 3], ['result'])


class TestGasMetrics(unittest.TestCase):
    """Test gas metrics calculation."""

    def test_calculate_gas_metrics_valid(self):
        """Test gas metrics calculation with valid data."""
        prices = [20.0, 25.0, 30.0, 35.0, 40.0]
        metrics = calculate_gas_metrics(prices)
        self.assertEqual(metrics['min'], 20.0)
        self.assertEqual(metrics['max'], 40.0)
        self.assertEqual(metrics['average'], 30.0)
        self.assertEqual(metrics['median'], 30.0)

    def test_calculate_gas_metrics_single_value(self):
        """Test gas metrics with single value."""
        metrics = calculate_gas_metrics([25.0])
        self.assertEqual(metrics['min'], 25.0)
        self.assertEqual(metrics['max'], 25.0)
        self.assertEqual(metrics['average'], 25.0)

    def test_calculate_gas_metrics_empty_list(self):
        """Test gas metrics with empty list raises error."""
        with self.assertRaises(ValidationError):
            calculate_gas_metrics([])

    def test_calculate_gas_metrics_invalid_types(self):
        """Test gas metrics with invalid data types."""
        with self.assertRaises(ValidationError):
            calculate_gas_metrics([20.0, 'invalid', 30.0])


class TestTimestampFormatting(unittest.TestCase):
    """Test timestamp formatting function."""

    def test_format_timestamp_valid(self):
        """Test formatting valid Unix timestamp."""
        result = format_timestamp(1609459200)  # 2021-01-01 00:00:00 UTC
        self.assertIn('2021-01-01', result)

    def test_format_timestamp_zero(self):
        """Test formatting zero timestamp."""
        result = format_timestamp(0)
        self.assertIsInstance(result, str)

    def test_format_timestamp_invalid(self):
        """Test formatting invalid timestamp returns fallback."""
        result = format_timestamp(-9999999999999)
        self.assertIsInstance(result, str)


if __name__ == '__main__':
    unittest.main()
