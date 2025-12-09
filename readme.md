
# MigradorCson-MD

A tool to migrate CSON files to Markdown format.

## Installation

1. **Install Python** (3.8 or higher)
    - Download from [python.org](https://www.python.org)

2. **Install required libraries**
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1. **Basic usage**
    ```bash
    python migrador.py input.cson output.md
    ```

2. **Convert a directory**
    ```bash
    python migrador.py ./cson_files ./markdown_files
    ```

## Requirements

- Python 3.8+
- Dependencies listed in `requirements.txt`

## Features

- Converts CSON to Markdown
- Preserves formatting
- Batch processing support
