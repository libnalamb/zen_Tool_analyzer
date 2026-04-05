#!/usr/bin/env python3
"""
Utility functions for Zen Tool Analyzer.
Provides data validation, formatting, API helpers, and error handling.
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import re

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Custom exception for data validation errors."""
    pass


class APIError(Exception):
    """Custom exception for API-related errors."""
    pass


def validate_ethereum_address(address: str) -> bool:
    """Validate Ethereum address format.
    
    Args:
        address: Ethereum address string
        
    Returns:
        True if valid, False otherwise
        
    Raises:
        ValidationError: If address format is invalid
    """
    if not isinstance(address, str):
        raise ValidationError(f"Address must be string, got {type(address)}")
    
    if not re.match(r'^0x[a-fA-F0-9]{40}$', address):
        raise ValidationError(f"Invalid Ethereum address format: {address}")
    
    return True


def validate_network_name(network: str, valid_networks: List[str]) -> bool:
    """Validate network name against allowed list.
    
    Args:
        network: Network name to validate
        valid_networks: List of valid network names
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If network not in valid list
    """
    if network.lower() not in valid_networks:
        raise ValidationError(f"Network {network} not supported. Valid: {valid_networks}")
    return True


def format_output_json(data: Dict[str, Any], output_path: Optional[str] = None) -> str:
    """Format data as JSON string with proper indentation.
    
    Args:
        data: Dictionary to format
        output_path: Optional file path to save JSON
        
    Returns:
        Formatted JSON string
        
    Raises:
        APIError: If serialization fails
    """
    try:
        json_str = json.dumps(data, indent=2, default=str)
        if output_path:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w') as f:
                f.write(json_str)
            logger.info(f"Output saved to {output_path}")
        return json_str
    except (TypeError, ValueError) as e:
        raise APIError(f"Failed to serialize data: {str(e)}")


def format_output_csv(data: List[Dict[str, Any]], output_path: str) -> None:
    """Format data as CSV file.
    
    Args:
        data: List of dictionaries to write
        output_path: File path to save CSV
        
    Raises:
        APIError: If CSV writing fails
    """
    import csv
    try:
        if not data:
            logger.warning("No data to write to CSV")
            return
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        keys = data[0].keys()
        
        with open(output_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(data)
        logger.info(f"CSV output saved to {output_path}")
    except (IOError, ValueError) as e:
        raise APIError(f"Failed to write CSV: {str(e)}")


def parse_api_response(response: Dict[str, Any], expected_keys: List[str]) -> Dict[str, Any]:
    """Validate and parse API response structure.
    
    Args:
        response: API response dictionary
        expected_keys: List of required keys
        
    Returns:
        Parsed response dictionary
        
    Raises:
        APIError: If response structure is invalid
    """
    if not isinstance(response, dict):
        raise APIError(f"Expected dict response, got {type(response)}")
    
    if 'status' in response and response['status'] != '1':
        error_msg = response.get('message', 'Unknown API error')
        raise APIError(f"API error: {error_msg}")
    
    for key in expected_keys:
        if key not in response:
            raise APIError(f"Missing required key in response: {key}")
    
    return response


def calculate_gas_metrics(gas_prices: List[float]) -> Dict[str, float]:
    """Calculate gas metrics from price list.
    
    Args:
        gas_prices: List of gas prices in Gwei
        
    Returns:
        Dictionary with min, max, average, and median
        
    Raises:
        ValidationError: If list is empty or invalid
    """
    if not gas_prices or not all(isinstance(p, (int, float)) for p in gas_prices):
        raise ValidationError("Invalid gas price list")
    
    sorted_prices = sorted(gas_prices)
    return {
        'min': min(gas_prices),
        'max': max(gas_prices),
        'average': sum(gas_prices) / len(gas_prices),
        'median': sorted_prices[len(sorted_prices) // 2]
    }


def format_timestamp(unix_timestamp: int) -> str:
    """Convert Unix timestamp to readable format.
    
    Args:
        unix_timestamp: Unix timestamp in seconds
        
    Returns:
        Formatted datetime string
    """
    try:
        return datetime.fromtimestamp(unix_timestamp).isoformat()
    except (ValueError, OSError) as e:
        logger.error(f"Invalid timestamp {unix_timestamp}: {e}")
        return str(unix_timestamp)


def setup_logging(log_level: str = 'INFO') -> None:
    """Configure logging for the application.
    
    Args:
        log_level: Logging level string
    """
    logging.basicConfig(
        level=getattr(logging, log_level.upper(), logging.INFO),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('zen_tool_analyzer.log')
        ]
    )
