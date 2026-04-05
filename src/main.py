#!/usr/bin/env python3
"""
Zen Tool Analyzer - Cryptocurrency Chain Analytics Platform
Analyzes transaction volumes, active addresses, and gas metrics across Ethereum, Base, and zkSync.
"""

import asyncio
import aiohttp
import argparse
import csv
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
import hashlib

from config import (
    NETWORK_CONFIG, API_KEYS, CACHE_DIR, CACHE_EXPIRY_HOURS,
    OUTPUT_DIR, MAX_RETRIES, RETRY_DELAY, REQUEST_TIMEOUT
)


class CacheManager:
    """Manages file-based caching for API responses."""

    def __init__(self, cache_dir: str = CACHE_DIR) -> None:
        """Initialize cache manager with directory creation.
        
        Args:
            cache_dir: Directory path for cache storage
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)

    def _get_cache_key(self, key: str) -> str:
        """Generate cache filename from key.
        
        Args:
            key: Cache key identifier
            
        Returns:
            Hashed cache filename
        """
        hash_obj = hashlib.sha256(key.encode())
        return f"{hash_obj.hexdigest()}.json"

    def get(self, key: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached data if valid.
        
        Args:
            key: Cache key identifier
            
        Returns:
            Cached data or None if expired/missing
        """
        try:
            cache_file = self.cache_dir / self._get_cache_key(key)
            if not cache_file.exists():
                return None

            with open(cache_file, 'r') as f:
                cached_data = json.load(f)

            timestamp = datetime.fromisoformat(cached_data['timestamp'])
            if datetime.now() - timestamp < timedelta(hours=CACHE_EXPIRY_HOURS):
                return cached_data['data']
        except (IOError, json.JSONDecodeError, KeyError):
            pass
        return None

    def set(self, key: str, data: Dict[str, Any]) -> None:
        """Store data in cache.
        
        Args:
            key: Cache key identifier
            data: Data to cache
        """
        try:
            cache_file = self.cache_dir / self._get_cache_key(key)
            cache_data = {
                'timestamp': datetime.now().isoformat(),
                'data': data
            }
            with open(cache_file, 'w') as f:
                json.dump(cache_data, f)
        except IOError as e:
            print(f"Cache write error: {e}")


class ChainAnalyzer:
    """Analyzes blockchain metrics across multiple chains."""

    def __init__(self, cache_manager: CacheManager) -> None:
        """Initialize analyzer with cache manager.
        
        Args:
            cache_manager: CacheManager instance
        """
        self.cache = cache_manager
        self.session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self) -> 'ChainAnalyzer':
        """Async context manager entry.
        
        Returns:
            Self instance
        """
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, *args: Any) -> None:
        """Async context manager exit."""
        if self.session:
            await self.session.close()

    async def _fetch_with_retry(self, url: str, params: Dict[str, str]) -> Optional[Dict[str, Any]]:
        """Fetch data with exponential backoff retry logic.
        
        Args:
            url: API endpoint URL
            params: Query parameters
            
        Returns:
            Response data or None on failure
        """
        if not self.session:
            raise RuntimeError("Session not initialized")

        for attempt in range(MAX_RETRIES):
            try:
                async with self.session.get(url, params=params, timeout=REQUEST_TIMEOUT) as resp:
                    if resp.status == 200:
                        return await resp.json()
                    elif resp.status == 429:
                        await asyncio.sleep(RETRY_DELAY * (2 ** attempt))
                    else:
                        return None
            except (aiohttp.ClientError, asyncio.TimeoutError, Exception) as e:
                if attempt < MAX_RETRIES - 1:
                    await asyncio.sleep(RETRY_DELAY * (2 ** attempt))
                else:
                    print(f"Request failed after {MAX_RETRIES} attempts: {e}")
                    return None
        return None

    async def get_transaction_volume(self, chain: str, days: int = 30) -> Dict[str, Any]:
        """Fetch transaction volume metrics.
        
        Args:
            chain: Chain name (ethereum, base, zksync)
            days: Lookback period in days
            
        Returns:
            Transaction volume data
        """
        cache_key = f"{chain}_volume_{days}d"
        cached = self.cache.get(cache_key)
        if cached:
            return cached

        config = NETWORK_CONFIG.get(chain)
        if not config:
            return {'error': f'Unknown chain: {chain}'}

        try:
            if chain == 'ethereum' or chain == 'base':
                url = config['explorer_api']
                params = {
                    'module': 'stats',
                    'action': 'dailytx',
                    'apikey': API_KEYS.get('etherscan', '')
                }
                data = await self._fetch_with_retry(url, params)
                if data and data.get('status') == '1':
                    result = {
                        'chain': chain,
                        'metric': 'transaction_volume',
                        'data': data.get('result', []),
                        'timestamp': datetime.now().isoformat()
                    }
                    self.cache.set(cache_key, result)
                    return result
            else:
                return {
                    'chain': chain,
                    'metric': 'transaction_volume',
                    'data': 'zkSync API integration pending',
                    'timestamp': datetime.now().isoformat()
                }
        except Exception as e:
            print(f"Error fetching volume for {chain}: {e}")
        return {'error': f'Failed to fetch data for {chain}'}

    async def get_active_addresses(self, chain: str, days: int = 30) -> Dict[str, Any]:
        """Fetch active addresses metrics.
        
        Args:
            chain: Chain name
            days: Lookback period in days
            
        Returns:
            Active addresses data
        """
        cache_key = f"{chain}_addresses_{days}d"
        cached = self.cache.get(cache_key)
        if cached:
            return cached

        config = NETWORK_CONFIG.get(chain)
        if not config:
            return {'error': f'Unknown chain: {chain}'}

        try:
            if chain == 'ethereum' or chain == 'base':
                url = config['explorer_api']
                params = {
                    'module': 'stats',
                    'action': 'dailyactiveaddress',
                    'apikey': API_KEYS.get('etherscan', '')
                }
                data = await self._fetch_with_retry(url, params)
                if data and data.get('status') == '1':
                    result = {
                        'chain': chain,
                        'metric': 'active_addresses',
                        'data': data.get('result', []),
                        'timestamp': datetime.now().isoformat()
                    }
                    self.cache.set(cache_key, result)
                    return result
            else:
                return {
                    'chain': chain,
                    'metric': 'active_addresses',
                    'data': 'zkSync data integration pending',
                    'timestamp': datetime.now().isoformat()
                }
        except Exception as e:
            print(f"Error fetching addresses for {chain}: {e}")
        return {'error': f'Failed to fetch data for {chain}'}

    async def analyze_all_chains(self, metrics: List[str], days: int = 30) -> Dict[str, List[Dict[str, Any]]]:
        """Analyze all configured chains.
        
        Args:
            metrics: List of metrics to analyze
            days: Lookback period in days
            
        Returns:
            Analysis results by chain
        """
        results = {}
        tasks = []

        for chain in NETWORK_CONFIG.keys():
            if 'transaction_volume' in metrics:
                tasks.append(self.get_transaction_volume(chain, days))
            if 'active_addresses' in metrics:
                tasks.append(self.get_active_addresses(chain, days))

        responses = await asyncio.gather(*tasks)
        
        for chain in NETWORK_CONFIG.keys():
            results[chain] = [r for r in responses if r.get('chain') == chain]

        return results


