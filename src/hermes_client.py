"""
Hermes Client for WhatsApp Business Integration
This module handles integration with the Hermes system for WhatsApp message delivery
"""

import requests
import logging
from typing import Dict, List, Optional


class HermesClient:
    """Client for Hermes WhatsApp Business API"""

    def __init__(self, config: dict):
        self.config = config
        self.whatsapp_config = config.get('whatsapp', {})
        self.api_endpoint = self.whatsapp_config.get('hermes_api_endpoint', '')
        self.api_key = self.whatsapp_config.get('hermes_api_key', '')
        self.recipients = self.whatsapp_config.get('recipients', [])
        self.logger = logging.getLogger(__name__)

        if not self.api_endpoint:
            self.logger.warning("Hermes API endpoint not configured")
        if not self.api_key:
            self.logger.warning("Hermes API key not configured")

    def send_message(self, message: str, recipient: Optional[str] = None) -> bool:
        """Send message via Hermes WhatsApp API

        Args:
            message: The message text to send
            recipient: Optional specific recipient. If not provided, sends to all configured recipients

        Returns:
            bool: True if successful, False otherwise
        """
        recipients_to_send = [recipient] if recipient else self.recipients

        if not recipients_to_send:
            self.logger.error("No recipients configured")
            return False

        success_count = 0

        for phone_number in recipients_to_send:
            try:
                result = self._send_via_hermes(phone_number, message)
                if result:
                    success_count += 1
                    self.logger.info(f"Message sent successfully to {phone_number}")
                else:
                    self.logger.warning(f"Failed to send to {phone_number}")

            except Exception as e:
                self.logger.error(f"Error sending to {phone_number}: {e}")

        return success_count == len(recipients_to_send)

    def _send_via_hermes(self, phone_number: str, message: str) -> bool:
        """Send message via Hermes API

        NOTE: This is a template implementation. Customize this based on your
        actual Hermes API documentation.

        Common Hermes API patterns:
        - REST API with POST endpoint
        - Authentication via API key or bearer token
        - JSON body with phone number and message
        """

        if not self.api_endpoint:
            self.logger.error("Hermes API endpoint not configured")
            return False

        try:
            # Example: REST API call
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }

            payload = {
                'to': phone_number,
                'message': message,
                'type': 'text'
                # Add other required fields based on Hermes API spec
            }

            response = requests.post(
                self.api_endpoint,
                json=payload,
                headers=headers,
                timeout=30
            )

            response.raise_for_status()
            result = response.json()

            # Check for success response (customize based on actual API)
            if result.get('success', False) or response.status_code == 200:
                return True
            else:
                self.logger.error(f"Hermes API returned error: {result}")
                return False

        except requests.exceptions.RequestException as e:
            self.logger.error(f"HTTP error calling Hermes API: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error calling Hermes API: {e}")
            return False

    def send_with_retry(self, message: str, max_retries: int = 3) -> bool:
        """Send message with retry logic

        Args:
            message: The message to send
            max_retries: Maximum number of retry attempts

        Returns:
            bool: True if successful, False otherwise
        """
        for attempt in range(1, max_retries + 1):
            try:
                self.logger.info(f"Sending message (attempt {attempt}/{max_retries})")
                success = self.send_message(message)

                if success:
                    return True

                if attempt < max_retries:
                    self.logger.warning(f"Send failed, retrying... ({attempt}/{max_retries})")

            except Exception as e:
                self.logger.error(f"Error in send_with_retry attempt {attempt}: {e}")

        self.logger.error(f"Failed to send message after {max_retries} attempts")
        return False

    def test_connection(self) -> bool:
        """Test Hermes API connection

        Returns:
            bool: True if connection successful, False otherwise
        """
        self.logger.info("Testing Hermes connection...")

        if not self.api_endpoint:
            self.logger.error("Cannot test: API endpoint not configured")
            return False

        try:
            # Try to send a test message or ping the API
            test_message = "🧪 Test message from OpenClaw News Skill"

            # Send to first recipient only for testing
            if self.recipients:
                return self.send_message(test_message, recipient=self.recipients[0])
            else:
                self.logger.error("No recipients configured for test")
                return False

        except Exception as e:
            self.logger.error(f"Hermes connection test failed: {e}")
            return False


class AlternativeWhatsAppClient:
    """
    Alternative: Direct WhatsApp Business API implementation
    Use this if Hermes is not available
    """

    def __init__(self, config: dict):
        self.config = config
        self.whatsapp_config = config.get('whatsapp', {})
        self.phone_number_id = self.whatsapp_config.get('phone_number_id', '')
        self.access_token = self.whatsapp_config.get('access_token', '')
        self.recipients = self.whatsapp_config.get('recipients', [])
        self.logger = logging.getLogger(__name__)

    def send_via_whatsapp_api(self, phone_number: str, message: str) -> bool:
        """Send via Meta WhatsApp Business API directly

        Reference: https://developers.facebook.com/docs/whatsapp/cloud-api
        """
        if not self.phone_number_id or not self.access_token:
            self.logger.error("WhatsApp Business API credentials not configured")
            return False

        url = f"https://graph.facebook.com/v17.0/{self.phone_number_id}/messages"

        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }

        payload = {
            'messaging_product': 'whatsapp',
            'to': phone_number,
            'type': 'text',
            'text': {
                'body': message
            }
        }

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            return True

        except Exception as e:
            self.logger.error(f"WhatsApp API error: {e}")
            return False


def test_hermes():
    """Test Hermes connection"""
    import yaml

    with open('config/config.yaml', 'r') as f:
        config = yaml.safe_load(f)

    client = HermesClient(config)
    success = client.test_connection()

    if success:
        print("✅ Hermes connection successful!")
    else:
        print("❌ Hermes connection failed!")
        print("Please configure your Hermes API credentials in config/config.yaml")


if __name__ == '__main__':
    test_hermes()
