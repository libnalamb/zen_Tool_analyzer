import os
from typing import Dict, List

# API Configuration
API_KEYS = {
    'etherscan': os.getenv('ETHERSCAN_API_KEY', 'YourEtherscanAPIKeyHere'),
    'coingecko': os.getenv('COINGECKO_API_KEY', ''),
    'defi_llama': os.getenv('DEFI_LLAMA_API_KEY', '')
}

# Network Configurations
NETWORK_CONFIG: Dict[str, Dict[str, str]] = {
    'ethereum': {
        'name': 'Ethereum',
        'chain_id': '1',
        'rpc_url': 'https://eth.llamarpc.com',
        'explorer_api': 'https://api.etherscan.io/api',
        'explorer_name': 'etherscan'
    },
    'base': {
        'name': 'Base',
        'chain_id': '8453',
        'rpc_url': 'https://base.llamarpc.com',
        'explorer_api': 'https://api.basescan.org/api',
        'explorer_name': 'basescan'
    },
    'zksync': {
        'name': 'zkSync Era',
        'chain_id': '324',
        'rpc_url': 'https://mainnet.era.zksync.io',
        'explorer_api': 'https://block-explorer-api.mainnet.zksync.io/api',
        'explorer_name': 'zksync'
    }
}

# Cache Configuration
CACHE_DIR = 'cache'
CACHE_EXPIRY_HOURS = 6

# Output Configuration
OUTPUT_DIR = 'results'
CSV_TIMESTAMP_FORMAT = '%Y-%m-%d %H:%M:%S'

# Analysis Parameters
DEFAULT_LOOKBACK_DAYS = 30
MAX_BATCH_SIZE = 100
REQUEST_TIMEOUT = 30
MAX_RETRIES = 3
RETRY_DELAY = 2

# Supported Metrics
METRICS: List[str] = [
    'transaction_volume',
    'active_addresses',
    'gas_fees',
    'transaction_count',
    'unique_senders'
]