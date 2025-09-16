from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import base64
from contextlib import asynccontextmanager

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'jharkhand_tourism')]

# Helper functions for datetime serialization
def prepare_for_mongo(data):
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat()
    return data

def parse_from_mongo(item):
    if isinstance(item, dict):
        for key, value in item.items():
            if isinstance(value, str) and 'T' in value:
                try:
                    item[key] = datetime.fromisoformat(value.replace('Z', '+00:00'))
                except:
                    pass
    return item

# Define Models
class Destination(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    location: str
    category: str  # eco, cultural, adventure, festivals
    images: List[str] = []
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    best_time_to_visit: str
    entry_fee: Optional[str] = None
    nearby_attractions: List[str] = []
    eco_tips: List[str] = []
    cultural_significance: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class DestinationCreate(BaseModel):
    name: str
    description: str
    location: str
    category: str
    images: List[str] = []
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    best_time_to_visit: str
    entry_fee: Optional[str] = None
    nearby_attractions: List[str] = []
    eco_tips: List[str] = []
    cultural_significance: Optional[str] = None

class Itinerary(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_name: str
    days: int
    interests: List[str]
    budget: str
    destinations: List[str]
    activities: List[str]
    accommodation_suggestions: List[str]
    transport_suggestions: List[str]
    total_cost_estimate: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ItineraryRequest(BaseModel):
    user_name: str
    days: int
    interests: List[str]
    budget: str
    special_requirements: Optional[str] = None

class LocalGuide(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    specialization: str
    location: str
    contact: str
    rating: float = 0.0
    reviews_count: int = 0
    languages: List[str] = []
    description: str
    price_per_day: str
    availability: List[str] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class LocalGuideCreate(BaseModel):
    name: str
    specialization: str
    location: str
    contact: str
    languages: List[str] = []
    description: str
    price_per_day: str
    availability: List[str] = []

class Event(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    location: str
    date: str
    category: str  # festival, fair, cultural
    images: List[str] = []
    registration_required: bool = False
    registration_link: Optional[str] = None
    cultural_significance: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class EventCreate(BaseModel):
    name: str
    description: str
    location: str
    date: str
    category: str
    images: List[str] = []
    registration_required: bool = False
    registration_link: Optional[str] = None
    cultural_significance: Optional[str] = None

class ChatMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str
    user_message: str
    bot_response: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ChatRequest(BaseModel):
    session_id: str
    message: str

class SearchQuery(BaseModel):
    query: str
    category: Optional[str] = None

# Simple AI response generator (replaces LLM dependency)
def generate_ai_response(message: str, context: str = "tourism") -> str:
    """Simple rule-based response generator for tourism queries"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ['waterfall', 'hundru', 'dassam', 'jonha']):
        return "Jharkhand is famous for its spectacular waterfalls! Hundru Falls (98m), Dassam Falls, and Jonha Falls are must-visit destinations. The best time to visit is during monsoon (July-September) when the water flow is at its peak. Don't forget to carry waterproof gear and follow eco-friendly practices."
    
    elif any(word in message_lower for word in ['wildlife', 'tiger', 'elephant', 'betla']):
        return "Betla National Park is Jharkhand's premier wildlife destination! It's home to tigers, elephants, leopards, and over 200 bird species. The best time to visit is November to April. Book a safari in advance and maintain silence during wildlife viewing. The park also has ancient Palamu Fort ruins."
    
    elif any(word in message_lower for word in ['tribal', 'culture', 'festival', 'karma', 'sarhul']):
        return "Jharkhand's tribal culture is incredibly rich! Major festivals include Karma (August) celebrating nature and harvest, and Sarhul (March) marking the new year. Visit tribal villages to see traditional Sohrai and Khovar wall paintings, learn pottery making, and experience authentic folk music and dance."
    
    elif any(word in message_lower for word in ['itinerary', 'plan', 'trip', 'days']):
        return "I'd be happy to help plan your Jharkhand trip! A typical 3-4 day itinerary could include: Day 1-2: Ranchi (Hundru Falls, Tribal Museum), Day 3: Betla National Park safari, Day 4: Local village visits and handicraft shopping. What's your budget range and main interests?"
    
    elif any(word in message_lower for word in ['eco', 'sustainable', 'green']):
        return "Jharkhand promotes sustainable eco-tourism! Stay in eco-lodges, use local transport, support tribal artisans, and follow the 'Leave No Trace' principle. Many homestays offer authentic experiences while supporting local communities. Always respect wildlife and cultural sites."
    
    elif any(word in message_lower for word in ['food', 'eat', 'cuisine']):
        return "Jharkhand offers delicious tribal and regional cuisine! Try traditional dishes like Dhuska (rice flour fritters), Handia (rice beer), Bamboo shoot curry, and various millet-based preparations. Many restaurants serve authentic tribal food with locally sourced ingredients."
    
    else:
        return "Welcome to Jharkhand Eco-Tourism! I can help you with information about waterfalls, wildlife sanctuaries, tribal culture, festivals, eco-friendly travel tips, and itinerary planning. What would you like to know more about?"

# Seed data
SAMPLE_DESTINATIONS = [
    {
        "name": "Hundru Falls",
        "description": "One of the most spectacular waterfalls in Jharkhand, cascading from a height of 98 meters",
        "location": "Ranchi",
        "category": "eco",
        "images": ["https://images.unsplash.com/photo-1506905925346-21bda4d32df4"],
        "latitude": 23.4186,
        "longitude": 85.6081,
        "best_time_to_visit": "October to March",
        "entry_fee": "₹20 per person",
        "nearby_attractions": ["Jonha Falls", "Rock Garden"],
        "eco_tips": ["Carry reusable water bottles", "Don't litter", "Respect local wildlife"],
        "cultural_significance": "Sacred to local tribal communities"
    },
    {
        "name": "Betla National Park",
        "description": "Rich wildlife sanctuary famous for tigers, elephants, and diverse flora",
        "location": "Palamu",
        "category": "eco",
        "images": ["https://images.unsplash.com/photo-1441974231531-c6227db76b6e"],
        "latitude": 23.9167,
        "longitude": 84.1833,
        "best_time_to_visit": "November to April",
        "entry_fee": "₹100 per person",
        "nearby_attractions": ["Palamu Fort", "Kechki"],
        "eco_tips": ["Maintain silence during safari", "Follow park guidelines", "Use eco-friendly transport"],
        "cultural_significance": "Traditional hunting grounds of local tribes"
    },
    {
        "name": "Tribal Museum Ranchi",
        "description": "Comprehensive collection showcasing rich tribal heritage and culture of Jharkhand",
        "location": "Ranchi",
        "category": "cultural",
        "images": ["https://images.unsplash.com/photo-1578662996442-48f60103fc96"],
        "latitude": 23.3441,
        "longitude": 85.3096,
        "best_time_to_visit": "Year round",
        "entry_fee": "₹30 per person",
        "nearby_attractions": ["Tagore Hill", "Kanke Dam"],
        "eco_tips": ["Support local artisans", "Respect cultural artifacts", "Learn about sustainable practices"],
        "cultural_significance": "Preserves 5000 years of tribal history and traditions"
    }
]

SAMPLE_EVENTS = [
    {
        "name": "Karma Festival",
        "description": "Major tribal festival celebrating nature, fertility, and harvest with traditional dance and music",
        "location": "Various tribal villages",
        "date": "2025-08-15",
        "category": "festival",
        "images": ["/images/cultural_heritage_1.png", "/images/cultural_heritage_4.png"],
        "registration_required": False,
        "cultural_significance": "One of the most important festivals for tribal communities in Jharkhand"
    },
    {
        "name": "Sarhul Festival",
        "description": "Spring festival celebrating the blossoming of sal trees with traditional rituals",
        "location": "Tribal areas across Jharkhand",
        "date": "2025-03-21",
        "category": "festival",
        "images": ["/images/cultural_heritage_6.png"],
        "registration_required": False,
        "cultural_significance": "Sacred festival marking the beginning of new year for tribal communities"
    },
    {
        "name": "Traditional Handicrafts Fair",
        "description": "Annual fair showcasing authentic Jharkhand handicrafts including pottery, tribal art, and bamboo crafts",
        "location": "Ranchi Cultural Center",
        "date": "2025-10-15",
        "category": "fair",
        "images": ["/images/cultural_heritage_2.png", "/images/cultural_heritage_5.png"],
        "registration_required": True,
        "registration_link": "https://jharkhandtourism.com/handicrafts-fair",
        "cultural_significance": "Promotes local artisan communities and preserves traditional craft techniques"
    },
    {
        "name": "Sohrai Art Festival",
        "description": "Celebration of traditional Sohrai and Khovar tribal wall paintings with live demonstrations",
        "location": "Hazaribagh villages",
        "date": "2025-11-20",
        "category": "cultural",
        "images": ["/images/cultural_heritage_3.png"],
        "registration_required": False,
        "cultural_significance": "Ancient art form practiced by tribal women, recognized by UNESCO"
    }
]

SAMPLE_GUIDES = [
    {
        "name": "Ramesh Munda",
        "specialization": "Tribal Culture & Heritage",
        "location": "Ranchi",
        "contact": "+91-9876543210",
        "rating": 4.8,
        "reviews_count": 45,
        "languages": ["Hindi", "English", "Mundari"],
        "description": "Expert guide with 15 years experience in tribal culture and traditional crafts",
        "price_per_day": "₹2000-3000",
        "availability": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
    },
    {
        "name": "Sunita Oraon",
        "specialization": "Eco-Tourism & Wildlife",
        "location": "Palamu",
        "contact": "+91-9876543211",
        "rating": 4.9,
        "reviews_count": 62,
        "languages": ["Hindi", "English", "Oraon"],
        "description": "Wildlife expert and eco-tourism specialist with deep forest knowledge",
        "price_per_day": "₹2500-3500",
        "availability": ["Mon", "Wed", "Fri", "Sat", "Sun"]
    }
]

# Lifespan event handler
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    yield
    # Shutdown
    client.close()

# Create the main app with lifespan
app = FastAPI(lifespan=lifespan)

# Add CORS middleware BEFORE creating the router
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Routes
@api_router.get("/")
async def root():
    return {"message": "Jharkhand Eco-Tourism API", "version": "1.0.0"}

# Destinations Routes
@api_router.post("/destinations", response_model=Destination)
async def create_destination(destination: DestinationCreate):
    dest_dict = prepare_for_mongo(destination.model_dump())
    dest_obj = Destination(**dest_dict)
    await db.destinations.insert_one(prepare_for_mongo(dest_obj.model_dump()))
    return dest_obj

@api_router.get("/destinations", response_model=List[Destination])
async def get_destinations(category: Optional[str] = None):
    query = {}
    if category:
        query["category"] = category
    
    destinations = await db.destinations.find(query).to_list(1000)
    return [Destination(**parse_from_mongo(dest)) for dest in destinations]

@api_router.get("/destinations/{destination_id}", response_model=Destination)
async def get_destination(destination_id: str):
    destination = await db.destinations.find_one({"id": destination_id})
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")
    return Destination(**parse_from_mongo(destination))

# Itinerary Routes
@api_router.post("/itinerary/generate", response_model=Itinerary)
async def generate_itinerary(request: ItineraryRequest):
    try:
        # Generate itinerary based on user preferences
        destinations = []
        activities = []
        accommodation = []
        transport = []
        
        # Basic itinerary generation based on interests
        if "Eco-tourism" in request.interests or "Waterfalls" in request.interests:
            destinations.extend(["Hundru Falls", "Jonha Falls", "Dassam Falls"])
            activities.extend(["Waterfall trekking", "Nature photography", "Bird watching"])
        
        if "Wildlife" in request.interests:
            destinations.extend(["Betla National Park", "Palamu Tiger Reserve"])
            activities.extend(["Wildlife safari", "Bird watching", "Nature walks"])
        
        if "Cultural Heritage" in request.interests or "Tribal Villages" in request.interests:
            destinations.extend(["Tribal Museum Ranchi", "Tribal Villages", "Artisan Workshops"])
            activities.extend(["Cultural tours", "Handicraft workshops", "Traditional dance shows"])
        
        if "Adventure Sports" in request.interests:
            destinations.extend(["Netarhat", "Patratu Valley"])
            activities.extend(["Rock climbing", "Trekking", "Camping"])
        
        # Default destinations if none selected
        if not destinations:
            destinations = ["Hundru Falls", "Betla National Park", "Tribal Museum Ranchi"]
            activities = ["Waterfall trekking", "Wildlife safari", "Cultural tour"]
        
        # Accommodation suggestions based on budget
        if "Budget" in request.budget:
            accommodation = ["Eco-lodge", "Budget hotel", "Homestay"]
            transport = ["Government bus", "Shared taxi", "Local transport"]
        elif "Premium" in request.budget:
            accommodation = ["Luxury resort", "Eco-lodge", "Boutique hotel"]
            transport = ["Private vehicle", "Chauffeur service", "Helicopter tours"]
        else:  # Medium budget
            accommodation = ["Eco-lodge", "Tribal homestay", "Mid-range hotel"]
            transport = ["Local taxi", "Private vehicle", "Government bus"]
        
        # Cost estimation
        cost_estimate = f"₹{request.days * 2000}-{request.days * 5000} per person"
        if "Premium" in request.budget:
            cost_estimate = f"₹{request.days * 5000}-{request.days * 15000} per person"
        elif "Budget" in request.budget:
            cost_estimate = f"₹{request.days * 1000}-{request.days * 3000} per person"
        
        itinerary = Itinerary(
            user_name=request.user_name,
            days=request.days,
            interests=request.interests,
            budget=request.budget,
            destinations=destinations[:5],  # Limit to 5 destinations
            activities=activities[:6],  # Limit to 6 activities
            accommodation_suggestions=accommodation[:3],
            transport_suggestions=transport[:3],
            total_cost_estimate=cost_estimate
        )
        
        await db.itineraries.insert_one(prepare_for_mongo(itinerary.model_dump()))
        return itinerary
        
    except Exception as e:
        print(f"Error generating itinerary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate itinerary: {str(e)}")

@api_router.get("/itineraries", response_model=List[Itinerary])
async def get_itineraries():
    itineraries = await db.itineraries.find().to_list(1000)
    return [Itinerary(**parse_from_mongo(itinerary)) for itinerary in itineraries]

# Local Guides Routes
@api_router.post("/guides", response_model=LocalGuide)
async def create_guide(guide: LocalGuideCreate):
    guide_dict = prepare_for_mongo(guide.model_dump())
    guide_obj = LocalGuide(**guide_dict)
    await db.guides.insert_one(prepare_for_mongo(guide_obj.model_dump()))
    return guide_obj

@api_router.get("/guides", response_model=List[LocalGuide])
async def get_guides(location: Optional[str] = None, specialization: Optional[str] = None):
    query = {}
    if location:
        query["location"] = location
    if specialization:
        query["specialization"] = {"$regex": specialization, "$options": "i"}
    
    guides = await db.guides.find(query).to_list(1000)
    return [LocalGuide(**parse_from_mongo(guide)) for guide in guides]

# Events Routes
@api_router.post("/events", response_model=Event)
async def create_event(event: EventCreate):
    event_dict = prepare_for_mongo(event.model_dump())
    event_obj = Event(**event_dict)
    await db.events.insert_one(prepare_for_mongo(event_obj.model_dump()))
    return event_obj

@api_router.get("/events", response_model=List[Event])
async def get_events(category: Optional[str] = None):
    query = {}
    if category:
        query["category"] = category
    
    events = await db.events.find(query).to_list(1000)
    return [Event(**parse_from_mongo(event)) for event in events]

# Chat Routes
@api_router.post("/chat", response_model=Dict[str, Any])
async def chat_with_assistant(request: ChatRequest):
    try:
        # Generate AI response using simple rule-based system
        response = generate_ai_response(request.message)
        
        # Store user message and response
        user_msg = ChatMessage(
            session_id=request.session_id,
            user_message=request.message,
            bot_response=response
        )
        
        await db.chat_messages.insert_one(prepare_for_mongo(user_msg.model_dump()))
        
        return {
            "response": response,
            "session_id": request.session_id
        }
        
    except Exception as e:
        print(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")

@api_router.get("/chat/history/{session_id}")
async def get_chat_history(session_id: str):
    messages = await db.chat_messages.find({"session_id": session_id}).to_list(1000)
    return [ChatMessage(**parse_from_mongo(msg)) for msg in messages]

# Search Routes
@api_router.post("/search")
async def search_content(query: SearchQuery):
    search_term = query.query.lower()
    results = {
        "destinations": [],
        "events": [],
        "guides": []
    }
    
    # Search destinations
    dest_query = {
        "$or": [
            {"name": {"$regex": search_term, "$options": "i"}},
            {"description": {"$regex": search_term, "$options": "i"}},
            {"location": {"$regex": search_term, "$options": "i"}}
        ]
    }
    if query.category:
        dest_query["category"] = query.category
    
    destinations = await db.destinations.find(dest_query).to_list(50)
    results["destinations"] = [Destination(**parse_from_mongo(dest)) for dest in destinations]
    
    # Search events
    event_query = {
        "$or": [
            {"name": {"$regex": search_term, "$options": "i"}},
            {"description": {"$regex": search_term, "$options": "i"}},
            {"location": {"$regex": search_term, "$options": "i"}}
        ]
    }
    events = await db.events.find(event_query).to_list(50)
    results["events"] = [Event(**parse_from_mongo(event)) for event in events]
    
    # Search guides
    guide_query = {
        "$or": [
            {"name": {"$regex": search_term, "$options": "i"}},
            {"specialization": {"$regex": search_term, "$options": "i"}},
            {"location": {"$regex": search_term, "$options": "i"}}
        ]
    }
    guides = await db.guides.find(guide_query).to_list(50)
    results["guides"] = [LocalGuide(**parse_from_mongo(guide)) for guide in guides]
    
    return results

# Initialize sample data
@api_router.post("/seed-data")
async def seed_sample_data():
    try:
        # Clear existing data
        await db.destinations.delete_many({})
        await db.events.delete_many({})
        await db.guides.delete_many({})
        
        # Insert sample destinations
        for dest_data in SAMPLE_DESTINATIONS:
            dest = Destination(**dest_data)
            await db.destinations.insert_one(prepare_for_mongo(dest.model_dump()))
        
        # Insert sample events
        for event_data in SAMPLE_EVENTS:
            event = Event(**event_data)
            await db.events.insert_one(prepare_for_mongo(event.model_dump()))
        
        # Insert sample guides
        for guide_data in SAMPLE_GUIDES:
            guide = LocalGuide(**guide_data)
            await db.guides.insert_one(prepare_for_mongo(guide.model_dump()))
        
        return {"message": "Sample data seeded successfully"}
    
    except Exception as e:
        print(f"Seed data error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to seed data: {str(e)}")

# Include the router in the main app
app.include_router(api_router)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)