import pytest
import logging
from unittest.mock import MagicMock, AsyncMock

@pytest.fixture
def mock_logger():
    """Fixture to mock the logger."""
    logger = MagicMock(spec=logging.Logger)
    return logger

@pytest.fixture
def mock_playwright():
    """Fixture to mock Playwright objects."""
    playwright = AsyncMock()
    browser = AsyncMock()
    context = AsyncMock()
    page = AsyncMock()

    playwright.chromium.launch.return_value = browser
    browser.new_context.return_value = context
    context.new_page.return_value = page
    
    return playwright, browser, context, page
