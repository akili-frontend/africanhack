"""
USSD callback endpoint
"""
from fastapi import APIRouter, Request, Form
from fastapi.responses import PlainTextResponse

from models.ussd import USSDRequest
from services.ussd_service import ussd_service

router = APIRouter(tags=["USSD"])


@router.post("/ussd", response_class=PlainTextResponse)
async def ussd_callback(
    sessionId: str = Form(...),
    serviceCode: str = Form(...),
    phoneNumber: str = Form(...),
    text: str = Form(default="")
):
    """
    Africa's Talking USSD callback endpoint
    
    Receives POST requests with:
    - sessionId: Unique session identifier
    - serviceCode: USSD code dialed (e.g., *123#)
    - phoneNumber: Customer's phone number
    - text: User input history (e.g., "1*2*3")
    
    Returns plain text response starting with:
    - CON: Continue session (expect more input)
    - END: End session (final response)
    """
    request = USSDRequest(
        sessionId=sessionId,
        serviceCode=serviceCode,
        phoneNumber=phoneNumber,
        text=text
    )
    
    response = ussd_service.process_request(request)
    return PlainTextResponse(content=response)


@router.get("/ussd/test")
async def test_ussd(
    sessionId: str = "test-session-001",
    phoneNumber: str = "+255712345678",
    text: str = ""
):
    """
    Test endpoint for USSD flow (GET request for easy testing)
    
    Example:
    - Main menu: /ussd/test
    - Browse: /ussd/test?text=1
    - Electronics: /ussd/test?text=1*1
    - Product: /ussd/test?text=1*1*11
    """
    request = USSDRequest(
        sessionId=sessionId,
        serviceCode="*123#",
        phoneNumber=phoneNumber,
        text=text
    )
    
    response = ussd_service.process_request(request)
    return {
        "input": text or "(empty - main menu)",
        "response": response,
        "continues": response.startswith("CON")
    }
