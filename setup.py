#!/usr/bin/env python3
"""
Setup configuration for Zen Tool Analyzer cryptocurrency analytics platform.
Enables pip installation and CLI entry points.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read long description from README
long_description = (Path(__file__).parent / "README.md").read_text(encoding="utf-8")

setup(
    name="zen-tool-analyzer",
    version="1.0.0",
    author="zen_Tool_analyzer contributors",
    author_email="support@zentoolanalyzer.com",
    description="Cryptocurrency chain analytics platform for Ethereum, Base, and zkSync",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/zen_Tool_analyzer",
    project_urls={
        "Bug Tracker": "https://github.com/yourusername/zen_Tool_analyzer/issues",
        "Documentation": "https://docs.zentoolanalyzer.com",
        "Source Code": "https://github.com/yourusername/zen_Tool_analyzer",
    },
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Financial and Insurance Industry",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Office/Business :: Financial :: Investment",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.9",
    install_requires=[
        "aiohttp>=3.9.0",
        "aiofiles>=23.2.0",
        "python-dotenv>=1.0.0",
        "pydantic>=2.5.0",
        "click>=8.1.0",
        "web3>=6.11.0",
        "pandas>=2.1.0",
        "loguru>=0.7.0",
        "tenacity>=8.2.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-asyncio>=0.21.0",
            "pytest-cov>=4.1.0",
            "black>=23.12.0",
            "flake8>=6.1.0",
            "mypy>=1.7.0",
            "ruff>=0.1.0",
        ],
        "api": [
            "fastapi>=0.108.0",
            "uvicorn>=0.24.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "zen-analyzer=main:cli",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
