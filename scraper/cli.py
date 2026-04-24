"""Command-line interface for the semi-automated web scraper."""
import click
from rich.console import Console
from rich.panel import Panel

console = Console()

@click.command()
@click.argument('url')
@click.option('--output', '-o', default='output.html', help='Output file path (default: output.html)')
@click.option('--headless', '-H', is_flag=True, help='Run browser in headless mode (no visible window)')
@click.option('--timeout', '-t', default=30000, help='Page load timeout in milliseconds (default: 30000)')
@click.option('--wait-time', '-w', default=2000, help='Wait time after page load in milliseconds (default: 2000)')
@click.option('--cookies-file', '-c', default=None, help='Path to cookies file for persistence')
@click.version_option(version='1.0.0')
def main(url, output, headless, timeout, wait_time, cookies_file):
    """
    Semi-automated web scraper tool.
    
    This tool opens a website in a browser, allows you to handle login or
    captcha verification manually, then automatically captures the page content.
    
    URL: The website URL to scrape (e.g., https://example.com)
    """
    console.print(Panel.fit(
        "[bold green]Semi-Automated Web Scraper[/bold green]\n"
        f"[dim]Target URL:[/dim] {url}\n"
        f"[dim]Output file:[/dim] {output}\n"
        f"[dim]Headless mode:[/dim] {headless}",
        title="🚀 Web Scraper",
        border_style="blue"
    ))
    
    # Import here to avoid circular imports
    from scraper.scraper import Scraper
    
    scraper = Scraper(
        headless=headless,
        timeout=timeout,
        cookies_file=cookies_file
    )
    
    try:
        scraper.scrape(url, output, wait_time)
    except Exception as e:
        console.print(f"\n[bold red]Error:[/bold red] {str(e)}")
        import traceback
        console.print(traceback.format_exc())
    finally:
        scraper.close()

if __name__ == '__main__':
    main()
