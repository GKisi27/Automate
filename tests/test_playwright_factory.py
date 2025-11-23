import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from src.core.playwright_factory import create_stealth_context

@pytest.mark.asyncio
async def test_create_stealth_context(mock_playwright):
    """Test that create_stealth_context configures the browser and context correctly."""
    playwright, browser, context, page = mock_playwright
    
    # Mock stealth_async (since we can't easily test the actual stealth logic without a real browser)
    # However, in our code we use Stealth().apply_stealth_async(page) inside scrape_estates.py, 
    # but playwright_factory.py uses manual patching.
    # Wait, checking playwright_factory.py content...
    # It uses context.add_init_script.
    
    ctx, br = await create_stealth_context(playwright)
    
    assert br == browser
    assert ctx == context
    
    # Verify browser launch
    playwright.chromium.launch.assert_called_once_with(headless=False)
    
    # Verify context creation with specific args
    browser.new_context.assert_called_once()
    call_kwargs = browser.new_context.call_args.kwargs
    assert call_kwargs['viewport'] == {'width': 1920, 'height': 1080}
    assert call_kwargs['locale'] == 'en-AU'
    
    # Verify init script added
    context.add_init_script.assert_called()
