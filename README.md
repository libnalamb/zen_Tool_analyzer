# Zen Tool Analyzer

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Async Support](https://img.shields.io/badge/async-aiohttp-brightgreen.svg)](https://docs.aiohttp.org/)

A professional-grade cryptocurrency chain analytics platform that provides real-time insights into transaction volumes, active addresses, and gas metrics across Ethereum, Base, and zkSync networks.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Output Format](#output-format)
- [Features](#features)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)

## Overview

Zen Tool Analyzer enables developers, analysts, and traders to monitor blockchain activity across multiple Layer 1 and Layer 2 networks. It aggregates data from multiple RPC endpoints and blockchain explorers, providing comprehensive analytics through an intuitive command-line interface.

**Key Capabilities:**
- Real-time transaction volume tracking
- Active address monitoring and trends
- Gas fee analytics and optimization metrics
- Multi-chain concurrent analysis
- Intelligent caching with configurable expiry
- Export to CSV, JSON, and human-readable formats
- Automatic retry logic with exponential backoff

## Architecture

```
zen_Tool_analyzer/
├── main.py                 # Entry point with CLI argument parsing
├── config.py              # Centralized configuration and API credentials
├── utils.py               # Validation, formatting, and error handling
├── cache_manager.py       # File-based caching system
├── api_client.py          # Async HTTP client with rate limiting
├── analyzers/
│   ├── ethereum.py        # Ethereum mainnet analytics
│   ├── base.py            # Base network analytics
│   └── zksync.py          # zkSync network analytics
├── requirements.txt       # Python dependencies
├── README.md              # This file
└── Dockerfile             # Container deployment
```

## Installation

### Prerequisites

- Python 3.9 or higher
- pip package manager
- Virtual environment (recommended)

### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/zen_Tool_analyzer.git
cd zen_Tool_analyzer
```

### Step 2: Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install Package

```bash
pip install -e .
```

### Docker Installation

```bash
docker build -t zen-tool-analyzer .
docker run --env-file .env zen-tool-analyzer analyze --network ethereum
```

## Configuration

### Environment Variables

Create a `.env` file in the project root:

```bash
# API Keys
ETHERSCAN_API_KEY=your_etherscan_key
BASESCAN_API_KEY=your_basescan_key
ZKSYNC_API_KEY=your_zksync_key

# RPC Endpoints
ETHEREUM_RPC_URL=https://eth.llamarpc.com
BASE_RPC_URL=https://base.llamarpc.com
ZKSYNC_RPC_URL=https://mainnet.era.zksync.io

# Cache Configuration
CACHE_DIR=./cache
CACHE_EXPIRY_HOURS=24

# API Configuration
REQUEST_TIMEOUT=30
MAX_RETRIES=3
RETRY_DELAY=2
```

### config.py Structure

```python
NETWORK_CONFIG = {
    'ethereum': {
        'name': 'Ethereum Mainnet',
        'chain_id': 1,
        'block_time': 12,
    },
    'base': {
        'name': 'Base',
        'chain_id': 8453,
        'block_time': 2,
    },
    'zksync': {
        'name': 'zkSync Era',
        'chain_id': 324,
        'block_time': 4,
    }
}
```

## Usage

### Basic Command Structure

```bash
zen-analyzer [OPTIONS] COMMAND [ARGS]
```

### Analyze Single Network

```bash
zen-analyzer analyze --network ethereum --days 7 --output json
```

### Analyze Multiple Networks

```bash
zen-analyzer analyze --network ethereum base zksync --days 30 --output csv
```

### Available Options

| Option | Description | Default |
|--------|-------------|----------|
| `--network` | Chain(s) to analyze | All networks |
| `--days` | Historical data range | 7 |
| `--output` | Format (json/csv/text) | text |
| `--address` | Analyze specific address | - |
| `--cache` | Use cached data | enabled |
| `--no-cache` | Skip cache | - |

### Example Commands

```bash
# Get transaction metrics for last 30 days
zen-analyzer analyze --network ethereum --days 30

# Export to CSV format
zen-analyzer analyze --network base --output csv --days 7

# Monitor specific address
zen-analyzer address 0x1234... --network ethereum

# Clear cache
zen-analyzer cache --clear
```

## Output Format

### JSON Output Example

```json
{
  "timestamp": "2025-01-15T10:30:00Z",
  "networks": [
    {
      "name": "ethereum",
      "metrics": {
        "total_transactions": 1250000,
        "active_addresses": 85000,
        "avg_gas_price_gwei": 45.3,
        "transaction_volume_usd": 2500000000
      },
      "daily_data": [
        {
          "date": "2025-01-15",
          "transactions": 50000,
          "addresses": 12000,
          "gas_price": 42.5
        }
      ]
    }
  ]
}
```

### CSV Output Columns

```
date,network,transactions,active_addresses,avg_gas_gwei,volume_usd,timestamp
```

## Features

### ✅ Core Features

- **Multi-Chain Support**: Ethereum, Base, zkSync with unified interface
- **Async Processing**: Concurrent requests for improved performance
- **Smart Caching**: File-based caching with configurable TTL
- **Error Resilience**: Automatic retry with exponential backoff
- **Data Validation**: Input sanitization and type checking
- **Multiple Exports**: JSON, CSV, and human-readable formats
- **Rate Limiting**: Respectful API usage with throttling

### 🚀 Planned Features

- Real-time WebSocket subscriptions
- DEX trading analytics
- Price correlation analysis
- Custom alerting system

## FAQ

### Q: How often is data updated?
**A:** Data is cached for 24 hours by default (configurable via `CACHE_EXPIRY_HOURS`). Use `--no-cache` to fetch fresh data.

### Q: What API providers are supported?
**A:** Etherscan, BaseScan, and zkSync official RPC endpoints. Custom RPC URLs can be configured.

### Q: Can I use this in production?
**A:** Yes. Implement proper error handling, monitoring, and rate limiting for your use case.

### Q: How do I handle API rate limits?
**A:** The tool includes exponential backoff retry logic. Adjust `MAX_RETRIES` and `RETRY_DELAY` in config.py.

### Q: Is historical data available?
**A:** Yes, up to 1 year of historical data depending on the data source API limits.

### Q: How do I debug issues?
**A:** Set `LOG_LEVEL=DEBUG` environment variable or use the `--verbose` flag.

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License - See LICENSE file for details

## Support

For issues, feature requests, or questions:
- Open an issue on GitHub
- Email: support@zentoolanalyzer.com
- Documentation: https://docs.zentoolanalyzer.com
