"""Browser automation core module using Playwright."""
import json
from pathlib import Path
from typing import Optional, List, Dict, Any
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page


class BrowserManager:
    """Manages browser instances and contexts for web scraping."""
    
    def __init__(
        self,
        headless: bool = False,
        timeout: int = 30000,
        user_data_dir: Optional[str] = None
    ):
        """
        Initialize the BrowserManager.
        
        Args:
            headless: Whether to run browser in headless mode.
            timeout: Default timeout for operations in milliseconds.
            user_data_dir: Path to user data directory for persistence.
        """
        self.headless = headless
        self.timeout = timeout
        self.user_data_dir = user_data_dir
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None
    
    def start(self) -> Page:
        """
        Start the browser and return a page instance.
        
        Returns:
            A Playwright Page instance.
        """
        if self._playwright is None:
            self._playwright = sync_playwright().start()
        
        if self._browser is None:
            launch_options = {
                'headless': self.headless,
                'args': [
                    '--disable-blink-features=AutomationControlled',
                    '--disable-infobars',
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                ]
            }
            
            if self.user_data_dir:
                self._browser = self._playwright.chromium.launch_persistent_context(
                    user_data_dir=self.user_data_dir,
                    **launch_options
                )
                self._context = self._browser
                self._page = self._context.pages[0] if self._context.pages else self._context.new_page()
            else:
                self._browser = self._playwright.chromium.launch(**launch_options)
                self._context = self._browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                self._page = self._context.new_page()
        
        self._page.set_default_timeout(self.timeout)
        return self._page
    
    def navigate(self, url: str, wait_until: str = 'domcontentloaded') -> Page:
        """
        Navigate to a URL.
        
        Args:
            url: The URL to navigate to.
            wait_until: When to consider navigation complete.
                        Options: 'domcontentloaded', 'load', 'networkidle', 'commit'.
        
        Returns:
            The Page instance.
        """
        if not self._page:
            self.start()
        
        self._page.goto(url, wait_until=wait_until, timeout=self.timeout)
        return self._page
    
    def wait_for_selector(
        self,
        selector: str,
        timeout: Optional[int] = None,
        state: str = 'visible'
    ) -> Any:
        """
        Wait for a selector to appear.
        
        Args:
            selector: CSS selector to wait for.
            timeout: Timeout in milliseconds.
            state: State to wait for ('attached', 'detached', 'visible', 'hidden').
        
        Returns:
            The element handle.
        """
        if not self._page:
            self.start()
        
        return self._page.wait_for_selector(
            selector,
            timeout=timeout or self.timeout,
            state=state
        )
    
    def get_page_content(self) -> str:
        """
        Get the current page's HTML content.
        
        Returns:
            The full HTML content of the page.
        """
        if not self._page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        return self._page.content()
    
    def get_page_title(self) -> str:
        """
        Get the current page's title.
        
        Returns:
            The page title.
        """
        if not self._page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        return self._page.title()
    
    def get_current_url(self) -> str:
        """
        Get the current page's URL.
        
        Returns:
            The current URL.
        """
        if not self._page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        return self._page.url
    
    def scroll_to_bottom(self, wait_time: int = 500) -> None:
        """
        Scroll to the bottom of the page, useful for infinite scroll pages.
        
        Args:
            wait_time: Time to wait between scrolls in milliseconds.
        """
        if not self._page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        previous_height = self._page.evaluate('document.body.scrollHeight')
        
        while True:
            self._page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            self._page.wait_for_timeout(wait_time)
            
            new_height = self._page.evaluate('document.body.scrollHeight')
            if new_height == previous_height:
                break
            previous_height = new_height
    
    def execute_script(self, script: str, *args) -> Any:
        """
        Execute JavaScript in the page context.
        
        Args:
            script: JavaScript code to execute.
            args: Arguments to pass to the script.
        
        Returns:
            The result of the script execution.
        """
        if not self._page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        return self._page.evaluate(script, *args)
    
    def take_screenshot(self, path: str, full_page: bool = False) -> None:
        """
        Take a screenshot of the current page.
        
        Args:
            path: Path to save the screenshot.
            full_page: Whether to take a full-page screenshot.
        """
        if not self._page:
            raise RuntimeError("Browser not started. Call start() first.")
        
        self._page.screenshot(path=path, full_page=full_page)
    
    def close(self) -> None:
        """Close the browser and clean up resources."""
        if self._browser:
            self._browser.close()
            self._browser = None
            self._context = None
            self._page = None
        
        if self._playwright:
            self._playwright.stop()
            self._playwright = None
    
    @property
    def page(self) -> Optional[Page]:
        """Get the current page instance."""
        return self._page
    
    @property
    def context(self) -> Optional[BrowserContext]:
        """Get the current browser context."""
        return self._context
    
    @property
    def browser(self) -> Optional[Browser]:
        """Get the current browser instance."""
        return self._browser
