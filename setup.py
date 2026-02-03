"""
Setup script for CodeArts CLI
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="codearts-cli",
    version="1.0.0",
    author="CodeArts Team",
    author_email="codearts@example.com",
    description="CodeArts CLI - Command line interface for CodeArts platform",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://codearts.example.com/repo",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Build Tools",
        "Topic :: System :: Systems Administration",
    ],
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.31.0",
        "click>=8.1.0",
        "rich>=13.0.0",
        "pyyaml>=6.0",
        "python-dotenv>=1.0.0",
        "httpx>=0.24.0",
    ],
    entry_points={
        "console_scripts": [
            "codearts=codearts_cli.main:cli",
        ],
    },
    keywords="codearts cli devops platform ci cd",
    project_urls={
        "Bug Reports": "https://codearts.example.com/issues",
        "Source": "https://codearts.example.com/repo",
        "Documentation": "https://codearts.example.com/docs",
    },
)
