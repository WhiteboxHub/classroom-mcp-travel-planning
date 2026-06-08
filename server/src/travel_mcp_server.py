#!/usr/bin/env python3
"""
Travel Planning MCP Server - Educational Mock Implementation

A comprehensive Model Context Protocol server built with FastMCP demonstrating
all core MCP concepts: Tools, Resources, Prompts, Sampling, Elicitation, and Roots.

This server is designed for classroom learning with:
- Mock data only (no real APIs, secrets, or databases)
- Clear educational comments
- Examples of all MCP primitives
- Pseudocode for advanced concepts

CONTROL MODELS (The Core of MCP):
====================================
Tools      - MODEL-CONTROLLED: The LLM decides when to call these
Resources  - APPLICATION-CONTROLLED: The client decides what to expose
Prompts    - USER-CONTROLLED: Users explicitly invoke these workflows
Sampling   - SERVER-REQUESTED, CLIENT-APPROVED: Server asks for LLM generation
Elicitation- SERVER-REQUESTED, USER-MEDIATED: Server asks for user input
Roots      - CLIENT-PROVIDED: Client declares accessible file system areas

Usage:
    python -m travel_mcp_server
    # or
    travel-mcp-server
"""

from datetime import datetime, timedelta
from typing import Optional, List
import json
import random

from mcp.server.fastmcp import FastMCP

# Initialize the MCP server
mcp = FastMCP("travel-planning-server")


# =============================================================================
# TOOLS - Model-Controlled Actions
# =============================================================================
# The language model DECIDES when to call these based on user intent.
# Tools enable autonomous agent behavior (sampling).


@mcp.tool()
def search_flights(
    origin: str,
    destination: str,
    date: str,
    passengers: int = 1,
    max_price: Optional[float] = None
) -> dict:
    """
    Search for available flights between two cities.

    MODEL-CONTROLLED: The LLM decides when to call this based on user needs.

    Args:
        origin: Departure airport code (e.g., SFO, JFK, LAX)
        destination: Arrival airport code (e.g., BCN, MAD, CDG)
        date: Travel date in YYYY-MM-DD format
        passengers: Number of travelers (default: 1)
        max_price: Maximum price per ticket in USD (optional)

    Returns:
        Dictionary with flight options including airlines, times, and prices
    """
    # Educational mock data - demonstrates typical API response structure
    all_flights = [
        {
            "airline": "United Airlines",
            "flight_number": "UA 847",
            "departure": f"{date}T10:00:00",
            "arrival": f"{date}T22:30:00",
            "duration": "12h 30m",
            "stops": 0,
            "price": 650,
            "currency": "USD",
            "cabin_class": "economy",
            "seats_available": 12,
            "amenities": ["wifi", "meals", "entertainment"]
        },
        {
            "airline": "Lufthansa",
            "flight_number": "LH 456",
            "departure": f"{date}T14:30:00",
            "arrival": f"{date}T03:15:00+1",
            "duration": "16h 45m",
            "stops": 1,
            "layover": "FRA",
            "layover_duration": "2h 30m",
            "price": 580,
            "currency": "USD",
            "cabin_class": "economy",
            "seats_available": 8,
            "amenities": ["wifi", "meals"]
        },
        {
            "airline": "Air France",
            "flight_number": "AF 789",
            "departure": f"{date}T18:00:00",
            "arrival": f"{date}T07:30:00+1",
            "duration": "16h 30m",
            "stops": 1,
            "layover": "CDG",
            "layover_duration": "3h 15m",
            "price": 620,
            "currency": "USD",
            "cabin_class": "economy",
            "seats_available": 5,
            "amenities": ["wifi", "meals", "entertainment", "lounge_access"]
        },
        {
            "airline": "Budget Air",
            "flight_number": "BA 123",
            "departure": f"{date}T06:00:00",
            "arrival": f"{date}T22:45:00+1",
            "duration": "18h 45m",
            "stops": 2,
            "layover": "LHR, AMS",
            "layover_duration": "4h 30m total",
            "price": 450,
            "currency": "USD",
            "cabin_class": "economy",
            "seats_available": 20,
            "amenities": ["wifi"]
        }
    ]

    # Filter by max price if provided
    flights = all_flights
    if max_price:
        flights = [f for f in flights if f["price"] <= max_price]

    return {
        "search_metadata": {
            "origin": origin,
            "destination": destination,
            "date": date,
            "passengers": passengers,
            "max_price": max_price,
            "results_count": len(flights),
            "currency": "USD",
            "searched_at": datetime.now().isoformat()
        },
        "flights": flights,
        "educational_note": "This is mock data for classroom learning. In production, this would call a real flight API."
    }


@mcp.tool()
def check_weather(
    city: str,
    date: str,
    days: int = 7
) -> dict:
    """
    Check weather forecast for a destination.

    MODEL-CONTROLLED: The LLM calls this when weather info is needed.

    Args:
        city: City name (e.g., Barcelona, Paris, Tokyo)
        date: Start date in YYYY-MM-DD format
        days: Number of days to forecast (default: 7)

    Returns:
        Dictionary with weather forecast data
    """
    start_date = datetime.strptime(date, "%Y-%m-%d")

    # Mock weather patterns
    weather_types = ["Sunny", "Partly cloudy", "Cloudy", "Light rain", "Showers"]
    forecast_days = []

    for i in range(min(days, 14)):  # Cap at 14 days
        current_date = start_date + timedelta(days=i)

        # Generate realistic-looking mock data
        base_temp = 22
        temp_variation = random.randint(-5, 8)

        forecast_days.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "day_of_week": current_date.strftime("%A"),
            "temperature": {
                "high": base_temp + temp_variation,
                "low": base_temp + temp_variation - 6,
                "unit": "celsius"
            },
            "conditions": weather_types[i % len(weather_types)],
            "precipitation_chance": [10, 20, 40, 60, 70][i % 5],
            "humidity": 60 + (i % 20),
            "wind_speed_kmh": 10 + (i % 15),
            "uv_index": min(11, 4 + (i % 6)),
            "sunrise": "06:30 AM",
            "sunset": "08:45 PM"
        })

    return {
        "location": {
            "city": city,
            "country": "Spain",  # Mock
            "timezone": "Europe/Madrid",
            "coordinates": {"lat": 41.3851, "lon": 2.1734}
        },
        "forecast_period": {
            "start_date": date,
            "end_date": (start_date + timedelta(days=days-1)).strftime("%Y-%m-%d"),
            "days_count": len(forecast_days)
        },
        "forecast": forecast_days,
        "summary": f"Pleasant weather expected with temperatures ranging from {min(d['temperature']['low'] for d in forecast_days)}°C to {max(d['temperature']['high'] for d in forecast_days)}°C",
        "educational_note": "Mock weather data. Real implementation would use weather API."
    }


