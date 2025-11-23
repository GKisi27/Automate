import pytest
import asyncio
import logging
from unittest.mock import patch, MagicMock, AsyncMock
from src.core.utils import setup_logging, random_sleep, retry_action

def test_setup_logging():
    """Test that setup_logging returns a logger."""
    # Force reconfiguration for testing
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
        
    logger = setup_logging()
    assert isinstance(logger, logging.Logger)
    assert logger.getEffectiveLevel() == logging.INFO

@pytest.mark.asyncio
async def test_random_sleep():
    """Test that random_sleep sleeps for a duration within the specified range."""
    with patch('asyncio.sleep', new_callable=AsyncMock) as mock_sleep:
        await random_sleep(1.0, 2.0)
        mock_sleep.assert_called_once()
        args, _ = mock_sleep.call_args
        delay = args[0]
        assert 1.0 <= delay <= 2.0

@pytest.mark.asyncio
async def test_retry_action_success():
    """Test that retry_action succeeds without retrying if the function passes."""
    mock_func = AsyncMock(return_value="success")
    decorated_func = retry_action(max_retries=3)(mock_func)
    
    result = await decorated_func()
    assert result == "success"
    assert mock_func.call_count == 1

@pytest.mark.asyncio
async def test_retry_action_failure_then_success():
    """Test that retry_action retries upon failure and eventually succeeds."""
    mock_func = AsyncMock(side_effect=[ValueError("Fail"), "success"])
    decorated_func = retry_action(max_retries=3, delay=0.1)(mock_func)
    
    result = await decorated_func()
    assert result == "success"
    assert mock_func.call_count == 2

@pytest.mark.asyncio
async def test_retry_action_max_retries_exceeded():
    """Test that retry_action raises the exception after max retries."""
    mock_func = AsyncMock(side_effect=ValueError("Fail"))
    decorated_func = retry_action(max_retries=2, delay=0.1)(mock_func)
    
    with pytest.raises(ValueError):
        await decorated_func()
    
    assert mock_func.call_count == 2
