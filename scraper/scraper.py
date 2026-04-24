"""Main scraper module that integrates all components."""
import time
from pathlib import Path
from typing import Optional
from rich.console import Console

from scraper.browser import BrowserManager
from scraper.cookies import CookieManager
from scraper.interaction import UserInteraction


class Scraper:
    """Main semi-automated web scraper class."""
    
    def __init__(
        self,
        headless: bool = False,
        timeout: int = 30000,
        cookies_file: Optional[str] = None
    ):
        """
        Initialize the Scraper.
        
        Args:
            headless: Whether to run browser in headless mode.
            timeout: Default timeout in milliseconds.
            cookies_file: Path to cookies file for persistence.
        """
        self.headless = headless
        self.timeout = timeout
        self.cookies_file = cookies_file
        
        self.console = Console()
        self.browser_manager = BrowserManager(
            headless=headless,
            timeout=timeout
        )
        self.cookie_manager = CookieManager(cookies_file)
        self.interaction = UserInteraction(self.console)
        
        self._started = False
    
    def _start(self) -> None:
        """Start the browser and load cookies if available."""
        if self._started:
            return
        
        # Start browser
        self.console.print("[bold blue]🚀 Starting browser...[/bold blue]")
        self.browser_manager.start()
        
        # Load cookies if available
        if self.cookies_file:
            self.console.print("[bold blue]🍪 Loading saved cookies...[/bold blue]")
            cookies = self.cookie_manager.load_cookies()
            if cookies:
                self.cookie_manager.apply_to_context(self.browser_manager.context)
                self.console.print(f"[dim]  - Loaded {len(cookies)} cookies[/dim]")
        
        self._started = True
    
    def scrape(
        self,
        url: str,
        output_path: str = "output.html",
        wait_time: int = 2000,
        auto_detect_verification: bool = True
    ) -> bool:
        """
        Scrape a website with semi-automated handling.
        
        Args:
            url: The URL to scrape.
            output_path: Path to save the output HTML.
            wait_time: Time to wait after page load in milliseconds.
            auto_detect_verification: Whether to auto-detect login/captcha pages.
        
        Returns:
            True if scraping was successful, False otherwise.
        """
        try:
            # Start the browser
            self._start()
            
            # Display welcome message
            self.interaction.display_welcome(url)
            
            # Navigate to the URL
            self.console.print(f"\n[bold blue]🌐 Navigating to: {url}[/bold blue]")
            self.browser_manager.navigate(url)
            
            # Wait for initial page load
            self.console.print("[dim]  - Waiting for page to load...[/dim]")
            time.sleep(wait_time / 1000)
            
            # Check if verification is needed
            if auto_detect_verification:
                needs_verification = self._check_verification_needed()
                
                if needs_verification:
                    self.console.print("\n[bold yellow]⚠️ Verification detected![/bold yellow]")
                    
                    # Ask user what to do
                    action = self._ask_verification_action()
                    
                    if action == "login":
                        if not self.interaction.guide_login():
                            return False
                    elif action == "captcha":
                        if not self.interaction.guide_captcha():
                            return False
                    elif action == "skip":
                        self.console.print("[bold yellow]⚠️ Skipping verification step...[/bold yellow]")
                    elif action == "quit":
                        return False
                    
                    # Wait a bit after user action
                    self.console.print("[dim]  - Waiting for page to stabilize...[/dim]")
                    time.sleep(wait_time / 1000)
            
            # Wait for user confirmation to proceed
            self.console.print("\n" + "=" * 60)
            self.console.print("[bold cyan]📋 Ready to capture page content[/bold cyan]")
            self.console.print("[dim]You can now interact with the browser if needed.[/dim]")
            self.console.print("[dim]When you're ready, press Enter to capture the page.[/dim]")
            self.console.print("=" * 60)
            
            if not self.interaction.wait_for_user_confirmation(
                "Press Enter to capture the page content..."
            ):
                return False
            
            # Capture the page content
            self.console.print("\n[bold blue]📸 Capturing page content...[/bold blue]")
            
            # Wait a bit more to ensure everything is loaded
            time.sleep(wait_time / 1000)
            
            # Get page information
            page_title = self.browser_manager.get_page_title()
            page_url = self.browser_manager.get_current_url()
            page_content = self.browser_manager.get_page_content()
            
            self.console.print(f"[dim]  - Page Title: {page_title}[/dim]")
            self.console.print(f"[dim]  - Current URL: {page_url}[/dim]")
            self.console.print(f"[dim]  - Content size: {len(page_content)} characters[/dim]")
            
            # Save cookies if cookies file is specified
            if self.cookies_file:
                self.console.print("[bold blue]🍪 Saving cookies...[/bold blue]")
                cookies = self.cookie_manager.get_cookies_from_context(
                    self.browser_manager.context
                )
                if self.cookie_manager.save_cookies(cookies):
                    self.console.print(f"[dim]  - Saved {len(cookies)} cookies to {self.cookies_file}[/dim]")
            
            # Save the page content
            self.console.print(f"[bold blue]💾 Saving content to: {output_path}[/bold blue]")
            self._save_content(page_content, output_path)
            
            # Display final result
            self.interaction.display_final_result(
                output_path=output_path,
                page_title=page_title,
                page_url=page_url
            )
            
            return True
            
        except Exception as e:
            self.console.print(f"\n[bold red]❌ Error during scraping: {str(e)}[/bold red]")
            import traceback
            self.console.print(traceback.format_exc())
            return False
    
    def _check_verification_needed(self) -> bool:
        """
        Check if the current page requires verification (login or captcha).
        
        Returns:
            True if verification is likely needed, False otherwise.
        """
        page = self.browser_manager.page
        if not page:
            return False
        
        try:
            # Get page content and URL
            page_content = page.content().lower()
            current_url = page.url.lower()
            
            # Common indicators for login pages
            login_indicators = [
                'login', 'signin', 'sign-in', 'log-in',
                'username', 'password', 'email',
                'forgot password', 'reset password',
                'remember me', 'keep me signed in',
            ]
            
            # Common indicators for captcha pages
            captcha_indicators = [
                'captcha', 'recaptcha', 'hcaptcha',
                'verification', 'verify you are human',
                'robot', 'not a robot', 'i\'m not a robot',
                'security check', 'anti-bot',
            ]
            
            # Count matches
            login_count = sum(1 for indicator in login_indicators if indicator in page_content)
            captcha_count = sum(1 for indicator in captcha_indicators if indicator in page_content)
            
            # Check URL patterns
            url_login_patterns = ['/login', '/signin', '/auth', '/account/login']
            url_has_login = any(pattern in current_url for pattern in url_login_patterns)
            
            # Decision logic
            if url_has_login or login_count >= 3:
                return True
            if captcha_count >= 2:
                return True
            
            return False
            
        except Exception:
            # If any error occurs during detection, assume no verification needed
            return False
    
    def _ask_verification_action(self) -> str:
        """
        Ask the user what action to take for verification.
        
        Returns:
            The action chosen by the user: 'login', 'captcha', 'skip', or 'quit'.
        """
        self.console.print("\n[bold yellow]What would you like to do?[/bold yellow]")
        self.console.print("  [1] Login - I need to log in to this website")
        self.console.print("  [2] Captcha - I need to solve a captcha")
        self.console.print("  [3] Skip - Skip this step and proceed")
        self.console.print("  [4] Quit - Exit the tool")
        
        while True:
            choice = self.console.input("\n[bold green]Enter your choice (1-4): [/bold green]").strip()
            
            if choice == '1':
                return 'login'
            elif choice == '2':
                return 'captcha'
            elif choice == '3':
                return 'skip'
            elif choice == '4':
                return 'quit'
            else:
                self.console.print("[bold red]Invalid choice. Please enter 1, 2, 3, or 4.[/bold red]")
    
    def _save_content(self, content: str, output_path: str) -> None:
        """
        Save the page content to a file.
        
        Args:
            content: The HTML content to save.
            output_path: Path to the output file.
        """
        output_file = Path(output_path)
        
        # Create directory if it doesn't exist
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Write the content
        with open(output_file, 'w', encoding='utf-8') as f:
            # Add a comment with metadata
            f.write(f"<!-- Scraped by Semi-Automated Web Scraper -->\n")
            f.write(f"<!-- Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')} -->\n")
            f.write(f"<!-- URL: {self.browser_manager.get_current_url()} -->\n")
            f.write(f"<!-- Title: {self.browser_manager.get_page_title()} -->\n")
            f.write("\n")
            f.write(content)
        
        self.console.print(f"[dim]  - Content saved to: {output_file.absolute()}[/dim]")
    
    def close(self) -> None:
        """Close the browser and clean up resources."""
        self.console.print("\n[bold blue]🔒 Closing browser...[/bold blue]")
        self.browser_manager.close()
        self._started = False
        self.console.print("[bold green]✅ Done![/bold green]")