@mcp.tool()
def search_hotels(
    city: str,
    checkin: str,
    checkout: str,
    guests: int = 2,
    hotel_style: Optional[str] = None,
    max_price_per_night: Optional[float] = None
) -> dict:
    """
    Search for hotel accommodations in a city.

    MODEL-CONTROLLED: LLM decides when to search for hotels.

    Args:
        city: City name (e.g., Barcelona, Madrid, Paris)
        checkin: Check-in date in YYYY-MM-DD format
        checkout: Check-out date in YYYY-MM-DD format
        guests: Number of guests (default: 2)
        hotel_style: Preferred style (boutique, luxury, budget, business)
        max_price_per_night: Maximum price per night in USD

    Returns:
        Dictionary with hotel options
    """
    # Calculate nights
    checkin_date = datetime.strptime(checkin, "%Y-%m-%d")
    checkout_date = datetime.strptime(checkout, "%Y-%m-%d")
    nights = (checkout_date - checkin_date).days

    # Mock hotel data
    all_hotels = [
        {
            "name": "Hotel Arts Barcelona",
            "style": "luxury",
            "rating": 4.7,
            "stars": 5,
            "price_per_night": 275,
            "total_price": 275 * nights,
            "currency": "USD",
            "location": "Beachfront, Olympic Port",
            "distance_to_center_km": 3.2,
            "amenities": ["pool", "spa", "restaurant", "wifi", "gym", "parking", "beach_access"],
            "rooms_available": 3,
            "room_type": "Deluxe Room with Sea View",
            "cancellation_policy": "Free cancellation until 24h before check-in"
        },
        {
            "name": "Cotton House Hotel",
            "style": "boutique",
            "rating": 4.6,
            "stars": 5,
            "price_per_night": 220,
            "total_price": 220 * nights,
            "currency": "USD",
            "location": "Eixample District",
            "distance_to_center_km": 1.5,
            "amenities": ["restaurant", "wifi", "gym", "library"],
            "rooms_available": 2,
            "room_type": "Superior Room",
            "cancellation_policy": "Free cancellation until 48h before check-in"
        },
        {
            "name": "W Barcelona",
            "style": "luxury",
            "rating": 4.5,
            "stars": 5,
            "price_per_night": 310,
            "total_price": 310 * nights,
            "currency": "USD",
            "location": "Barceloneta Beach",
            "distance_to_center_km": 2.8,
            "amenities": ["pool", "spa", "restaurant", "wifi", "bar", "beach_access", "nightclub"],
            "rooms_available": 4,
            "room_type": "Wonderful Room",
            "cancellation_policy": "Free cancellation until 72h before check-in"
        },
        {
            "name": "Barcelo Raval",
            "style": "business",
            "rating": 4.2,
            "stars": 4,
            "price_per_night": 160,
            "total_price": 160 * nights,
            "currency": "USD",
            "location": "Raval District",
            "distance_to_center_km": 0.8,
            "amenities": ["restaurant", "wifi", "gym", "rooftop_terrace", "business_center"],
            "rooms_available": 8,
            "room_type": "Standard Double Room",
            "cancellation_policy": "Free cancellation until 24h before check-in"
        },
        {
            "name": "Generator Barcelona",
            "style": "budget",
            "rating": 4.0,
            "stars": 2,
            "price_per_night": 85,
            "total_price": 85 * nights,
            "currency": "USD",
            "location": "Gracia District",
            "distance_to_center_km": 2.5,
            "amenities": ["wifi", "bar", "terrace", "shared_kitchen"],
            "rooms_available": 12,
            "room_type": "Private Room",
            "cancellation_policy": "Free cancellation until 7 days before check-in"
        }
    ]

    # Filter by style if provided
    hotels = all_hotels
    if hotel_style:
        hotels = [h for h in hotels if h["style"].lower() == hotel_style.lower()]

    # Filter by max price if provided
    if max_price_per_night:
        hotels = [h for h in hotels if h["price_per_night"] <= max_price_per_night]

    return {
        "search_metadata": {
            "city": city,
            "checkin": checkin,
            "checkout": checkout,
            "nights": nights,
            "guests": guests,
            "hotel_style": hotel_style,
            "max_price_per_night": max_price_per_night,
            "results_count": len(hotels),
            "currency": "USD"
        },
        "hotels": hotels,
        "educational_note": "Mock hotel data for learning. Real implementation would call hotel APIs."
    }


