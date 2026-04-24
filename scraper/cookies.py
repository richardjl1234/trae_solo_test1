"""Cookies management and persistence module."""
import json
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import datetime


class CookieManager:
    """Manages cookies for web scraping sessions."""
    
    def __init__(self, cookies_file: Optional[str] = None):
        """
        Initialize the CookieManager.
        
        Args:
            cookies_file: Path to the cookies file for persistence.
        """
        self.cookies_file = Path(cookies_file) if cookies_file else None
        self._cookies: List[Dict[str, Any]] = []
    
    def load_cookies(self) -> List[Dict[str, Any]]:
        """
        Load cookies from the cookies file.
        
        Returns:
            List of cookie dictionaries.
        """
        if not self.cookies_file or not self.cookies_file.exists():
            return []
        
        try:
            with open(self.cookies_file, 'r', encoding='utf-8') as f:
                self._cookies = json.load(f)
            return self._cookies
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Failed to load cookies: {e}")
            return []
    
    def save_cookies(self, cookies: List[Dict[str, Any]]) -> bool:
        """
        Save cookies to the cookies file.
        
        Args:
            cookies: List of cookie dictionaries to save.
        
        Returns:
            True if saved successfully, False otherwise.
        """
        if not self.cookies_file:
            return False
        
        try:
            # Convert cookies to serializable format
            serializable_cookies = []
            for cookie in cookies:
                # Create a copy to avoid modifying the original
                cookie_copy = dict(cookie)
                
                # Handle datetime objects in expires field
                if 'expires' in cookie_copy and cookie_copy['expires'] != -1:
                    try:
                        # Playwright returns expires as timestamp in seconds
                        # Convert to float to ensure it's JSON serializable
                        cookie_copy['expires'] = float(cookie_copy['expires'])
                    except (TypeError, ValueError):
                        # If conversion fails, set to None (session cookie)
                        cookie_copy['expires'] = None
                
                serializable_cookies.append(cookie_copy)
            
            self._cookies = serializable_cookies
            
            # Create directory if it doesn't exist
            self.cookies_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.cookies_file, 'w', encoding='utf-8') as f:
                json.dump(serializable_cookies, f, indent=2, ensure_ascii=False)
            
            return True
        except IOError as e:
            print(f"Warning: Failed to save cookies: {e}")
            return False
    
    def apply_to_context(self, context) -> None:
        """
        Apply cookies to a Playwright browser context.
        
        Args:
            context: Playwright BrowserContext instance.
        """
        if not self._cookies:
            return
        
        # Filter cookies to ensure they are valid for Playwright
        valid_cookies = []
        for cookie in self._cookies:
            # Playwright requires certain fields
            required_fields = ['name', 'value', 'domain']
            if not all(field in cookie for field in required_fields):
                continue
            
            # Create a cookie dict compatible with Playwright
            cookie_dict = {
                'name': cookie['name'],
                'value': cookie['value'],
                'domain': cookie['domain'],
            }
            
            # Add optional fields if present
            if 'path' in cookie:
                cookie_dict['path'] = cookie['path']
            if 'httpOnly' in cookie:
                cookie_dict['httpOnly'] = cookie['httpOnly']
            if 'secure' in cookie:
                cookie_dict['secure'] = cookie['secure']
            if 'sameSite' in cookie:
                cookie_dict['sameSite'] = cookie['sameSite']
            if 'expires' in cookie and cookie['expires'] is not None:
                # Playwright expects expires as a float timestamp in seconds
                try:
                    cookie_dict['expires'] = float(cookie['expires'])
                except (TypeError, ValueError):
                    pass  # Skip if invalid
            
            valid_cookies.append(cookie_dict)
        
        if valid_cookies:
            context.add_cookies(valid_cookies)
    
    def get_cookies_from_context(self, context) -> List[Dict[str, Any]]:
        """
        Get cookies from a Playwright browser context.
        
        Args:
            context: Playwright BrowserContext instance.
        
        Returns:
            List of cookie dictionaries.
        """
        self._cookies = context.cookies()
        return self._cookies
    
    def get_cookie_value(self, name: str, domain: Optional[str] = None) -> Optional[str]:
        """
        Get the value of a specific cookie.
        
        Args:
            name: Name of the cookie.
            domain: Optional domain filter.
        
        Returns:
            Cookie value or None if not found.
        """
        for cookie in self._cookies:
            if cookie.get('name') == name:
                if domain is None or cookie.get('domain') == domain:
                    return cookie.get('value')
        return None
    
    def clear_cookies(self) -> None:
        """Clear all stored cookies."""
        self._cookies = []
        if self.cookies_file and self.cookies_file.exists():
            self.cookies_file.unlink()
    
    @property
    def cookies(self) -> List[Dict[str, Any]]:
        """Get the current list of cookies."""
        return self._cookies
    
    @property
    def has_cookies(self) -> bool:
        """Check if there are any stored cookies."""
        return len(self._cookies) > 0
