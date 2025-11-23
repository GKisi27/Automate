import asyncio
import random
import logging
import functools

def setup_logging():
    """
    Sets up and configures the logging system.

    Configures logging to output to both a file ('scraper.log') and the console (stdout).
    Sets the logging level to INFO.

    Returns:
        logging.Logger: The configured logger instance.
    """
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("logs/scraper.log"),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

async def random_sleep(min_seconds=2.0, max_seconds=5.0):
    """
    Pauses execution for a random amount of time to simulate human behavior.

    Args:
        min_seconds (float, optional): The minimum sleep duration in seconds. Defaults to 2.0.
        max_seconds (float, optional): The maximum sleep duration in seconds. Defaults to 5.0.
    """
    delay = random.uniform(min_seconds, max_seconds)
    logger.debug(f"Sleeping for {delay:.2f} seconds...")
    await asyncio.sleep(delay)

def retry_action(max_retries=3, delay=2):
    """
    A decorator to retry an async function upon failure with exponential backoff.

    Args:
        max_retries (int, optional): The maximum number of retry attempts. Defaults to 3.
        delay (int, optional): The base delay in seconds between retries. Defaults to 2.

    Returns:
        Callable: The decorated function.
    """
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    logger.warning(f"Attempt {attempt + 1}/{max_retries} failed for {func.__name__}: {e}")
                    if attempt == max_retries - 1:
                        logger.error(f"All {max_retries} attempts failed for {func.__name__}.")
                        raise e
                    await asyncio.sleep(delay * (attempt + 1)) # Exponential-ish backoff
        return wrapper
    return decorator