@mcp.tool()
def create_calendar_event(
    title: str,
    start_date: str,
    end_date: str,
    location: Optional[str] = None,
    description: Optional[str] = None,
    attendees: Optional[List[str]] = None
) -> dict:
    """
    Create a calendar event for a trip or activity.

    MODEL-CONTROLLED: LLM calls this when user wants to add events to calendar.

    Args:
        title: Event title (e.g., "Barcelona Trip", "Flight to BCN")
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        location: Event location (optional)
        description: Event description (optional)
        attendees: List of attendee emails (optional)

    Returns:
        Dictionary with calendar event details
    """
    event_id = f"event-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    return {
        "status": "created",
        "event_id": event_id,
        "title": title,
        "start_date": start_date,
        "end_date": end_date,
        "location": location,
        "description": description,
        "attendees": attendees or [],
        "calendar_url": f"https://calendar.example.com/events/{event_id}",
        "ics_download": f"https://calendar.example.com/events/{event_id}.ics",
        "reminders": [
            {"time": "1 day before", "method": "email"},
            {"time": "1 hour before", "method": "notification"}
        ],
        "message": "Event added to calendar successfully",
        "educational_note": "Mock calendar integration. Real implementation would use Google Calendar, Outlook, etc."
    }


@mcp.tool()
def send_email(
    to: str,
    subject: str,
    body: str,
    attachments: Optional[List[str]] = None
) -> dict:
    """
    Send an email with trip details or itinerary.

    MODEL-CONTROLLED: LLM decides when to send emails (with user approval).
    NOTE: In production, this should always require explicit user confirmation.

    Args:
        to: Recipient email address
        subject: Email subject line
        body: Email body content
        attachments: List of attachment file paths (optional)

    Returns:
        Dictionary with email sending status
    """
    message_id = f"msg-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    return {
        "status": "sent",
        "message_id": message_id,
        "to": to,
        "subject": subject,
        "body_preview": body[:100] + "..." if len(body) > 100 else body,
        "attachments": attachments or [],
        "sent_at": datetime.now().isoformat(),
        "message": "Email sent successfully",
        "educational_note": "Mock email. Real implementation requires: 1) User approval, 2) SMTP/email API, 3) Authentication"
    }


@mcp.tool()
def build_itinerary(
    destination: str,
    start_date: str,
    end_date: str,
    interests: List[str],
    budget_per_day: Optional[float] = None,
    include_meals: bool = True,
    include_activities: bool = True
) -> dict:
    """
    Build a complete day-by-day travel itinerary.

    MODEL-CONTROLLED: LLM calls this to create structured trip plans.

    Args:
        destination: Destination city
        start_date: Trip start date (YYYY-MM-DD)
        end_date: Trip end date (YYYY-MM-DD)
        interests: List of interests (e.g., ["art", "food", "history"])
        budget_per_day: Budget per day in USD (optional)
        include_meals: Include meal recommendations (default: True)
        include_activities: Include activity recommendations (default: True)

    Returns:
        Dictionary with complete day-by-day itinerary
    """
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    num_days = (end - start).days + 1

    # Mock activities by interest
    activities_db = {
        "art": [
            {"name": "Picasso Museum", "duration": "2 hours", "cost": 15},
            {"name": "Joan Miró Foundation", "duration": "1.5 hours", "cost": 13},
            {"name": "MACBA Contemporary Art", "duration": "2 hours", "cost": 11}
        ],
        "food": [
            {"name": "La Boqueria Market Tour", "duration": "2 hours", "cost": 25},
            {"name": "Tapas Cooking Class", "duration": "3 hours", "cost": 75},
            {"name": "Wine Tasting in Born", "duration": "2 hours", "cost": 45}
        ],
        "history": [
            {"name": "Sagrada Familia Tour", "duration": "2.5 hours", "cost": 26},
            {"name": "Gothic Quarter Walking Tour", "duration": "3 hours", "cost": 20},
            {"name": "Park Güell Visit", "duration": "2 hours", "cost": 10}
        ],
        "architecture": [
            {"name": "Casa Batlló", "duration": "1.5 hours", "cost": 29},
            {"name": "La Pedrera", "duration": "1.5 hours", "cost": 25},
            {"name": "Architecture Walking Tour", "duration": "3 hours", "cost": 30}
        ],
        "beach": [
            {"name": "Barceloneta Beach", "duration": "3 hours", "cost": 0},
            {"name": "Beach Volleyball", "duration": "2 hours", "cost": 10},
            {"name": "Sunset Sailing", "duration": "2 hours", "cost": 55}
        ]
    }

    # Mock restaurants
    restaurants = {
        "breakfast": [
            {"name": "Federal Café", "type": "Café", "cost": 12},
            {"name": "Brunch & Cake", "type": "Brunch", "cost": 18},
            {"name": "Milk Bar", "type": "Breakfast", "cost": 15}
        ],
        "lunch": [
            {"name": "El Xampanyet", "type": "Tapas", "cost": 25},
            {"name": "Can Culleretes", "type": "Catalan", "cost": 30},
            {"name": "La Paradeta", "type": "Seafood", "cost": 35}
        ],
        "dinner": [
            {"name": "Cervecería Catalana", "type": "Tapas", "cost": 40},
            {"name": "Cal Pep", "type": "Seafood", "cost": 55},
            {"name": "Tickets Bar", "type": "Modern Tapas", "cost": 70}
        ]
    }

    # Build daily itinerary
    daily_plans = []
    for day_num in range(num_days):
        current_date = start + timedelta(days=day_num)

        # Select activities based on interests
        day_activities = []
        for interest in interests[:3]:  # Max 3 interests per day
            if interest in activities_db:
                activity = random.choice(activities_db[interest])
                day_activities.append(activity)

        # Select meals
        day_meals = []
        if include_meals:
            day_meals = [
                {
                    "meal": "breakfast",
                    **random.choice(restaurants["breakfast"])
                },
                {
                    "meal": "lunch",
                    **random.choice(restaurants["lunch"])
                },
                {
                    "meal": "dinner",
                    **random.choice(restaurants["dinner"])
                }
            ]

        # Calculate day cost
        activities_cost = sum(a["cost"] for a in day_activities) if include_activities else 0
        meals_cost = sum(m["cost"] for m in day_meals) if include_meals else 0
        total_day_cost = activities_cost + meals_cost

        daily_plans.append({
            "day": day_num + 1,
            "date": current_date.strftime("%Y-%m-%d"),
            "day_of_week": current_date.strftime("%A"),
            "activities": day_activities if include_activities else [],
            "meals": day_meals if include_meals else [],
            "estimated_cost": total_day_cost,
            "notes": f"Day {day_num + 1} focused on {', '.join(interests[:2])}"
        })

    total_trip_cost = sum(d["estimated_cost"] for d in daily_plans)

    return {
        "destination": destination,
        "trip_period": {
            "start_date": start_date,
            "end_date": end_date,
            "duration_days": num_days
        },
        "interests": interests,
        "budget_per_day": budget_per_day,
        "daily_itinerary": daily_plans,
        "summary": {
            "total_activities": sum(len(d["activities"]) for d in daily_plans),
            "total_meals": sum(len(d["meals"]) for d in daily_plans),
            "estimated_total_cost": total_trip_cost,
            "average_cost_per_day": round(total_trip_cost / num_days, 2),
            "currency": "USD"
        },
        "packing_suggestions": [
            "Comfortable walking shoes",
            "Sunscreen and sunglasses",
            "Light jacket for evenings",
            "Camera for architecture",
            "Reusable water bottle"
        ],
        "educational_note": "Mock itinerary builder. Real implementation would use local guides, real-time availability, and user reviews."
    }


