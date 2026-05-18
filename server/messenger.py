import os
import json
import httpx
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class MessengerError(Exception):
    """Raised when messenger operations fail."""
    pass


class MessengerClient:
    """Client for sending Slack notifications via webhook."""
    
    def __init__(self) -> None:
        self.webhook_url = os.getenv("SLACK_WEBHOOK_URL")
        if not self.webhook_url:
            raise MessengerError("SLACK_WEBHOOK_URL environment variable not set")
    
    def send_message(self, message: str, channel: Optional[str] = None) -> bool:
        """
        Send a message to Slack via webhook.
        
        Args:
            message: The text content of the message
            channel: Optional specific channel (overrides webhook default)
            
        Returns:
            True if message sent successfully, False otherwise
        """
        try:
            payload = {"text": message}
            
            # Add channel if specified
            if channel:
                payload["channel"] = channel
            
            response = httpx.post(
                self.webhook_url,
                json=payload,
                timeout=10.0,
                follow_redirects=True
            )
            
            response.raise_for_status()
            return True
            
        except httpx.HTTPStatusError as e:
            raise MessengerError(f"HTTP error sending message: {e}")
        except httpx.RequestError as e:
            raise MessengerError(f"Request error sending message: {e}")
        except Exception as e:
            raise MessengerError(f"Unexpected error sending message: {e}")
    
    def test_connection(self) -> bool:
        """Test the webhook connection with a simple message."""
        try:
            return self.send_message("🔔 Messenger connection test successful")
        except MessengerError:
            return False
