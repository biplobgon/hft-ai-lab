"""Setup configuration for hft-ai-lab package."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="hft-ai-lab",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Production-grade HFT research lab: market microstructure, ML models, and low-latency execution",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/hft-ai-lab",
    packages=find_packages(include=["hft_ai_lab", "hft_ai_lab.*"]),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Financial and Insurance Industry",
        "Topic :: Office/Business :: Financial :: Point-Of-Sale",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.11",
    install_requires=[
        "numpy>=1.24.0",
        "pandas>=2.0.0",
        "scipy>=1.10.0",
        "scikit-learn>=1.3.0",
        "lightgbm>=4.0.0",
        "xgboost>=2.0.0",
        "torch>=2.0.0",
        "statsmodels>=0.14.0",
        "arch>=5.3.0",
        "hmmlearn>=0.3.0",
        "ts-kalman>=0.2.0",
        "gymnasium>=0.29.0",
        "stable-baselines3>=2.0.0",
        "pyarrow>=13.0.0",
        "h5py>=3.9.0",
        "redis>=5.0.0",
        "websockets>=11.0.0",
        "protobuf>=4.24.0",
        "msgpack>=1.0.0",
        "plotly>=5.17.0",
        "matplotlib>=3.7.0",
        "seaborn>=0.12.0",
        "pyyaml>=6.0.0",
        "click>=8.1.0",
        "python-dotenv>=1.0.0",
        "requests>=2.31.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-asyncio>=0.21.0",
            "pytest-cov>=4.1.0",
            "pytest-benchmark>=4.0.0",
            "black>=23.9.0",
            "flake8>=6.1.0",
            "mypy>=1.5.0",
            "pylint>=2.17.0",
        ],
        "profile": [
            "line-profiler>=4.1.0",
            "memory-profiler>=0.61.0",
            "py-spy>=0.3.0",
        ],
        "data": [
            "alpaca-trade-api>=2.1.0",
            "polygon-api-client>=3.0.0",
            "ccxt>=2.90.0",
        ],
    },
)