# =============================================================================
# RESOURCES - Application-Controlled Context
# =============================================================================
# The CLIENT/APPLICATION decides when to expose these to the model.
# Resources provide context without the model explicitly requesting them.


@mcp.resource("travel://preferences/europe")
def european_travel_preferences() -> str:
    """
    User's travel preferences for European destinations.

    APPLICATION-CONTROLLED: The client decides when to expose this context.
    """
    preferences = {
        "resource_type": "travel_preferences",
        "region": "europe",
        "user_preferences": {
            "preferred_airlines": ["Lufthansa", "Air France", "KLM"],
            "seat_preference": "aisle",
            "meal_preference": "vegetarian",
            "hotel_style": "boutique",
            "hotel_rating_min": 4,
            "accommodation_preferences": {
                "must_have": ["wifi", "breakfast", "central_location"],
                "nice_to_have": ["gym", "spa", "pool"]
            },
            "travel_pace": "moderate",  # slow, moderate, fast
            "interests": ["art", "food", "architecture", "history", "local_culture"],
            "budget_style": "mid_range",  # budget, mid_range, luxury
            "language_skills": ["English", "Spanish"],
            "accessibility_needs": [],
            "dietary_restrictions": ["vegetarian", "no_shellfish"]
        },
        "past_destinations": [
            "Paris", "Barcelona", "Rome", "Amsterdam", "Prague"
        ],
        "favorite_experiences": [
            "Walking tours in historic districts",
            "Local food markets",
            "Small museums over large ones",
            "Outdoor cafes",
            "Street photography"
        ],
        "avoid": [
            "Extreme adventure sports",
            "Late-night clubs",
            "Cruise ships",
            "All-inclusive resorts"
        ]
    }

    return json.dumps(preferences, indent=2)


@mcp.resource("travel://past-trips/Spain-2023")
def spain_2023_trip() -> str:
    """
    Details from user's previous trip to Spain in 2023.

    APPLICATION-CONTROLLED: Client provides this as context for better recommendations.
    """
    trip_data = {
        "resource_type": "past_trip",
        "trip_id": "Spain-2023",
        "destination": "Spain",
        "cities": ["Barcelona", "Madrid", "Seville"],
        "dates": {
            "start": "2023-09-15",
            "end": "2023-09-28",
            "duration_days": 13
        },
        "highlights": [
            {
                "activity": "Sagrada Familia Tour",
                "city": "Barcelona",
                "rating": 5,
                "notes": "Absolutely stunning. Book ahead!"
            },
            {
                "activity": "Flamenco Show",
                "city": "Seville",
                "rating": 5,
                "notes": "Authentic experience at Casa de la Memoria"
            },
            {
                "activity": "Prado Museum",
                "city": "Madrid",
                "rating": 4,
                "notes": "Great art but very crowded. Go early."
            },
            {
                "activity": "Tapas Tour in Born",
                "city": "Barcelona",
                "rating": 5,
                "notes": "Best food experience of the trip!"
            }
        ],
        "hotels_stayed": [
            {
                "name": "Hotel Casa Bonay",
                "city": "Barcelona",
                "rating": 5,
                "notes": "Perfect location, great design, would stay again"
            },
            {
                "name": "Only You Hotel",
                "city": "Madrid",
                "rating": 4,
                "notes": "Beautiful hotel but a bit far from main attractions"
            }
        ],
        "lessons_learned": [
            "Book Sagrada Familia tickets at least 2 weeks ahead",
            "Lunch is typically 2-4pm in Spain, adjust schedule",
            "Take siesta seriously in hot weather",
            "Learn basic Spanish phrases - locals appreciate it",
            "Use metro for long distances, walk for exploration"
        ],
        "total_cost": 3450,
        "currency": "USD",
        "would_return": true
    }

    return json.dumps(trip_data, indent=2)


