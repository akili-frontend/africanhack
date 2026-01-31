"""
Voice callback endpoints
"""
from fastapi import APIRouter, Request, Form
from fastapi.responses import PlainTextResponse
from typing import Optional

from data.store import store
from core.africastalking_client import at_client

router = APIRouter(prefix="/voice", tags=["Voice"])


@router.post("/callback", response_class=PlainTextResponse)
async def voice_callback(
    sessionId: str = Form(...),
    isActive: str = Form(default="1"),
    callerNumber: str = Form(default=""),
    destinationNumber: str = Form(default=""),
    direction: str = Form(default=""),
    dtmfDigits: Optional[str] = Form(default=None)
):
    """
    Africa's Talking Voice callback endpoint
    
    Returns XML response with voice actions (Say, Play, GetDigits, etc.)
    """
    # Check if this is a new order alert call
    pending_call = None
    for call_id, call_data in store.get_all("pending_calls"):
        if call_data.get("merchant_phone") == destinationNumber:
            pending_call = call_data
            break
    
    if pending_call:
        # This is a merchant alert call
        return _handle_merchant_alert_call(pending_call, dtmfDigits)
    
    # Default IVR menu
    return _default_ivr_menu(dtmfDigits)


def _handle_merchant_alert_call(call_data: dict, digits: Optional[str]) -> str:
    """Handle voice call for merchant order alert"""
    order_id = call_data.get("order_id", "unknown")
    amount = call_data.get("total_amount", 0)
    
    if not digits:
        # Initial call - announce new order
        actions = [
            {
                "type": "Say",
                "text": f"Hello! You have a new high-value order. "
                       f"Order ID: {order_id}. "
                       f"Total amount: {amount:,} Tanzanian Shillings. "
                       f"Press 1 to confirm receipt. Press 2 to hear again."
            },
            {
                "type": "GetDigits",
                "timeout": 30,
                "numDigits": 1,
                "finishOnKey": "#"
            }
        ]
    elif digits == "1":
        # Confirmed
        actions = [
            {
                "type": "Say",
                "text": "Thank you! Order receipt confirmed. "
                       "You will receive SMS with order details. Goodbye!"
            }
        ]
        # Clean up pending call
        store.delete("pending_calls", call_data.get("order_id"))
    elif digits == "2":
        # Repeat
        actions = [
            {
                "type": "Say",
                "text": f"New order received. Order ID: {order_id}. "
                       f"Total amount: {amount:,} Tanzanian Shillings. "
                       f"Press 1 to confirm. Press 2 to hear again."
            },
            {
                "type": "GetDigits",
                "timeout": 30,
                "numDigits": 1,
                "finishOnKey": "#"
            }
        ]
    else:
        actions = [
            {
                "type": "Say",
                "text": "Invalid input. Press 1 to confirm order receipt. "
                       "Press 2 to hear the order details again."
            },
            {
                "type": "GetDigits",
                "timeout": 30,
                "numDigits": 1,
                "finishOnKey": "#"
            }
        ]
    
    return at_client.build_voice_response(actions)


def _default_ivr_menu(digits: Optional[str]) -> str:
    """Default IVR menu for general calls"""
    if not digits:
        actions = [
            {
                "type": "Say",
                "text": "Welcome to Duka Kuu. "
                       "Press 1 to check order status. "
                       "Press 2 to speak with support. "
                       "Press 0 to exit."
            },
            {
                "type": "GetDigits",
                "timeout": 30,
                "numDigits": 1,
                "finishOnKey": "#"
            }
        ]
    elif digits == "1":
        actions = [
            {
                "type": "Say",
                "text": "To check order status, please send an SMS with your order ID "
                       "to our shortcode, or dial star 1 2 3 hash. Thank you!"
            }
        ]
    elif digits == "2":
        actions = [
            {
                "type": "Say",
                "text": "Please hold while we connect you to a support agent."
            },
            {
                "type": "Dial",
                "phoneNumbers": ["+255123456789"]  # Support number
            }
        ]
    elif digits == "0":
        actions = [
            {
                "type": "Say",
                "text": "Thank you for calling Duka Kuu. Goodbye!"
            }
        ]
    else:
        actions = [
            {
                "type": "Say",
                "text": "Invalid option. Press 1 for order status. "
                       "Press 2 for support. Press 0 to exit."
            },
            {
                "type": "GetDigits",
                "timeout": 30,
                "numDigits": 1,
                "finishOnKey": "#"
            }
        ]
    
    return at_client.build_voice_response(actions)


@router.post("/events")
async def voice_events(
    sessionId: str = Form(...),
    callSessionState: str = Form(default=""),
    isActive: str = Form(default=""),
    callerNumber: str = Form(default=""),
    destinationNumber: str = Form(default=""),
    direction: str = Form(default=""),
    callStartTime: str = Form(default=""),
    callDurationInSeconds: str = Form(default=""),
    amount: str = Form(default=""),
    currencyCode: str = Form(default="")
):
    """
    Voice call events callback
    
    Receives call lifecycle events (Answered, Completed, etc.)
    """
    event_data = {
        "session_id": sessionId,
        "state": callSessionState,
        "caller": callerNumber,
        "destination": destinationNumber,
        "direction": direction,
        "duration": callDurationInSeconds,
        "timestamp": callStartTime
    }
    
    print(f"[Voice Event] {callSessionState}: {event_data}")
    
    return {"status": "received"}


@router.post("/call-merchant/{merchant_id}")
async def call_merchant(merchant_id: str, message: str = "You have a new notification"):
    """
    Initiate voice call to merchant
    
    Args:
        merchant_id: Merchant ID
        message: Message to deliver via voice
    """
    merchant = store.get("merchants", merchant_id)
    if not merchant:
        return {"error": "Merchant not found"}
    
    # Store message for callback
    store.create("pending_calls", f"manual_{merchant_id}", {
        "merchant_id": merchant_id,
        "merchant_phone": merchant["phone_number"],
        "message": message,
        "call_type": "manual_notification"
    })
    
    result = at_client.make_call([merchant["phone_number"]])
    return result
