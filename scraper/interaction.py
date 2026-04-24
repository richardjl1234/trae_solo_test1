"""User interaction module for handling login and captcha verification."""
import time
from typing import Optional, Callable
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn


class UserInteraction:
    """Handles user interactions for web scraping tasks."""
    
    def __init__(self, console: Optional[Console] = None):
        """
        Initialize the UserInteraction handler.
        
        Args:
            console: Rich console instance for output.
        """
        self.console = console or Console()
    
    def display_welcome(self, url: str) -> None:
        """
        Display a welcome message to the user.
        
        Args:
            url: The target URL being scraped.
        """
        self.console.print(Panel.fit(
            "[bold green]Semi-Automated Web Scraper[/bold green]\n\n"
            f"[dim]Target URL:[/dim] {url}\n\n"
            "[yellow]This tool will open the website in a browser window.[/yellow]\n"
            "[yellow]You may need to complete login or captcha verification manually.[/yellow]",
            title="🚀 Web Scraper",
            border_style="blue"
        ))
    
    def wait_for_user_confirmation(
        self,
        message: str = "Press Enter when you have completed the verification...",
        timeout: Optional[int] = None
    ) -> bool:
        """
        Wait for the user to confirm they have completed the required action.
        
        Args:
            message: The message to display to the user.
            timeout: Optional timeout in seconds (not implemented yet).
        
        Returns:
            True if user confirmed, False otherwise.
        """
        self.console.print(f"\n[bold cyan]📝 {message}[/bold cyan]")
        self.console.print("[dim]Type 'skip' to skip this step, or 'quit' to exit.[/dim]")
        
        user_input = Prompt.ask(
            "[bold green]>>[/bold green]",
            default=""
        )
        
        user_input = user_input.strip().lower()
        
        if user_input == 'quit':
            self.console.print("[bold red]❌ User requested to quit. Exiting...[/bold red]")
            return False
        elif user_input == 'skip':
            self.console.print("[bold yellow]⚠️ Skipping this step...[/bold yellow]")
            return True
        else:
            return True
    
    def guide_login(self) -> bool:
        """
        Guide the user through the login process.
        
        Returns:
            True if user indicates they are logged in, False otherwise.
        """
        self.console.print(Panel(
            "[bold yellow]🔐 Login Required[/bold yellow]\n\n"
            "The website appears to require authentication.\n"
            "Please complete the login process in the browser window.\n\n"
            "[dim]Steps to complete:[/dim]\n"
            "  1. Enter your username/email in the browser\n"
            "  2. Enter your password\n"
            "  3. Complete any additional verification (2FA, etc.)\n"
            "  4. Wait for the page to redirect after successful login\n"
            "  5. Return to this terminal and press Enter",
            title="Login Guide",
            border_style="yellow"
        ))
        
        return self.wait_for_user_confirmation(
            "Press Enter when you have successfully logged in..."
        )
    
    def guide_captcha(self) -> bool:
        """
        Guide the user through captcha verification.
        
        Returns:
            True if user indicates they have completed captcha, False otherwise.
        """
        self.console.print(Panel(
            "[bold magenta]🤖 Captcha Verification[/bold magenta]\n\n"
            "The website has detected automated access and requires verification.\n"
            "Please complete the captcha challenge in the browser window.\n\n"
            "[dim]Common captcha types:[/dim]\n"
            "  • Click the 'I'm not a robot' checkbox\n"
            "  • Select images matching a description\n"
            "  • Solve a puzzle or slider\n"
            "  • Enter text from an image\n\n"
            "[dim]After completing the captcha, wait for the page to load,[/dim]\n"
            "[dim]then return to this terminal and press Enter.[/dim]",
            title="Captcha Guide",
            border_style="magenta"
        ))
        
        return self.wait_for_user_confirmation(
            "Press Enter when you have completed the captcha verification..."
        )
    
    def display_progress(self, message: str, duration: float = 2.0) -> None:
        """
        Display a progress indicator for a fixed duration.
        
        Args:
            message: The message to display.
            duration: Duration in seconds.
        """
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=self.console
        ) as progress:
            task = progress.add_task(f"[cyan]{message}[/cyan]", total=100)
            steps = int(duration * 10)
            for _ in range(steps):
                progress.advance(task, 100 / steps)
                time.sleep(duration / steps)
            progress.update(task, completed=100)
    
    def display_success(self, message: str) -> None:
        """
        Display a success message.
        
        Args:
            message: The success message.
        """
        self.console.print(f"\n[bold green]✅ {message}[/bold green]")
    
    def display_error(self, message: str) -> None:
        """
        Display an error message.
        
        Args:
            message: The error message.
        """
        self.console.print(f"\n[bold red]❌ {message}[/bold red]")
    
    def display_info(self, message: str) -> None:
        """
        Display an info message.
        
        Args:
            message: The info message.
        """
        self.console.print(f"[bold blue]ℹ️ {message}[/bold blue]")
    
    def confirm_action(self, message: str, default: bool = True) -> bool:
        """
        Ask the user to confirm an action.
        
        Args:
            message: The confirmation message.
            default: Default answer if user presses Enter.
        
        Returns:
            True if user confirms, False otherwise.
        """
        return Confirm.ask(
            f"[bold yellow]❓ {message}[/bold yellow]",
            default=default
        )
    
    def display_final_result(self, output_path: str, page_title: str, page_url: str) -> None:
        """
        Display the final result of the scraping operation.
        
        Args:
            output_path: Path to the saved output file.
            page_title: Title of the scraped page.
            page_url: URL of the scraped page.
        """
        self.console.print("\n" + "=" * 60)
        self.console.print(Panel.fit(
            "[bold green]🎉 Scraping Completed Successfully![/bold green]\n\n"
            f"[dim]Page Title:[/dim] {page_title}\n"
            f"[dim]Page URL:[/dim] {page_url}\n"
            f"[dim]Output File:[/dim] {output_path}\n\n"
            "[cyan]The page content has been saved to the output file.[/cyan]",
            title="✅ Success",
            border_style="green"
        ))
        self.console.print("=" * 60 + "\n")