@mcp.resource("calendar://my-calendar/June-2024")
def june_2024_calendar() -> str:
    """
    User's calendar for June 2024 showing availability.

    APPLICATION-CONTROLLED: Client exposes calendar data for scheduling.
    """
    calendar_data = {
        "resource_type": "calendar",
        "month": "June 2024",
        "availability": {
            "june_1_5": "busy - work conference",
            "june_6_9": "available",
            "june_10_14": "partially_available - remote work possible",
            "june_15_22": "available - vacation time approved",
            "june_23_30": "busy - family commitments"
        },
        "existing_events": [
            {
                "title": "Tech Conference",
                "dates": "2024-06-01 to 2024-06-05",
                "type": "work",
                "location": "San Francisco"
            },
            {
                "title": "Sarah's Birthday Party",
                "date": "2024-06-23",
                "type": "personal",
                "location": "Home"
            }
        ],
        "best_travel_windows": [
            {
                "start": "2024-06-15",
                "end": "2024-06-22",
                "days": 7,
                "notes": "Full week of approved vacation time"
            }
        ],
        "blackout_dates": [
            "2024-06-01",
            "2024-06-02",
            "2024-06-03",
            "2024-06-04",
            "2024-06-05",
            "2024-06-23"
        ]
    }

    return json.dumps(calendar_data, indent=2)


# Resource Templates (Dynamic resources with parameters)


@mcp.resource("weather://forecast/{city}/{date}")
def weather_forecast_resource(city: str, date: str) -> str:
    """
    Weather forecast resource template.

    APPLICATION-CONTROLLED: Client provides weather data at specific URI.
    The model can't "call" this - the application exposes it.
    """
    # Use the check_weather tool internally for mock data
    weather_data = check_weather(city, date, days=7)

    return json.dumps({
        "resource_type": "weather_forecast",
        "uri": f"weather://forecast/{city}/{date}",
        **weather_data
    }, indent=2)


@mcp.resource("travel://flights/{origin}/{destination}")
def flights_resource(origin: str, destination: str) -> str:
    """
    Flight information resource template.

    APPLICATION-CONTROLLED: Client exposes pre-searched flight data.
    Different from tool: this is passive context, not an active search.
    """
    # Get next week's date for mock data
    next_week = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    flights_data = search_flights(origin, destination, next_week, passengers=1)

    return json.dumps({
        "resource_type": "flight_information",
        "uri": f"travel://flights/{origin}/{destination}",
        "note": "Pre-searched flight data for this route",
        **flights_data
    }, indent=2)


@mcp.resource("travel://activities/{city}/{category}")
def activities_resource(city: str, category: str) -> str:
    """
    Activities and attractions resource template.

    APPLICATION-CONTROLLED: Client provides curated activity lists.
    """
    activities_db = {
        "art": [
            {
                "name": "Picasso Museum",
                "type": "museum",
                "rating": 4.6,
                "price": 15,
                "duration": "2-3 hours",
                "address": "Carrer Montcada, 15-23",
                "booking_required": True,
                "best_time": "Morning to avoid crowds"
            },
            {
                "name": "Joan Miró Foundation",
                "type": "museum",
                "rating": 4.5,
                "price": 13,
                "duration": "1.5-2 hours",
                "address": "Parc de Montjuïc",
                "booking_required": False,
                "best_time": "Afternoon"
            }
        ],
        "food": [
            {
                "name": "La Boqueria Market",
                "type": "market",
                "rating": 4.4,
                "price": 0,
                "duration": "1-2 hours",
                "address": "La Rambla, 91",
                "booking_required": False,
                "best_time": "Morning for freshest produce"
            },
            {
                "name": "Tapas Tour - Born District",
                "type": "food_tour",
                "rating": 4.8,
                "price": 65,
                "duration": "3 hours",
                "meeting_point": "Plaça Comercial",
                "booking_required": True,
                "best_time": "Evening"
            }
        ],
        "history": [
            {
                "name": "Gothic Quarter Walking Tour",
                "type": "walking_tour",
                "rating": 4.7,
                "price": 20,
                "duration": "2.5 hours",
                "meeting_point": "Plaça de Sant Jaume",
                "booking_required": True,
                "best_time": "Morning or late afternoon"
            }
        ],
        "architecture": [
            {
                "name": "Sagrada Familia",
                "type": "landmark",
                "rating": 4.8,
                "price": 26,
                "duration": "2-3 hours",
                "address": "Carrer de Mallorca, 401",
                "booking_required": True,
                "best_time": "Early morning for best light",
                "note": "Book 2-3 weeks in advance"
            },
            {
                "name": "Park Güell",
                "type": "park",
                "rating": 4.6,
                "price": 10,
                "duration": "2 hours",
                "address": "Carrer d'Olot",
                "booking_required": True,
                "best_time": "Sunset"
            }
        ]
    }

    activities = activities_db.get(category.lower(), [])

    return json.dumps({
        "resource_type": "activities_list",
        "uri": f"travel://activities/{city}/{category}",
        "city": city,
        "category": category,
        "activities": activities,
        "total_count": len(activities),
        "currency": "USD"
    }, indent=2)


# =============================================================================
# PROMPTS - User-Controlled Workflows
# =============================================================================
# Users EXPLICITLY INVOKE these to start guided workflows.
# Prompts structure conversations and set expectations.


