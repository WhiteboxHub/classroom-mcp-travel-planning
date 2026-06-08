"""
Contract Tests for Travel MCP Server

These tests verify that the MCP server correctly implements the protocol
and returns expected data structures. They serve as executable documentation
of the server's contract with clients.

Run with: pytest tests/test_contract_examples.py
"""

import pytest
import json
from datetime import datetime, timedelta


class TestToolContracts:
    """Test that tools return expected data structures."""

    def test_search_flights_contract(self):
        """Verify search_flights returns correct structure."""
        from travel_mcp_server import search_flights

        result = search_flights(
            origin="SFO",
            destination="BCN",
            date="2024-06-15",
            passengers=2
        )

        # Verify top-level structure
        assert "search_metadata" in result
        assert "flights" in result

        # Verify metadata
        metadata = result["search_metadata"]
        assert metadata["origin"] == "SFO"
        assert metadata["destination"] == "BCN"
        assert metadata["date"] == "2024-06-15"
        assert metadata["passengers"] == 2
        assert metadata["results_count"] > 0
        assert metadata["currency"] == "USD"

        # Verify flight structure
        flights = result["flights"]
        assert len(flights) > 0

        for flight in flights:
            assert "airline" in flight
            assert "flightNumber" in flight
            assert "departure" in flight
            assert "arrival" in flight
            assert "duration" in flight
            assert "stops" in flight
            assert "price" in flight
            assert "currency" in flight
            assert "cabin_class" in flight
            assert "seats_available" in flight
            assert isinstance(flight["price"], (int, float))
            assert flight["price"] > 0

    def test_search_hotels_contract(self):
        """Verify search_hotels returns correct structure."""
        from travel_mcp_server import search_hotels

        result = search_hotels(
            city="Barcelona",
            checkin="2024-06-15",
            checkout="2024-06-22",
            guests=2
        )

        # Verify top-level structure
        assert "search_metadata" in result
        assert "hotels" in result

        # Verify metadata
        metadata = result["search_metadata"]
        assert metadata["city"] == "Barcelona"
        assert metadata["checkin"] == "2024-06-15"
        assert metadata["checkout"] == "2024-06-22"
        assert metadata["nights"] == 7
        assert metadata["guests"] == 2

        # Verify hotel structure
        hotels = result["hotels"]
        assert len(hotels) > 0

        for hotel in hotels:
            assert "name" in hotel
            assert "rating" in hotel
            assert "stars" in hotel
            assert "price_per_night" in hotel
            assert "total_price" in hotel
            assert "currency" in hotel
            assert "location" in hotel
            assert "amenities" in hotel
            assert "rooms_available" in hotel
            assert isinstance(hotel["rating"], (int, float))
            assert 0 <= hotel["rating"] <= 5

    def test_book_flight_contract(self):
        """Verify book_flight returns confirmation structure."""
        from travel_mcp_server import book_flight

        result = book_flight(
            flight_number="UA 847",
            passengers=2,
            passenger_names=["John Doe", "Jane Doe"]
        )

        assert result["status"] == "confirmed"
        assert "confirmation_number" in result
        assert result["flight_number"] == "UA 847"
        assert result["passengers"] == 2
        assert result["passenger_names"] == ["John Doe", "Jane Doe"]
        assert "booking_date" in result
        assert "message" in result

        # Verify confirmation number format
        assert result["confirmation_number"].startswith("CONF-")

    def test_book_hotel_contract(self):
        """Verify book_hotel returns confirmation structure."""
        from travel_mcp_server import book_hotel

        result = book_hotel(
            hotel_name="Hotel Arts Barcelona",
            checkin="2024-06-15",
            checkout="2024-06-22",
            guests=2,
            guest_name="John Doe"
        )

        assert result["status"] == "confirmed"
        assert "confirmation_number" in result
        assert result["hotel_name"] == "Hotel Arts Barcelona"
        assert result["checkin"] == "2024-06-15"
        assert result["checkout"] == "2024-06-22"
        assert result["guests"] == 2
        assert result["guest_name"] == "John Doe"
        assert "booking_date" in result
        assert "message" in result

    def test_create_calendar_event_contract(self):
        """Verify create_calendar_event returns event structure."""
        from travel_mcp_server import create_calendar_event

        result = create_calendar_event(
            title="Barcelona Trip",
            start_date="2024-06-15",
            end_date="2024-06-22",
            description="Week-long vacation",
            location="Barcelona, Spain"
        )

        assert result["status"] == "created"
        assert "event_id" in result
        assert result["title"] == "Barcelona Trip"
        assert result["start_date"] == "2024-06-15"
        assert result["end_date"] == "2024-06-22"
        assert result["description"] == "Week-long vacation"
        assert result["location"] == "Barcelona, Spain"
        assert "calendar_url" in result
        assert "message" in result

    def test_send_email_contract(self):
        """Verify send_email returns sending status."""
        from travel_mcp_server import send_email

        result = send_email(
            to="user@example.com",
            subject="Your Barcelona Trip Itinerary",
            body="Here is your confirmed itinerary..."
        )

        assert result["status"] == "sent"
        assert "message_id" in result
        assert result["to"] == "user@example.com"
        assert result["subject"] == "Your Barcelona Trip Itinerary"
        assert "sent_at" in result
        assert "message" in result


