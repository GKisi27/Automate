import pytest
import os
from unittest.mock import patch, MagicMock, AsyncMock, mock_open
from src.scraper.scrape_estates import download_image, extract_property_data, process_url

@pytest.mark.asyncio
async def test_download_image_success():
    """Test successful image download."""
    mock_session = MagicMock()
    mock_response = AsyncMock()
    mock_response.status = 200
    mock_response.read.return_value = b"image_data"
    
    # Mock the async context manager for session.get
    mock_context = AsyncMock()
    mock_context.__aenter__.return_value = mock_response
    mock_session.get.return_value = mock_context
    
    with patch("builtins.open", mock_open()) as mock_file:
        await download_image(mock_session, "http://example.com/img.jpg", "path/to/img.jpg")
        
        mock_file.assert_called_once_with("path/to/img.jpg", "wb")
        mock_file().write.assert_called_once_with(b"image_data")

@pytest.mark.asyncio
async def test_download_image_failure():
    """Test failed image download."""
    mock_session = AsyncMock()
    mock_response = AsyncMock()
    mock_response.status = 404
    mock_session.get.return_value.__aenter__.return_value = mock_response
    
    with patch("builtins.open", mock_open()) as mock_file:
        await download_image(mock_session, "http://example.com/img.jpg", "path/to/img.jpg")
        
        mock_file.assert_not_called()

@pytest.mark.asyncio
async def test_extract_property_data(mock_playwright):
    """Test data extraction from page."""
    _, _, _, page = mock_playwright
    
    # Mock locators and evaluations
    mock_locator = MagicMock()
    # count() is awaited, so it should be an AsyncMock or return a future
    mock_locator.count = AsyncMock(return_value=1)
    
    # first.inner_text() is awaited
    mock_element = MagicMock()
    mock_element.inner_text = AsyncMock(return_value="Test Description")
    mock_locator.first = mock_element
    
    # page.locator() returns the mock_locator (not awaited)
    # Since page is AsyncMock, page.locator would be AsyncMock by default.
    # We need to force it to be a MagicMock (sync) that returns our mock_locator.
    page.locator = MagicMock(return_value=mock_locator)
    
    page.evaluate.side_effect = [
        ["http://example.com/img1.jpg"], # json_ld
        ["http://example.com/img2.jpg"]  # imgs
    ]
    
    url = "https://www.domain.com.au/123-street-suburb-state-12345"
    data = await extract_property_data(page, url)
    
    assert data['property_id'] == "12345"
    assert data['description'] == "Test Description"
    assert "http://example.com/img1.jpg" in data['images']

@pytest.mark.asyncio
async def test_process_url(mock_playwright):
    """Test processing a URL."""
    _, _, context, page = mock_playwright
    
    # Mock Stealth
    with patch('src.scraper.scrape_estates.Stealth') as MockStealth:
        mock_stealth_instance = MockStealth.return_value
        mock_stealth_instance.apply_stealth_async = AsyncMock()
        
        # Mock extract_property_data
        with patch('src.scraper.scrape_estates.extract_property_data', new_callable=AsyncMock) as mock_extract:
            mock_extract.return_value = {
                'property_id': '12345',
                'description': 'Desc',
                'address': 'Addr',
                'images': ['http://example.com/img.jpg']
            }
            
            # Mock file operations and aiohttp
            with patch("builtins.open", mock_open()), \
                 patch("os.makedirs"), \
                 patch("aiohttp.ClientSession", new_callable=AsyncMock), \
                 patch("src.scraper.scrape_estates.download_image", new_callable=AsyncMock):
                
                await process_url(context, "http://example.com/prop")
                
                context.new_page.assert_called_once()
                mock_stealth_instance.apply_stealth_async.assert_called_once()
                page.goto.assert_called_once()
                mock_extract.assert_called_once()