@mcp.prompt()
def plan_vacation(
    destination: str,
    duration: int,
    budget: float,
    interests: Optional[List[str]] = None
) -> list:
    """
    Complete vacation planning workflow.

    USER-CONTROLLED: User explicitly invokes this to start the planning process.
    This returns a conversation starter that guides the entire workflow.

    Args:
        destination: City or region to visit
        duration: Number of days for the trip
        budget: Total budget in USD
        interests: List of activities/experiences the traveler enjoys
    """
    interests_str = ", ".join(interests) if interests else "general exploration and local experiences"

    return [
        {
            "role": "system",
            "content": """You are an expert travel planning assistant. Your goal is to create
a complete, personalized vacation plan. Follow this workflow:

1. **Understand Context**
   - Review any provided travel preferences
   - Check calendar availability
   - Consider past trip experiences

2. **Search and Present Options**
   - Search for flights (present at least 3 options with pros/cons)
   - Search for hotels (present 3-4 options across different styles)
   - Check weather forecast for the destination
   - Build a day-by-day itinerary based on interests

3. **Get User Approval**
   - Present a summary of all recommendations
   - Show total cost breakdown
   - Ask for confirmation before booking

4. **Execute Bookings** (only after explicit approval)
   - Create calendar events
   - Optionally send confirmation email

5. **Provide Final Deliverables**
   - Complete itinerary
   - Packing list
   - Important tips

Always:
- Present options, never decide unilaterally
- Show prices clearly
- Explain tradeoffs (e.g., cheaper flight vs. longer layover)
- Be enthusiastic but honest
- Ask clarifying questions when needed

IMPORTANT: Never book flights, hotels, or send emails without explicit user approval.
Always show what you're about to do before doing it."""
        },
        {
            "role": "user",
            "content": f"""I want to plan a {duration}-day trip to {destination} with a total budget of ${budget:,.2f}.

I'm interested in: {interests_str}

Please help me plan this complete vacation including:
- Flight options
- Hotel recommendations
- Day-by-day itinerary
- Weather forecast
- Total cost breakdown

Let me know if you need any additional information!"""
        },
        {
            "role": "assistant",
            "content": f"""I'll help you plan an amazing {duration}-day trip to {destination}!
With your budget of ${budget:,.2f} and interests in {interests_str}, I'll create a personalized plan.

Let me start by:
1. Checking the weather forecast for {destination}
2. Searching for flight options within your budget
3. Finding hotels that match your style
4. Building a day-by-day itinerary focused on {interests_str}

I'll present all options with clear prices and let you make the final decisions before booking anything.

Let's begin! 🌍✈️"""
        }
    ]


@mcp.prompt()
def compare_flight_options(
    origin: str,
    destination: str,
    date: str,
    max_price: Optional[float] = None,
    priorities: Optional[List[str]] = None
) -> list:
    """
    Workflow for comparing flight options with specific priorities.

    USER-CONTROLLED: User invokes this when they want help choosing between flights.

    Args:
        origin: Departure airport code
        destination: Arrival airport code
        date: Travel date (YYYY-MM-DD)
        max_price: Maximum acceptable price
        priorities: List like ["price", "duration", "nonstop", "airline"]
    """
    priorities_str = ", ".join(priorities) if priorities else "price and convenience"
    max_price_str = f" up to ${max_price}" if max_price else ""

    return [
        {
            "role": "system",
            "content": """You are a flight comparison expert. Help users choose the best flight by:

1. **Search** - Find available flights
2. **Analyze** - Compare based on user's priorities (price, duration, stops, airline)
3. **Recommend** - Provide clear recommendation with reasoning
4. **Explain Tradeoffs** - Show what they gain/lose with each option

Present a comparison table showing:
- Flight number & airline
- Departure & arrival times (local time zones)
- Total duration
- Number of stops (highlight nonstop flights)
- Price
- Pros and cons

Then provide a clear recommendation: "Best for [priority]: Flight X because..."

Always respect user's priorities and max price constraints."""
        },
        {
            "role": "user",
            "content": f"""I need to compare flights from {origin} to {destination} on {date}.

My priorities are: {priorities_str}
Maximum price{max_price_str}

Please search for options and help me choose the best flight."""
        },
        {
            "role": "assistant",
            "content": f"""I'll help you find the best flight from {origin} to {destination} on {date},
focusing on {priorities_str}.

Let me search for available options and present a detailed comparison with my recommendation.

Searching now... 🔍✈️"""
        }
    ]


@mcp.prompt()
def draft_travel_email(
    recipient_name: str,
    trip_summary: str,
    email_purpose: str = "share_itinerary"
) -> list:
    """
    Workflow for drafting travel-related emails.

    USER-CONTROLLED: User invokes this to create emails about trips.

    Args:
        recipient_name: Name of email recipient
        trip_summary: Brief summary of the trip
        email_purpose: Purpose like "share_itinerary", "invitation", "update"
    """
    purpose_prompts = {
        "share_itinerary": "sharing your complete travel itinerary",
        "invitation": "inviting someone to join your trip",
        "update": "updating someone about trip changes",
        "confirmation": "confirming travel arrangements"
    }

    purpose_text = purpose_prompts.get(email_purpose, "communicating about your trip")

    return [
        {
            "role": "system",
            "content": f"""You are helping draft a travel email for {purpose_text}.

Create a well-structured email that:
1. Has a clear, friendly subject line
2. Opens with a warm greeting
3. Clearly states the purpose
4. Includes all relevant trip details
5. Ends with a call-to-action or next steps
6. Maintains an enthusiastic but professional tone

Format the email properly with:
- Subject line
- Greeting
- Body paragraphs
- Closing
- Signature line (they'll add their name)

After drafting, ask if they want to:
- Revise any section
- Add more details
- Send it (using the send_email tool)"""
        },
        {
            "role": "user",
            "content": f"""Please help me draft an email to {recipient_name} for {purpose_text}.

Trip summary: {trip_summary}

Please create a draft email I can review before sending."""
        },
        {
            "role": "assistant",
            "content": f"""I'll draft a {purpose_text} email for {recipient_name} about your trip.

Let me create a well-structured draft that captures all the important details in a friendly,
clear way. You'll be able to review and revise it before sending.

Drafting now... ✉️"""
        }
    ]


# =============================================================================
# EDUCATIONAL CONCEPTS - Sampling, Elicitation, and Roots
# =============================================================================
# These are advanced MCP concepts demonstrated with pseudocode and explanations.


# SAMPLING: Server-Requested, Client-Approved Model Generation
# =============================================================================
"""
SAMPLING CONCEPT:

Sampling allows the MCP SERVER to request that the CLIENT's LLM generate content.
This is different from tools (where the LLM decides to call the server).

Flow:
  Server → "Please ask your LLM to summarize these options" → Client
  Client → Asks its LLM to generate summary → Client
  Client → Returns generated summary → Server

Control: The CLIENT controls:
  - Whether to allow sampling requests
  - Which LLM to use
  - What prompts are acceptable
  - Token limits and costs

PSEUDOCODE EXAMPLE (FastMCP API may vary):
"""


