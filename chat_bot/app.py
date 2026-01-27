from fastapi import FastAPI
from pydantic import BaseModel
from transformers import pipeline
import re
from typing import Dict, Any

# Initialize models
intent_classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
qa_model = pipeline("question-answering", model="distilbert-base-cased-distilled-squad")

# Hotel intents + tricky questions
HOTEL_INTENTS = [
    "booking_inquiry", "room_availability", "pricing_question", "amenities_question",
    "cancellation_request", "check_in_out", "complaint_issue", "general_greeting",
    "off_topic_question", "personal_question", "inappropriate_request"
]

# Hotel knowledge base for Q&A
HOTEL_CONTEXT = """
BJ Hotel is a luxury hotel located in the city center. We offer 200 rooms including standard, deluxe, and suite options. 
Our amenities include free WiFi, swimming pool, fitness center, spa, restaurant, room service, and valet parking. 
Check-in time is 3 PM and check-out is 11 AM. We accept all major credit cards and offer 24/7 front desk service.
Our restaurant serves international cuisine from 6 AM to 11 PM. The pool is open from 6 AM to 10 PM.
We provide airport shuttle service and have meeting rooms available for business guests.
"""

# Responses
CLERK_RESPONSES = {
    "booking_inquiry": "I'd be happy to help you with your booking! Could you please provide your preferred dates and room type?",
    "room_availability": "Let me check our availability for you. What dates are you looking for?",
    "pricing_question": "Our room rates vary by season and room type. When would you like to stay?",
    "amenities_question": "We offer WiFi, pool, gym, restaurant, and room service. What specific amenities interest you?",
    "cancellation_request": "I can help with cancellations. Please provide your booking reference number.",
    "check_in_out": "Check-in is at 3 PM and check-out is at 11 AM. Do you need early check-in or late check-out?",
    "complaint_issue": "I sincerely apologize for any inconvenience. Please tell me more so I can resolve this immediately.",
    "general_greeting": "Welcome to BJ Hotel! I'm here to assist you with any questions or bookings. How may I help you today?",
    "off_topic_question": "I'm a hotel clerk focused on helping with your stay. Is there anything about BJ Hotel I can assist you with?",
    "personal_question": "I prefer to keep our conversation focused on how I can help with your hotel needs. What can I do for you today?",
    "inappropriate_request": "I'm here to provide professional hotel assistance. How may I help you with your accommodation needs?"
}

app = FastAPI(title="BJ Hotel Assistant Bot")

class UserMessage(BaseModel):
    name: str
    message: str

def is_hotel_related(text: str) -> bool:
    """Check if question is hotel-related"""
    hotel_keywords = ['hotel', 'room', 'booking', 'reservation', 'check', 'amenities', 'service', 'stay', 'guest']
    return any(keyword in text.lower() for keyword in hotel_keywords)

def classify_intent(text: str) -> str:
    """Classify user intent"""
    result = intent_classifier(text, HOTEL_INTENTS)
    return result['labels'][0]

def answer_question(question: str) -> str:
    """Answer hotel-related questions using Q&A model"""
    try:
        result = qa_model(question=question, context=HOTEL_CONTEXT)
        if result['score'] > 0.3:  # Confidence threshold
            return result['answer']
    except:
        pass
    return None

def generate_response(intent: str, user_name: str, message: str) -> str:
    """Generate appropriate response"""
    # Try to answer hotel questions directly
    if is_hotel_related(message) and '?' in message:
        answer = answer_question(message)
        if answer:
            return f"Hello {user_name}! {answer}. Is there anything else I can help you with?"
    
    # Use intent-based response
    base_response = CLERK_RESPONSES.get(intent, "I'm here to help with your hotel needs. What can I assist you with?")
    return f"Hello {user_name}! {base_response}"

@app.post("/chat")
async def chat(request: UserMessage):
    """Hotel assistant with Q&A and defensive responses"""
    try:
        intent = classify_intent(request.message)
        response = generate_response(intent, request.name, request.message)
        
        return {
            "success": True,
            "intent": intent,
            "message": response
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "message": f"Hello {request.name}! I'm experiencing technical difficulties. Please try again."
        }

@app.get("/")
async def root():
    return {"message": "BJ Hotel Assistant Bot is running"}