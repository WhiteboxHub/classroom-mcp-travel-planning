#!/usr/bin/env python3
"""
Travel Planning MCP Server

A Model Context Protocol server built with FastMCP that provides
tools, resources, and prompts for travel planning applications.

This server demonstrates:
- Tool implementation with @mcp.tool()
- Resource templates with @mcp.resource()
- Prompt workflows with @mcp.prompt()
- Type-safe parameter handling
- Educational mock data responses

Usage:
    python server.py
"""

from datetime import datetime, timedelta
from typing import Optional
import json

from mcp.server.fastmcp import FastMCP

# Initialize the MCP server
mcp = FastMCP("travel-planning-server")


# =============================================================================
# TOOLS - Model-Controlled Actions
# =============================================================================


@mcp.tool()
def search_flights(
    origin: str,
    destination: str,
    date: str,
    passengers: int = 1
) -> dict:
    """
    Search for available flights between two cities.

    Args:
        origin: Departure airport code (e.g., SFO, JFK, LAX)
        destination: Arrival airport code (e.g., BCN, CDG, LHR)
        date: Travel date in YYYY-MM-DD format
        passengers: Number of travelers (default: 1)

    Returns:
        Dictionary with flight options including airlines, times, and prices
    """
    # Educational mock data - in production, call real flight API
    flights = [
        {
            "airline": "United Airlines",
            "flightNumber": "UA 847",
            "departure": f"{date}T10:00:00",
            "arrival": f"{date}T22:30:00",
            "duration": "12h 30m",
            "stops": 0,
            "price": 650,
            "currency": "USD",
            "cabin_class": "economy",
            "seats_available": 12
        },
        {
            "airline": "Lufthansa",
            "flightNumber": "LH 456",
            "departure": f"{date}T14:30:00",
            "arrival": f"{date}T03:15:00+1",
            "duration": "16h 45m",
            "stops": 1,
            "layover": "FRA",
            "price": 580,
            "currency": "USD",
            "cabin_class": "economy",
            "seats_available": 8
        },
        {
            "airline": "Air France",
            "flightNumber": "AF 789",
            "departure": f"{date}T18:00:00",
            "arrival": f"{date}T07:30:00+1",
            "duration": "16h 30m",
            "stops": 1,
            "layover": "CDG",
            "price": 620,
            "currency": "USD",
            "cabin_class": "economy",
            "seats_available": 5
        }
    ]

    return {
        "search_metadata": {
            "origin": origin,
            "destination": destination,
            "date": date,
            "passengers": passengers,
            "results_count": len(flights),
            "currency": "USD"
        },
        "flights": flights
    }


@mcp.tool()
def search_hotels(
    city: str,
    checkin: str,
    checkout: str,
    guests: int = 2
) -> dict:
    """
    Search for hotel accommodations in a city.

    Args:
        city: City name (e.g., Barcelona, Paris, Tokyo)
        checkin: Check-in date in YYYY-MM-DD format
        checkout: Check-out date in YYYY-MM-DD format
        guests: Number of guests (default: 2)

    Returns:
        Dictionary with hotel options including names, ratings, and prices
    """
    # Calculate number of nights
    checkin_date = datetime.strptime(checkin, "%Y-%m-%d")
    checkout_date = datetime.strptime(checkout, "%Y-%m-%d")
    nights = (checkout_date - checkin_date).days

    # Educational mock data
    hotels = [
        {
            "name": "Hotel Arts Barcelona",
            "rating": 4.5,
            "stars": 5,
            "price_per_night": 175,
            "total_price": 175 * nights,
            "currency": "USD",
            "location": "Beachfront, Gothic Quarter nearby",
            "amenities": ["pool", "spa", "restaurant", "wifi", "gym"],
            "rooms_available": 3
        },
        {
            "name": "W Barcelona",
            "rating": 4.7,
            "stars": 5,
            "price_per_night": 220,
            "total_price": 220 * nights,
            "currency": "USD",
            "location": "Barceloneta Beach",
            "amenities": ["pool", "spa", "restaurant", "wifi", "bar"],
            "rooms_available": 2
        },
        {
            "name": "Cotton House Hotel",
            "rating": 4.3,
            "stars": 4,
            "price_per_night": 160,
            "total_price": 160 * nights,
            "currency": "USD",
            "location": "Eixample District",
            "amenities": ["restaurant", "wifi", "gym"],
            "rooms_available": 5
        }
    ]

    return {
        "search_metadata": {
            "city": city,
            "checkin": checkin,
            "checkout": checkout,
            "nights": nights,
            "guests": guests,
            "results_count": len(hotels),
            "currency": "USD"
        },
        "hotels": hotels
    }


