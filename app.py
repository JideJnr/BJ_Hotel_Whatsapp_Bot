from fastapi import FastAPI
from pydantic import BaseModel
import requests
from assistant_actions import ASSISTANT_ACTIONS

app = FastAPI(title="Hotel Assistant")

class UserMessage(BaseModel):
    phone_number: str  # WhatsApp sender
    message: str

class AssistantResponse(BaseModel):
    success: bool
    message: str
    action: str | None = None
    data: dict | None = None

# Health check
@app.get("/")
async def root():
    return {"message": "Assistant API is running"}

# Chat endpoint
@app.post("/chat", response_model=AssistantResponse)
async def chat(request: UserMessage):
    """
    Receives a message from the client (WhatsApp),
    sends it to Hugging Face to determine action,
    then calls the correct hotel endpoint.
    """

    # --- Step 1: Call HF model to extract intent ---
    # For now we mock HF output
    # Replace this later with real HF call
    hf_response = mock_hf_model(request.message)

    action_name = hf_response["action"]
    action_data = hf_response.get("data", {})

    # --- Step 2: Map action to endpoint ---
    action_config = ASSISTANT_ACTIONS.get(action_name)
    if not action_config:
        return AssistantResponse(
            success=False,
            message=f"Sorry, I don't understand how to '{action_name}'.",
            action=None,
            data=None
        )

    # --- Step 3: Call hotel backend endpoint ---
    try:
        response = requests.post(
            action_config["endpoint"],
            json=action_data,
            timeout=5
        )
        response.raise_for_status()
        backend_result = response.json()
    except Exception as e:
        return AssistantResponse(
            success=False,
            message=f"Failed to perform '{action_name}': {str(e)}",
            action=action_name,
            data=action_data
        )

    return AssistantResponse(
        success=True,
        message=f"Action '{action_name}' executed successfully.",
        action=action_name,
        data=backend_result
    )

# --- Mock Hugging Face Model ---
def mock_hf_model(message: str):
    """
    Temporary mock. In production, replace this
    with actual HF model call for intent + slot extraction.
    """
    if "book" in message.lower():
        return {
            "action": "create_booking",
            "data": {
                "user_id": "USER123",
                "room_type": "standard",
                "check_in": "2026-01-17",
                "check_out": "2026-01-19"
            }
        }
    elif "payment" in message.lower():
        return {"action": "validate_payment", "data": {"payment_reference": "TRX123"}}
    else:
        return {"action": "check_availability", "data": {"room_type": "standard"}}
s