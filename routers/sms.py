"""
SMS callback endpoints
"""
from fastapi import APIRouter, Request, Form, BackgroundTasks
from fastapi.responses import PlainTextResponse
from typing import Optional

from services.sms_service import sms_service
from services.chatbot_service import chatbot_service
from utils.validators import normalize_phone_number

router = APIRouter(prefix="/sms", tags=["SMS"])


@router.post("/callback", response_class=PlainTextResponse)
async def sms_callback(
    background_tasks: BackgroundTasks,
    to: str = Form(..., alias="to"),
    from_: str = Form(..., alias="from"),
    text: str = Form(default=""),
    date: str = Form(default=""),
    id: str = Form(default=""),
    linkId: Optional[str] = Form(default=None)
):
    """
    Africa's Talking SMS callback endpoint
    
    Receives incoming SMS messages with:
    - to: Shortcode/number that received the message
    - from: Sender's phone number
    - text: Message content
    - date: Message timestamp
    - id: Message ID
    - linkId: For premium SMS (optional)
    
    Processes message and sends response via SMS
    """
    sender_phone = normalize_phone_number(from_)
    
    # Process the message with AI chatbot integration
    response_text = sms_service.process_incoming_sms(
        phone_number=sender_phone,
        message=text,
        chatbot_service=chatbot_service
    )
    
    # Send response in background
    background_tasks.add_task(
        sms_service.send_sms,
        sender_phone,
        response_text
    )
    
    # Return empty response (AT doesn't expect content)
    return PlainTextResponse(content="")


@router.post("/delivery-report")
async def delivery_report(
    id: str = Form(...),
    status: str = Form(...),
    phoneNumber: str = Form(default=""),
    networkCode: str = Form(default=""),
    failureReason: Optional[str] = Form(default=None)
):
    """
    SMS delivery report callback
    
    Receives delivery status updates for sent messages
    """
    # Log delivery status (could be stored for analytics)
    print(f"[SMS Delivery] ID: {id}, Status: {status}, Phone: {phoneNumber}")
    
    if failureReason:
        print(f"[SMS Failure] Reason: {failureReason}")
    
    return {"status": "received"}


@router.post("/send")
async def send_sms(
    phone_number: str,
    message: str
):
    """
    Send SMS to a single recipient
    
    Args:
        phone_number: Recipient phone in international format
        message: Message content (max 480 chars for concatenated SMS)
    """
    result = sms_service.send_sms(phone_number, message)
    return result


@router.post("/send-bulk")
async def send_bulk_sms(
    recipients: list[str],
    message: str
):
    """
    Send SMS to multiple recipients
    
    Args:
        recipients: List of phone numbers
        message: Message content
    """
    result = sms_service.send_bulk_sms(recipients, message)
    return result


@router.get("/test-chatbot")
async def test_chatbot(
    phone_number: str = "+255712345678",
    message: str = "Hello, what products do you have?"
):
    """
    Test the SMS chatbot without sending actual SMS
    
    Args:
        phone_number: Test phone number
        message: Test message
    """
    response = sms_service.process_incoming_sms(
        phone_number=phone_number,
        message=message,
        chatbot_service=chatbot_service
    )
    
    return {
        "input": message,
        "response": response,
        "response_length": len(response)
    }


@router.get("/chat-history/{phone_number}")
async def get_chat_history(phone_number: str, limit: int = 10):
    """
    Get chat history for a phone number
    
    Args:
        phone_number: Customer phone number
        limit: Max messages to return
    """
    from data.store import store
    
    normalized = normalize_phone_number(phone_number)
    history = store.get_chat_history(normalized, limit=limit)
    
    return {
        "phone_number": normalized,
        "messages": history,
        "count": len(history)
    }
