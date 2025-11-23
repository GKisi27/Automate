# Real Estate Scraper

A robust, stealthy Python scraper designed to extract property details and images from real estate websites like `realestate.com.au` and `domain.com.au`.

## Features

- **Stealth Technology**: Utilizes `playwright-stealth` to evade anti-bot detection (Cloudflare, Datadome).
- **Data Extraction**: Scrapes property descriptions, addresses, and IDs.
- **Image Downloading**: Automatically finds and downloads high-resolution property images.
- **Resilience**: Implements retry logic, random delays, and error handling.
- **Structured Output**: Organizes data into a clean directory structure.

## Prerequisites

- Python 3.11+
- Conda environment (recommended)
- Playwright browsers installed

## Installation

1.  **Clone the repository** (or download the files).
2.  **Install dependencies**:
    ```bash
    pip install playwright playwright-stealth aiohttp
    playwright install chromium
    ```
    *(Note: If using the provided Conda environment `CrawlerMode`, these should be pre-installed).*

## Usage

1.  **Prepare Input**:
    Create a file named `urls.csv` in the root directory. Add one URL per line (no header).
    ```csv
    https://www.realestate.com.au/property-house-nsw-sydney-123456789
    https://www.domain.com.au/123-some-street-suburb-state-postcode-2012345678
    ```

2.  **Run the Scraper**:
    ```bash
    conda run -n CrawlerMode python scrape_estates.py
    ```

3.  **Check Output**:
    The scraped data will be saved in the `scraped_estates` directory:
    ```
    scraped_estates/
    ├── {PropertyID}/
    │   ├── listing_details.txt
    │   ├── img_01.jpg
    │   ├── img_02.jpg
    │   └── ...
    ```

## File Structure

- `scrape_estates.py`: Main script containing the scraping logic.
- `playwright_factory.py`: Handles browser creation with stealth settings.
- `utils.py`: Helper functions for logging, delays, and retries.
- `urls.csv`: Input file containing URLs to scrape.
- `scraped_estates/`: Output directory.

## Disclaimer

This tool is for educational purposes only. Ensure you comply with the terms of service of the websites you scrape.