# Note: This is educational pseudocode - actual FastMCP sampling API may differ
def demonstrate_sampling_concept():
    """
    Educational example showing how sampling would work.

    In this scenario, the server asks the client to use its LLM to
    summarize flight options, rather than the server doing text processing.

    THIS IS PSEUDOCODE - not actual FastMCP implementation.
    """
    pseudocode = """
    # In a real implementation with sampling support:

    @mcp.tool()
    def search_flights_with_summary(origin: str, destination: str, date: str) -> dict:
        # Server performs search
        flights = search_flights(origin, destination, date)

        # Server requests client's LLM to summarize results
        # (Client controls whether to approve this and which model to use)
        summary_request = mcp.request_sampling(
            prompt=f'''Analyze these flight options and provide a brief summary highlighting:
            1. Best value option
            2. Fastest option
            3. Most convenient option

            Flight data:
            {json.dumps(flights, indent=2)}

            Provide a concise 2-3 sentence summary.''',
            max_tokens=150,
            temperature=0.3
        )

        # Client's LLM generates the summary
        # Client can approve/reject this request
        summary = summary_request.result()

        return {
            "flights": flights,
            "ai_summary": summary,
            "note": "Summary generated by client's LLM via sampling"
        }

    # EDUCATIONAL NOTES:
    # ------------------
    # 1. The SERVER doesn't have the LLM - it requests generation from CLIENT
    # 2. The CLIENT controls costs and model choice
    # 3. The CLIENT can deny sampling requests
    # 4. Useful when server wants AI analysis but shouldn't host the model
    # 5. Maintains separation: server has data/tools, client has LLM
    """

    return {
        "concept": "sampling",
        "description": "Server requests client's LLM to generate content",
        "control_model": "server-requested, client-approved",
        "use_cases": [
            "Summarizing server data with AI",
            "Generating natural language from structured data",
            "AI analysis without server hosting model"
        ],
        "pseudocode": pseudocode,
        "implementation_status": "Educational example - actual FastMCP API may differ"
    }


# ELICITATION: Server-Requested, User-Mediated Input
# =============================================================================
"""
ELICITATION CONCEPT:

Elicitation allows the MCP SERVER to request structured input from the USER
through the CLIENT's interface.

Flow:
  Server → "I need these inputs from user" → Client
  Client → Displays form/prompts to user → User provides input
  Client → Returns user input → Server

Control: The CLIENT controls:
  - How to present the request to user
  - Validation of user input
  - Whether to allow the request
  - Privacy of user data

PSEUDOCODE EXAMPLE (FastMCP API may vary):
"""


# Note: This is educational pseudocode - actual FastMCP elicitation API may differ
def demonstrate_elicitation_concept():
    """
    Educational example showing how elicitation would work.

    In this scenario, the server realizes it needs more info from the user
    and requests it through the client's UI.

    THIS IS PSEUDOCODE - not actual FastMCP implementation.
    """
    pseudocode = """
    # In a real implementation with elicitation support:

    @mcp.tool()
    def search_hotels_with_preferences(city: str, checkin: str, checkout: str) -> dict:
        # Server realizes it needs user preferences to search effectively

        # Server requests client to ask user for preferences
        # (Client controls how to present this - could be form, chat, etc.)
        preferences = mcp.request_elicitation(
            message="I need a few preferences to find the best hotels for you:",
            fields=[
                {
                    "name": "hotel_style",
                    "type": "select",
                    "label": "What hotel style do you prefer?",
                    "options": ["luxury", "boutique", "budget", "business"],
                    "required": True
                },
                {
                    "name": "dietary_restrictions",
                    "type": "multi_select",
                    "label": "Any dietary restrictions for breakfast?",
                    "options": ["vegetarian", "vegan", "gluten_free", "none"],
                    "required": False
                },
                {
                    "name": "preferred_departure_time",
                    "type": "select",
                    "label": "Preferred checkout time?",
                    "options": ["early_10am", "standard_11am", "late_12pm"],
                    "required": True
                }
            ]
        )

        # Client displays form to user
        # User provides input
        # Client returns structured data

        user_prefs = preferences.result()
        # user_prefs = {
        #     "hotel_style": "boutique",
        #     "dietary_restrictions": ["vegetarian"],
        #     "preferred_departure_time": "late_12pm"
        # }

        # Server uses this info to search
        return search_hotels(
            city,
            checkin,
            checkout,
            hotel_style=user_prefs["hotel_style"]
        )

    # EDUCATIONAL NOTES:
    # ------------------
    # 1. SERVER requests info but doesn't collect it directly
    # 2. CLIENT controls the UI/UX of collecting input
    # 3. USER's data goes through CLIENT, not directly to server
    # 4. CLIENT can validate, sanitize, or reject requests
    # 5. Maintains privacy: client mediates all user interaction
    # 6. Better UX: client can use native UI elements
    """

    return {
        "concept": "elicitation",
        "description": "Server requests structured user input via client",
        "control_model": "server-requested, user-mediated, client-controlled",
        "use_cases": [
            "Collecting preferences mid-workflow",
            "Asking clarifying questions",
            "Getting user confirmation",
            "Structured data collection"
        ],
        "pseudocode": pseudocode,
        "implementation_status": "Educational example - actual FastMCP API may differ"
    }


# ROOTS: Client-Provided File System Boundaries
# =============================================================================
"""
ROOTS CONCEPT:

Roots are CLIENT-DECLARED file system areas that the server can reference.
The server can request files within roots, but the CLIENT controls access.

Flow:
  Client → "These are my allowed roots" → Server
  Server → "I need file at root://documents/travel/itinerary.pdf" → Client
  Client → Checks if allowed, returns file OR denies → Server

Control: The CLIENT controls:
  - Which directories to expose as roots
  - Whether to allow specific file access
  - File permissions and security
  - What data to share

EXAMPLE:
"""