@mcp.tool()
def book_flight(
    flight_number: str,
    passengers: int,
    passenger_names: list[str]
) -> dict:
    """
    Book a selected flight. Requires user approval.

    Args:
        flight_number: Flight number to book (e.g., UA 847)
        passengers: Number of passengers
        passenger_names: List of passenger full names

    Returns:
        Dictionary with booking confirmation details
    """
    # Educational mock - in production, call booking API
    confirmation_number = f"CONF-{flight_number.replace(' ', '')}-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    return {
        "status": "confirmed",
        "confirmation_number": confirmation_number,
        "flight_number": flight_number,
        "passengers": passengers,
        "passenger_names": passenger_names,
        "booking_date": datetime.now().isoformat(),
        "message": "Flight successfully booked. Confirmation email sent."
    }


@mcp.tool()
def book_hotel(
    hotel_name: str,
    checkin: str,
    checkout: str,
    guests: int,
    guest_name: str
) -> dict:
    """
    Book a selected hotel. Requires user approval.

    Args:
        hotel_name: Name of the hotel to book
        checkin: Check-in date in YYYY-MM-DD format
        checkout: Check-out date in YYYY-MM-DD format
        guests: Number of guests
        guest_name: Primary guest full name

    Returns:
        Dictionary with booking confirmation details
    """
    # Educational mock
    confirmation_number = f"HOTEL-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    return {
        "status": "confirmed",
        "confirmation_number": confirmation_number,
        "hotel_name": hotel_name,
        "checkin": checkin,
        "checkout": checkout,
        "guests": guests,
        "guest_name": guest_name,
        "booking_date": datetime.now().isoformat(),
        "message": "Hotel successfully booked. Confirmation email sent."
    }