class TestResourceContracts:
    """Test that resources return valid JSON structures."""

    def test_weather_forecast_contract(self):
        """Verify weather forecast resource returns valid data."""
        from travel_mcp_server import weather_forecast

        result_str = weather_forecast(city="Barcelona", date="2024-06-15")
        result = json.loads(result_str)

        # Verify top-level structure
        assert result["city"] == "Barcelona"
        assert "country" in result
        assert "timezone" in result
        assert result["forecast_start"] == "2024-06-15"
        assert "forecast" in result
        assert "summary" in result

        # Verify forecast days
        forecast = result["forecast"]
        assert len(forecast) == 7  # 7-day forecast

        for day in forecast:
            assert "date" in day
            assert "temperature" in day
            assert "conditions" in day
            assert "precipitation_chance" in day
            assert "humidity" in day
            assert "wind_speed_kmh" in day
            assert "uv_index" in day

            temp = day["temperature"]
            assert "high" in temp
            assert "low" in temp
            assert "unit" in temp
            assert temp["unit"] == "celsius"

    def test_user_preferences_contract(self):
        """Verify user preferences resource returns valid structure."""
        from travel_mcp_server import user_preferences

        result_str = user_preferences(user_id="user123")
        result = json.loads(result_str)

        assert result["user_id"] == "user123"
        assert "preferred_airlines" in result
        assert "seat_preference" in result
        assert "meal_preference" in result
        assert "hotel_rating_min" in result
        assert "loyalty_programs" in result
        assert "accessibility_needs" in result
        assert "budget_range" in result
        assert "interests" in result

        # Verify budget structure
        budget = result["budget_range"]
        assert "min" in budget
        assert "max" in budget
        assert "currency" in budget

    def test_trip_itinerary_contract(self):
        """Verify trip itinerary resource returns complete trip data."""
        from travel_mcp_server import trip_itinerary

        result_str = trip_itinerary(trip_id="trip123")
        result = json.loads(result_str)

        assert result["trip_id"] == "trip123"
        assert "destination" in result
        assert "dates" in result
        assert "flights" in result
        assert "accommodation" in result
        assert "daily_activities" in result
        assert "total_cost" in result
        assert "currency" in result

        # Verify dates structure
        dates = result["dates"]
        assert "start" in dates
        assert "end" in dates
        assert "duration_days" in dates


class TestPromptContracts:
    """Test that prompts return valid message structures."""

    def test_plan_vacation_contract(self):
        """Verify plan_vacation prompt returns valid message list."""
        from travel_mcp_server import plan_vacation

        messages = plan_vacation(
            destination="Barcelona",
            duration=7,
            budget=3000.0,
            interests=["art", "food", "architecture"]
        )

        # Verify messages structure
        assert isinstance(messages, list)
        assert len(messages) >= 3  # system, user, assistant

        # Verify each message has role and content
        for msg in messages:
            assert "role" in msg
            assert "content" in msg
            assert msg["role"] in ["system", "user", "assistant"]
            assert isinstance(msg["content"], str)
            assert len(msg["content"]) > 0

        # Verify specific roles are present
        roles = [msg["role"] for msg in messages]
        assert "system" in roles
        assert "user" in roles
        assert "assistant" in roles

        # Verify content includes key details
        user_message = next(msg for msg in messages if msg["role"] == "user")
        assert "Barcelona" in user_message["content"]
        assert "7" in user_message["content"] or "7-day" in user_message["content"]
        assert "3000" in user_message["content"]


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_search_flights_single_passenger(self):
        """Verify default passenger count of 1."""
        from travel_mcp_server import search_flights

        result = search_flights(
            origin="SFO",
            destination="BCN",
            date="2024-06-15"
            # passengers not provided, should default to 1
        )

        assert result["search_metadata"]["passengers"] == 1

    def test_search_hotels_nights_calculation(self):
        """Verify correct calculation of nights."""
        from travel_mcp_server import search_hotels

        result = search_hotels(
            city="Barcelona",
            checkin="2024-06-15",
            checkout="2024-06-18",  # 3 nights
            guests=2
        )

        assert result["search_metadata"]["nights"] == 3

        # Verify prices reflect correct number of nights
        for hotel in result["hotels"]:
            expected_total = hotel["price_per_night"] * 3
            assert hotel["total_price"] == expected_total

    def test_weather_forecast_date_progression(self):
        """Verify weather forecast dates progress correctly."""
        from travel_mcp_server import weather_forecast

        result_str = weather_forecast(city="Barcelona", date="2024-06-15")
        result = json.loads(result_str)

        dates = [day["date"] for day in result["forecast"]]

        # Verify dates are sequential
        for i in range(len(dates) - 1):
            current = datetime.strptime(dates[i], "%Y-%m-%d")
            next_day = datetime.strptime(dates[i + 1], "%Y-%m-%d")
            assert (next_day - current).days == 1

    def test_plan_vacation_no_interests(self):
        """Verify prompt works without interests."""
        from travel_mcp_server import plan_vacation

        messages = plan_vacation(
            destination="Tokyo",
            duration=5,
            budget=2500.0
            # interests not provided
        )

        # Should still return valid messages
        assert len(messages) >= 3

        # Should mention "general exploration" or similar
        user_message = next(msg for msg in messages if msg["role"] == "user")
        assert "Tokyo" in user_message["content"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