class ReportGenerator:
    """Generates CSV reports from analysis data."""

    def __init__(self, output_dir: str = OUTPUT_DIR) -> None:
        """Initialize report generator.
        
        Args:
            output_dir: Directory for output files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def save_to_csv(self, data: Dict[str, List[Dict[str, Any]]], filename: str) -> str:
        """Save analysis results to CSV.
        
        Args:
            data: Analysis results dictionary
            filename: Output filename
            
        Returns:
            Path to created CSV file
        """
        filepath = self.output_dir / filename
        
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Chain', 'Metric', 'Timestamp', 'Status', 'Data Points'])
                
                for chain, metrics in data.items():
                    for metric in metrics:
                        data_points = len(metric.get('data', []))
                        writer.writerow([
                            metric.get('chain', chain),
                            metric.get('metric', 'unknown'),
                            metric.get('timestamp', datetime.now().isoformat()),
                            'success' if 'error' not in metric else 'failed',
                            data_points
                        ])
            
            print(f"Report saved to {filepath}")
            return str(filepath)
        except IOError as e:
            print(f"Error writing CSV: {e}")
            return ""


async def main() -> None:
    """Main entry point with CLI argument parsing."""
    parser = argparse.ArgumentParser(
        description='Zen Tool Analyzer - Cryptocurrency Chain Analytics'
    )
    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze blockchain metrics')
    analyze_parser.add_argument(
        '--chains',
        nargs='+',
        default=['ethereum', 'base', 'zksync'],
        help='Chains to analyze'
    )
    analyze_parser.add_argument(
        '--metrics',
        nargs='+',
        default=['transaction_volume', 'active_addresses'],
        help='Metrics to collect'
    )
    analyze_parser.add_argument(
        '--days',
        type=int,
        default=30,
        help='Lookback period in days'
    )
    analyze_parser.add_argument(
        '--output',
        default='analysis_report.csv',
        help='Output CSV filename'
    )

    # History command
    history_parser = subparsers.add_parser('history', help='Show cached analysis history')
    history_parser.add_argument(
        '--chain',
        default='ethereum',
        help='Chain to show history for'
    )

    args = parser.parse_args()

    cache_manager = CacheManager()
    report_generator = ReportGenerator()

    if args.command == 'analyze':
        async with ChainAnalyzer(cache_manager) as analyzer:
            print(f"Analyzing chains: {', '.join(args.chains)}")
            print(f"Metrics: {', '.join(args.metrics)}")
            print(f"Lookback period: {args.days} days\n")
            
            results = await analyzer.analyze_all_chains(args.metrics, args.days)
            
            report_generator.save_to_csv(results, args.output)
            
            for chain, metrics in results.items():
                print(f"\n{chain.upper()}:")
                for metric in metrics:
                    if 'error' in metric:
                        print(f"  {metric['metric']}: {metric['error']}")
                    else:
                        print(f"  {metric['metric']}: {len(metric.get('data', []))} data points")

    elif args.command == 'history':
        print(f"Cache directory: {CACHE_DIR}")
        print(f"Cached files (if any):")
        for cache_file in Path(CACHE_DIR).glob('*.json'):
            print(f"  - {cache_file.name}")

    else:
        parser.print_help()


if __name__ == '__main__':
    asyncio.run(main())