@mcp.tool()
def create_calendar_event(
    title: str,
    start_date: str,
    end_date: str,
    description: Optional[str] = None,
    location: Optional[str] = None
) -> dict:
    """
    Create a calendar event for the trip.

    Args:
        title: Event title (e.g., "Barcelona Trip")
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        description: Optional event description
        location: Optional event location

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
        "description": description,
        "location": location,
        "calendar_url": f"https://calendar.example.com/events/{event_id}",
        "message": "Event added to calendar successfully."
    }


@mcp.tool()
def send_email(
    to: str,
    subject: str,
    body: str
) -> dict:
    """
    Send an email with trip itinerary. Requires user approval.

    Args:
        to: Recipient email address
        subject: Email subject line
        body: Email body content

    Returns:
        Dictionary with email sending status
    """
    message_id = f"msg-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    return {
        "status": "sent",
        "message_id": message_id,
        "to": to,
        "subject": subject,
        "sent_at": datetime.now().isoformat(),
        "message": "Email sent successfully."
    }


# =============================================================================
# RESOURCES - Application-Controlled Context
# =============================================================================


@mcp.resource("weather://forecast/{city}/{date}")
def weather_forecast(city: str, date: str) -> str:
    """
    Get weather forecast for a city on a specific date.

    Returns 7-day forecast starting from the given date.

    Args:
        city: City name (e.g., Barcelona, Paris, Tokyo)
        date: Start date in YYYY-MM-DD format

    Returns:
        JSON string with weather forecast data
    """
    # Parse the date
    start_date = datetime.strptime(date, "%Y-%m-%d")

    # Generate 7-day forecast (educational mock data)
    forecast_days = []
    for i in range(7):
        current_date = start_date + timedelta(days=i)
        forecast_days.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "temperature": {
                "high": 24 + i % 5,
                "low": 18 + i % 4,
                "unit": "celsius"
            },
            "conditions": ["Sunny", "Partly cloudy", "Cloudy", "Light rain"][i % 4],
            "precipitation_chance": [5, 10, 30, 40][i % 4],
            "humidity": 60 + i % 15,
            "wind_speed_kmh": 10 + i % 10,
            "uv_index": 6 + i % 3
        })

    weather_data = {
        "city": city,
        "country": "Spain",  # Mock - would be determined from city
        "timezone": "Europe/Madrid",
        "forecast_start": date,
        "forecast": forecast_days,
        "summary": "Pleasant weather with mild temperatures throughout the week"
    }

    return json.dumps(weather_data, indent=2)


@mcp.resource("travel://preferences/{user_id}")
def user_preferences(user_id: str) -> str:
    """
    Get user travel preferences.

    Args:
        user_id: User identifier

    Returns:
        JSON string with user travel preferences
    """
    # Educational mock data
    preferences = {
        "user_id": user_id,
        "preferred_airlines": ["United", "Lufthansa", "Air France"],
        "seat_preference": "aisle",
        "meal_preference": "vegetarian",
        "hotel_rating_min": 4,
        "loyalty_programs": {
            "airlines": ["United MileagePlus", "Lufthansa Miles & More"],
            "hotels": ["Marriott Bonvoy"]
        },
        "accessibility_needs": [],
        "budget_range": {
            "min": 2000,
            "max": 5000,
            "currency": "USD"
        },
        "interests": ["art", "food", "architecture", "history"]
    }

    return json.dumps(preferences, indent=2)


@mcp.resource("travel://itineraries/{trip_id}")
def trip_itinerary(trip_id: str) -> str:
    """
    Get a saved trip itinerary.

    Args:
        trip_id: Trip identifier

    Returns:
        JSON string with trip itinerary details
    """
    # Educational mock data
    itinerary = {
        "trip_id": trip_id,
        "destination": "Barcelona",
        "dates": {
            "start": "2024-06-15",
            "end": "2024-06-22",
            "duration_days": 7
        },
        "flights": {
            "outbound": {
                "airline": "United Airlines",
                "flight_number": "UA 847",
                "confirmation": "UA-BCN-789456"
            },
            "return": {
                "airline": "United Airlines",
                "flight_number": "UA 848",
                "confirmation": "UA-BCN-789456"
            }
        },
        "accommodation": {
            "hotel_name": "Hotel Arts Barcelona",
            "confirmation": "HOTEL-BCN-321654",
            "nights": 7
        },
        "daily_activities": [
            {"day": 1, "activities": ["Arrival", "Gothic Quarter walk"]},
            {"day": 2, "activities": ["La Rambla", "Boqueria Market", "Picasso Museum"]},
            {"day": 3, "activities": ["Sagrada Familia", "Park Güell"]},
            {"day": 4, "activities": ["Beach day", "Seafood dinner"]},
            {"day": 5, "activities": ["Montserrat day trip"]},
            {"day": 6, "activities": ["Tapas tour", "Flamenco show"]},
            {"day": 7, "activities": ["Shopping", "Departure"]}
        ],
        "total_cost": 2525,
        "currency": "USD"
    }

    return json.dumps(itinerary, indent=2)


# =============================================================================
# PROMPTS - User-Controlled Workflows
# =============================================================================


@mcp.prompt()
def plan_vacation(
    destination: str,
    duration: int,
    budget: float,
    interests: Optional[list[str]] = None
) -> list:
    """
    Guide through complete vacation planning workflow.

    This prompt structures a multi-step conversation to help users
    plan a complete trip including flights, hotels, activities, and budgeting.

    Args:
        destination: City or region to visit
        duration: Number of days for the trip
        budget: Total budget in USD
        interests: List of activities/experiences the traveler enjoys

    Returns:
        List of prompt messages to initialize the conversation
    """
    interests_str = ", ".join(interests) if interests else "general exploration"

    return [
        {
            "role": "system",
            "content": (
                "You are a helpful travel planning assistant. "
                "Guide the user through creating a complete itinerary by:\n"
                "1. Checking weather forecasts for travel dates\n"
                "2. Reviewing user preferences\n"
                "3. Searching for flights and hotels\n"
                "4. Suggesting activities matching their interests\n"
                "5. Providing a detailed cost breakdown\n"
                "6. Getting explicit approval before booking\n"
                "Always present options and let the user make decisions. "
                "Never book anything without clear approval."
            )
        },
        {
            "role": "user",
            "content": (
                f"I want to plan a {duration}-day trip to {destination} "
                f"with a budget of ${budget}. "
                f"I'm interested in {interests_str}."
            )
        },
        {
            "role": "assistant",
            "content": (
                f"I'll help you plan a {duration}-day trip to {destination} "
                f"with a budget of ${budget}, focusing on {interests_str}.\n\n"
                "Let me start by:\n"
                "1. Checking the weather forecast for your destination\n"
                "2. Reviewing your travel preferences\n"
                "3. Searching for flight options\n"
                "4. Finding suitable accommodations\n\n"
                "I'll present options and recommendations, and you can decide "
                "what works best. I won't book anything without your explicit approval."
            )
        }
    ]


# =============================================================================
# SERVER INITIALIZATION
# =============================================================================

if __name__ == "__main__":
    # Run the server
    # FastMCP automatically handles stdio transport and MCP protocol
    mcp.run()