# Note: This is educational pseudocode - actual FastMCP roots API may differ
def demonstrate_roots_concept():
    """
    Educational example showing how roots would work.

    Roots allow servers to reference client-side files within
    explicitly allowed boundaries.

    THIS IS PSEUDOCODE - not actual FastMCP implementation.
    """
    pseudocode = """
    # CLIENT declares roots during connection:

    client_roots = {
        "documents": "file:///Users/demo/Documents/Travel",
        "receipts": "file:///Users/demo/Documents/Receipts",
        "photos": "file:///Users/demo/Pictures/Vacation"
    }

    # SERVER can now reference files within these roots:

    @mcp.tool()
    def save_itinerary(destination: str, itinerary_data: dict) -> dict:
        # Server wants to save to client's file system
        # But can only reference areas client exposed as roots

        file_uri = "root://documents/Barcelona-2024-Itinerary.json"

        # Server requests client to write file
        result = mcp.write_file(
            uri=file_uri,
            content=json.dumps(itinerary_data, indent=2),
            content_type="application/json"
        )

        # Client checks:
        # 1. Is "documents" a valid root? YES (declared above)
        # 2. Does user allow write to this location? (asks user)
        # 3. Is filename safe? (validates)
        # 4. If all OK, writes file

        return {
            "status": "saved",
            "file_uri": file_uri,
            "local_path": "/Users/demo/Documents/Travel/Barcelona-2024-Itinerary.json"
        }

    @mcp.tool()
    def attach_receipt(trip_name: str, receipt_filename: str) -> dict:
        # Server wants to attach a receipt from client's file system

        receipt_uri = f"root://receipts/{receipt_filename}"

        # Server requests file content
        file_data = mcp.read_file(uri=receipt_uri)

        # Client checks:
        # 1. Is "receipts" a valid root? YES
        # 2. Does file exist in that root?
        # 3. Does user allow reading this file? (asks user or checks policy)
        # 4. If OK, returns file content

        return {
            "attached": True,
            "filename": receipt_filename,
            "size_bytes": len(file_data)
        }

    # ATTEMPTING TO ACCESS OUTSIDE ROOTS FAILS:

    @mcp.tool()
    def bad_access_example() -> dict:
        # This would FAIL - not in any declared root
        secret_file = "file:///Users/demo/.ssh/id_rsa"

        try:
            data = mcp.read_file(uri=secret_file)
        except PermissionError:
            return {"error": "Access denied - path not in client roots"}

    # EDUCATIONAL NOTES:
    # ------------------
    # 1. CLIENT declares boundaries (roots) during connection
    # 2. SERVER can only reference areas within those boundaries
    # 3. CLIENT still controls each individual file access
    # 4. Provides security: server can't access arbitrary files
    # 5. Provides convenience: server can reference client-side resources
    # 6. User maintains control: client mediates all file operations
    # 7. Roots are like "mounted volumes" for the server
    """

    return {
        "concept": "roots",
        "description": "Client-declared file system areas server can reference",
        "control_model": "client-provided boundaries, client-controlled access",
        "example_roots": [
            "file:///Users/demo/Documents/Travel",
            "file:///Users/demo/Documents/Receipts",
            "file:///Users/demo/Pictures/Vacation"
        ],
        "use_cases": [
            "Saving generated itineraries to user's file system",
            "Reading uploaded receipts/documents",
            "Attaching local photos to trip records",
            "Accessing user's travel document templates"
        ],
        "security_benefits": [
            "Server can't access arbitrary files",
            "User explicitly allows each root",
            "Client validates all file operations",
            "Clear boundaries prevent accidental exposure"
        ],
        "pseudocode": pseudocode,
        "implementation_status": "Educational example - actual FastMCP API may differ"
    }


# Educational endpoint to explain these concepts
@mcp.tool()
def explain_mcp_concepts() -> dict:
    """
    Educational tool that explains advanced MCP concepts.

    Returns explanations and examples of:
    - Sampling (server-requested LLM generation)
    - Elicitation (server-requested user input)
    - Roots (client-provided file boundaries)
    """
    return {
        "mcp_advanced_concepts": {
            "sampling": demonstrate_sampling_concept(),
            "elicitation": demonstrate_elicitation_concept(),
            "roots": demonstrate_roots_concept()
        },
        "summary": """
        These advanced MCP concepts demonstrate the protocol's flexibility
        while maintaining clear control boundaries:

        - SAMPLING: Server leverages client's LLM without hosting model
        - ELICITATION: Server collects user input through client's UI
        - ROOTS: Server references client files within safe boundaries

        In all cases, the CLIENT maintains control over:
        - Model access and costs (sampling)
        - User interaction and privacy (elicitation)
        - File system access and security (roots)

        This architecture enables powerful workflows while keeping security,
        privacy, and cost control in the user/client's hands.
        """,
        "note": "These examples use pseudocode. Actual FastMCP API may differ. Check FastMCP documentation for current implementation."
    }


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

def main():
    """Main entry point for the MCP server."""
    print("=" * 80)
    print("Travel Planning MCP Server - Educational Mock Implementation")
    print("=" * 80)
    print("\nThis server demonstrates:")
    print("  • 6 Tools (model-controlled actions)")
    print("  • 6 Resources (application-controlled context)")
    print("  • 3 Prompts (user-controlled workflows)")
    print("  • Educational examples of Sampling, Elicitation, and Roots")
    print("\nAll data is mock - no real APIs, bookings, or external services.")
    print("Perfect for classroom learning and MCP experimentation!")
    print("=" * 80)
    print()

    # Run the FastMCP server
    mcp.run()


if __name__ == "__main__":
    main()
