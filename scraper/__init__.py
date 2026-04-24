"""Semi-automated web scraper tool."""

from scraper.browser import BrowserManager
from scraper.cookies import CookieManager
from scraper.interaction import UserInteraction
from scraper.scraper import Scraper

__all__ = ['BrowserManager', 'CookieManager', 'UserInteraction', 'Scraper']
__version__ = '1.0.0'
