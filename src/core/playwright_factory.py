import asyncio
from playwright.async_api import async_playwright, BrowserContext

async def create_stealth_context(playwright) -> BrowserContext:
    """
    Creates a Playwright browser context configured for stealth to evade anti-bot detection.

    This function launches a Chromium browser (headless=False by default for better stealth),
    creates a new context with realistic user attributes (viewport, user agent, locale, etc.),
    and applies the `playwright-stealth` evasions.

    Args:
        playwright (Playwright): The async Playwright instance.

    Returns:
        tuple[BrowserContext, Browser]: A tuple containing the configured BrowserContext and the Browser instance.
    """
    browser = await playwright.chromium.launch(headless=False) # Headless=False is often better for stealth, but can be changed.
    
    # Configure context with realistic attributes
    context = await browser.new_context(
        viewport={'width': 1920, 'height': 1080},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        locale='en-AU',
        timezone_id='Australia/Sydney',
        has_touch=False,
        is_mobile=False,
        permissions=['geolocation'],
        geolocation={'latitude': -33.8688, 'longitude': 151.2093}, # Sydney
        color_scheme='dark'
    )

    # Additional manual patching if needed (stealth_async handles most)
    await context.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
    """)

    return context, browser
