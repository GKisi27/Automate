import asyncio
import os
import csv
import aiohttp
from urllib.parse import urlparse
from playwright.async_api import async_playwright, Page
from src.core.playwright_factory import create_stealth_context
from src.core.utils import logger, random_sleep, retry_action

# Constants
OUTPUT_DIR = "data/scraped_estates"

async def download_image(session, url, filepath):
    """
    Downloads an image from a URL and saves it to the specified file path.

    Args:
        session (aiohttp.ClientSession): The active aiohttp session.
        url (str): The URL of the image to download.
        filepath (str): The local path where the image will be saved.
    """
    try:
        async with session.get(url) as response:
            if response.status == 200:
                with open(filepath, 'wb') as f:
                    f.write(await response.read())
                logger.info(f"Downloaded image: {filepath}")
            else:
                logger.warning(f"Failed to download image {url}: Status {response.status}")
    except Exception as e:
        logger.error(f"Error downloading image {url}: {e}")

async def extract_property_data(page: Page, url: str):
    """
    Extracts property details and image URLs from the current page.

    This function attempts to parse the property ID from the URL, extracts the
    property description and address using various selectors, and identifies
    high-resolution images from JSON-LD data or image tags.

    Args:
        page (Page): The Playwright Page object.
        url (str): The URL of the property page.

    Returns:
        dict: A dictionary containing 'property_id', 'description', 'address', and a list of 'images'.
    """
    data = {}
    
    # 1. Extract Property ID from URL
    parsed_url = urlparse(url)
    path_parts = parsed_url.path.strip('/').split('-')
    property_id = path_parts[-1] if path_parts else "unknown_id"
    
    # Fallback for ID if URL structure is different
    if not property_id.isdigit() and "realestate.com.au" in url:
         # Try to find ID in page content if needed, or just use hash
         pass 

    data['property_id'] = property_id
    logger.info(f"Processing Property ID: {property_id}")

    # 2. Extract Text Content
    # Robust strategy: Get all visible text from main content areas
    # We try specific selectors first, then fall back to body text
    
    description = ""
    address = ""
    
    try:
        # Common selectors for description
        description_selectors = [
            '[data-testid="listing-details__description"]', # realestate.com.au
            '.job-description', 
            '.property-description',
            '#description-text',
            'div[class*="Description"]',
            'div[class*="description"]'
        ]
        
        for selector in description_selectors:
            if await page.locator(selector).count() > 0:
                description = await page.locator(selector).first.inner_text()
                break
        
        if not description:
             # Fallback: grab all paragraphs
             description = await page.evaluate("() => Array.from(document.querySelectorAll('p')).map(p => p.innerText).join('\\n')")

        data['description'] = description

        # Address
        if await page.locator('h1').count() > 0:
            address = await page.locator('h1').first.inner_text()
        data['address'] = address

    except Exception as e:
        logger.error(f"Error extracting text: {e}")
        data['description'] = "Error extracting description."

    # 3. Extract Images
    # Strategy: Look for high-res images. 
    # Often in JSON-LD or specific gallery elements.
    # For now, we'll grab all large images.
    
    image_urls = set()
    try:
        # Try to click "View Gallery" or similar if it exists to load images
        # This is risky as it might trigger popups, but good for getting all images.
        # For safety/speed, we'll just scrape what's in the DOM or try to find the JSON data.
        
        # JSON-LD extraction (very reliable for these sites)
        json_ld = await page.evaluate("""() => {
            const scripts = document.querySelectorAll('script[type="application/ld+json"]');
            for (const script of scripts) {
                try {
                    const data = JSON.parse(script.innerText);
                    if (data['@type'] === 'Product' || data['@type'] === 'Residence' || data['@type'] === 'SingleFamilyResidence' || data['@type'] === 'Place') {
                        return data.image;
                    }
                } catch (e) {}
            }
            return null;
        }""")
        
        if json_ld:
            if isinstance(json_ld, list):
                image_urls.update(json_ld)
            elif isinstance(json_ld, str):
                image_urls.add(json_ld)
        
        # Fallback: Find img tags with large dimensions
        imgs = await page.evaluate("""() => {
            return Array.from(document.images).filter(img => img.naturalWidth > 500).map(img => img.src);
        }""")
        image_urls.update(imgs)

    except Exception as e:
        logger.error(f"Error extracting images: {e}")

    data['images'] = list(image_urls)
    return data

from playwright_stealth import Stealth

async def process_url(context, url):
    """
    Processes a single property URL: navigates, extracts data, and saves artifacts.

    This function creates a new page in the given context, applies stealth settings,
    navigates to the URL, extracts data using `extract_property_data`, saves the
    text details to a file, and downloads all found images.

    Args:
        context (BrowserContext): The Playwright browser context.
        url (str): The URL to process.
    """
    page = await context.new_page()
    await Stealth().apply_stealth_async(page)
    try:
        logger.info(f"Navigating to {url}")
        await page.goto(url, timeout=60000, wait_until="domcontentloaded")
        await random_sleep(2, 5)
        
        # Simulate human behavior
        await page.mouse.wheel(0, 500)
        await random_sleep(1, 2)
        
        data = await extract_property_data(page, url)
        
        # Save Data
        property_dir = os.path.join(OUTPUT_DIR, data['property_id'])
        os.makedirs(property_dir, exist_ok=True)
        
        # Save Text
        with open(os.path.join(property_dir, 'listing_details.txt'), 'w') as f:
            f.write(f"URL: {url}\n")
            f.write(f"Property ID: {data['property_id']}\n")
            f.write(f"Address: {data.get('address', 'N/A')}\n")
            f.write("-" * 20 + "\n")
            f.write(data.get('description', ''))
            
        # Download Images
        async with aiohttp.ClientSession() as session:
            tasks = []
            for i, img_url in enumerate(data['images']):
                ext = os.path.splitext(urlparse(img_url).path)[1]
                if not ext: ext = ".jpg"
                filename = f"img_{i+1:02d}{ext}"
                filepath = os.path.join(property_dir, filename)
                tasks.append(download_image(session, img_url, filepath))
            
            if tasks:
                await asyncio.gather(*tasks)
                
        logger.info(f"Successfully processed {url}")

    except Exception as e:
        logger.error(f"Failed to process {url}: {e}")
        # Save error log in the folder if possible, or just main log
    finally:
        await page.close()

async def main():
    """
    The main entry point of the scraper.

    Reads URLs from 'urls.csv', initializes the stealth Playwright browser,
    and iterates through each URL to process it. Enforces a random sleep
    between requests to avoid detection.
    """
    # Ensure output directory exists
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    # Read URLs
    urls = []
    if os.path.exists('data/urls.csv'):
        with open('data/urls.csv', 'r') as f:
            for line in f:
                line = line.strip()
                if line:
                    urls.append(line)
    else:
        logger.error("data/urls.csv not found!")
        return

    async with async_playwright() as playwright:
        context, browser = await create_stealth_context(playwright)
        
        for url in urls:
            await process_url(context, url)
            await random_sleep(5, 10) # Long pause between properties
            
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
