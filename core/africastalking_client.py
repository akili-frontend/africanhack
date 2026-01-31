"""
Africa's Talking SDK Client Wrapper
Provides unified interface for SMS, Voice, Airtime services
"""
import africastalking
from typing import List, Dict, Optional, Any
from config import settings


class ATClient:
    """
    Wrapper for Africa's Talking SDK
    Handles SMS, Voice, Airtime, and Application services
    """
    
    def __init__(self):
        """Initialize Africa's Talking SDK"""
        africastalking.initialize(
            username=settings.AT_USERNAME,
            api_key=settings.AT_API_KEY
        )
        
        self.sms = africastalking.SMS
        self.voice = africastalking.Voice
        self.airtime = africastalking.Airtime
        self.application = africastalking.Application
    
    # ==================== SMS Services ====================
    
    def send_sms(
        self,
        message: str,
        recipients: List[str],
        sender_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send SMS to one or more recipients
        
        Args:
            message: SMS content (max 160 chars for single SMS)
            recipients: List of phone numbers in international format
            sender_id: Optional sender ID or shortcode
        
        Returns:
            API response with message status
        """
        try:
            sender = sender_id or settings.AT_SENDER_ID or settings.AT_SHORTCODE
            response = self.sms.send(message, recipients, sender)
            return {
                "success": True,
                "data": response
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def send_bulk_sms(
        self,
        message: str,
        recipients: List[str],
        sender_id: Optional[str] = None,
        enqueue: bool = True
    ) -> Dict[str, Any]:
        """
        Send bulk SMS with queueing for large recipient lists
        
        Args:
            message: SMS content
            recipients: List of phone numbers
            sender_id: Optional sender ID
            enqueue: Whether to enqueue for async delivery
        
        Returns:
            API response
        """
        try:
            sender = sender_id or settings.AT_SENDER_ID or settings.AT_SHORTCODE
            response = self.sms.send(
                message,
                recipients,
                sender,
                enqueue=enqueue
            )
            return {
                "success": True,
                "data": response
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def fetch_messages(self, last_received_id: int = 0) -> Dict[str, Any]:
        """
        Fetch incoming SMS messages
        
        Args:
            last_received_id: ID of last received message for pagination
        
        Returns:
            List of incoming messages
        """
        try:
            response = self.sms.fetch_messages(last_received_id)
            return {
                "success": True,
                "data": response
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    # ==================== Voice Services ====================
    
    def make_call(
        self,
        call_to: List[str],
        call_from: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Initiate voice call to one or more numbers
        
        Args:
            call_to: List of phone numbers to call
            call_from: Africa's Talking phone number
        
        Returns:
            API response with call status
        """
        try:
            caller = call_from or settings.AT_SHORTCODE
            response = self.voice.call(caller, call_to)
            return {
                "success": True,
                "data": response
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def build_voice_response(self, actions: List[Dict]) -> str:
        """
        Build XML response for voice callbacks
        
        Args:
            actions: List of voice actions (Say, Play, GetDigits, etc.)
        
        Returns:
            XML string for voice response
        """
        xml_parts = ['<?xml version="1.0" encoding="UTF-8"?>', '<Response>']
        
        for action in actions:
            action_type = action.get("type")
            
            if action_type == "Say":
                voice = action.get("voice", "en-US-Standard-A")
                text = action.get("text", "")
                xml_parts.append(f'<Say voice="{voice}">{text}</Say>')
            
            elif action_type == "Play":
                url = action.get("url", "")
                xml_parts.append(f'<Play url="{url}"/>')
            
            elif action_type == "GetDigits":
                timeout = action.get("timeout", 30)
                finish_on_key = action.get("finishOnKey", "#")
                num_digits = action.get("numDigits", 1)
                callback_url = action.get("callbackUrl", "")
                prompt = action.get("prompt", "")
                
                xml_parts.append(
                    f'<GetDigits timeout="{timeout}" finishOnKey="{finish_on_key}" '
                    f'numDigits="{num_digits}" callbackUrl="{callback_url}">'
                )
                if prompt:
                    xml_parts.append(f'<Say>{prompt}</Say>')
                xml_parts.append('</GetDigits>')
            
            elif action_type == "Dial":
                phone_numbers = action.get("phoneNumbers", [])
                for number in phone_numbers:
                    xml_parts.append(f'<Dial phoneNumbers="{number}"/>')
            
            elif action_type == "Reject":
                xml_parts.append('<Reject/>')
        
        xml_parts.append('</Response>')
        return '\n'.join(xml_parts)
    
    # ==================== Airtime Services ====================
    
    def send_airtime(
        self,
        phone_number: str,
        amount: int,
        currency_code: str = "TZS"
    ) -> Dict[str, Any]:
        """
        Send airtime to a phone number
        
        Args:
            phone_number: Recipient phone number in international format
            amount: Amount of airtime to send
            currency_code: Currency code (default TZS for Tanzania)
        
        Returns:
            API response with transaction status
        """
        try:
            response = self.airtime.send(
                phone_number=phone_number,
                amount=str(amount),
                currency_code=currency_code
            )
            return {
                "success": True,
                "data": response
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def send_bulk_airtime(
        self,
        recipients: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Send airtime to multiple recipients
        
        Args:
            recipients: List of dicts with phoneNumber, amount, currencyCode
        
        Returns:
            API response with transaction statuses
        """
        try:
            response = self.airtime.send(recipients=recipients)
            return {
                "success": True,
                "data": response
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    # ==================== Application Services ====================
    
    def get_account_balance(self) -> Dict[str, Any]:
        """
        Get Africa's Talking account balance
        
        Returns:
            Account balance information
        """
        try:
            response = self.application.fetch_application_data()
            return {
                "success": True,
                "data": response
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# Global client instance
at_client = ATClient()
