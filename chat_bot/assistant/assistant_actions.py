# assistant_actions.py

ASSISTANT_ACTIONS = {
    "create_user": {
        "description": "Create a new user account",
        "endpoint": "https://hotel-api.com/user",
        "method": "POST"
    },
    "validate_payment": {
        "description": "Validate a user payment",
        "endpoint": "https://hotel-api.com/payment/validate",
        "method": "POST"
    },
    "create_booking": {
        "description": "Create a booking after successful payment",
        "endpoint": "https://hotel-api.com/booking",
        "method": "POST"
    },
    "check_availability": {
        "description": "Check room availability",
        "endpoint": "https://hotel-api.com/rooms/availability",
        "method": "POST"
    }
}
