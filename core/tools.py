"""
Tools for Receptionist Agent
CSV-based booking management and data access tools.
"""

# Update imports to use relative imports

import csv
import os
from datetime import datetime
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field

# Try to import FunctionTool, fallback to simple function if not available
try:
    from openai import FunctionTool
except ImportError:
    # Fallback: create a simple decorator that accepts any kwargs
    def FunctionTool(**kwargs):
        def decorator(func):
            func._tool_name = kwargs.get('name_override') or kwargs.get('name') or func.__name__
            func._tool_description = kwargs.get('description') or func.__doc__
            return func
        return decorator


# CSV file path for bookings
BOOKINGS_CSV = "data/bookings.csv"
BOOKINGS_HEADER = ["booking_id", "client_name", "service", "staff", "date", "time", "duration", "status", "created_at", "cancelled_at"]


class BookingInput(BaseModel):
    """Input for creating a booking"""
    client_name: str = Field(description="Client's name")
    service: str = Field(description="Service name (e.g., 'Swedish Massage', 'Haircut')")
    staff: Optional[str] = Field(default=None, description="Preferred staff member name (optional)")
    date: str = Field(description="Date in YYYY-MM-DD format")
    time: str = Field(description="Time in HH:MM format (24-hour)")
    duration: int = Field(description="Duration in minutes")


class CancellationInput(BaseModel):
    """Input for cancelling a booking"""
    booking_id: Optional[str] = Field(default=None, description="Booking ID to cancel")
    client_name: Optional[str] = Field(default=None, description="Client name (if booking_id not provided)")
    date: Optional[str] = Field(default=None, description="Date of booking (if booking_id not provided)")


class AvailabilityInput(BaseModel):
    """Input for checking availability"""
    service: str = Field(description="Service name")
    staff: Optional[str] = Field(default=None, description="Preferred staff member")
    date: str = Field(description="Date in YYYY-MM-DD format")


def ensure_bookings_file():
    """Ensure bookings CSV file exists with header"""
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(BOOKINGS_CSV):
        with open(BOOKINGS_CSV, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(BOOKINGS_HEADER)


def generate_booking_id() -> str:
    """Generate unique booking ID"""
    return f"BK{datetime.now().strftime('%Y%m%d%H%M%S')}{os.urandom(2).hex()}"


@FunctionTool(
    name="create_booking",
    description="Create a new appointment booking. Stores booking in CSV file."
)
def create_booking(input: BookingInput) -> Dict[str, Any]:
    """
    Create a new booking and save to CSV.
    
    Args:
        input: Booking details
    
    Returns:
        Dictionary with booking_id and confirmation message
    """
    ensure_bookings_file()
    
    booking_id = generate_booking_id()
    created_at = datetime.now().isoformat()
    
    # Write to CSV
    with open(BOOKINGS_CSV, 'a', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            booking_id,
            input.client_name,
            input.service,
            input.staff or "",
            input.date,
            input.time,
            input.duration,
            "confirmed",
            created_at,
            ""  # cancelled_at
        ])
    
    return {
        "booking_id": booking_id,
        "status": "confirmed",
        "message": f"Booking confirmed! Your booking ID is {booking_id}. We'll see you on {input.date} at {input.time}."
    }


@FunctionTool(
    name_override="cancel_booking",
    description="Cancel an existing booking. Updates booking status in CSV file."
)
def cancel_booking(input: CancellationInput) -> Dict[str, Any]:
    """
    Cancel a booking by ID or by client name and date.
    
    Args:
        input: Cancellation details
    
    Returns:
        Dictionary with cancellation status
    """
    ensure_bookings_file()
    
    # Read all bookings
    bookings = []
    with open(BOOKINGS_CSV, 'r', newline='') as f:
        reader = csv.DictReader(f)
        bookings = list(reader)
    
    # Find booking to cancel
    booking_to_cancel = None
    for booking in bookings:
        if input.booking_id and booking['booking_id'] == input.booking_id:
            booking_to_cancel = booking
            break
        elif input.client_name and input.date:
            if (booking['client_name'].lower() == input.client_name.lower() and 
                booking['date'] == input.date and 
                booking['status'] == 'confirmed'):
                booking_to_cancel = booking
                break
    
    if not booking_to_cancel:
        return {
            "status": "error",
            "message": "Booking not found. Please check the booking ID, name, or date."
        }
    
    # Update booking status
    booking_to_cancel['status'] = 'cancelled'
    booking_to_cancel['cancelled_at'] = datetime.now().isoformat()
    
    # Write back to CSV
    with open(BOOKINGS_CSV, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(BOOKINGS_HEADER)
        for booking in bookings:
            writer.writerow([
                booking['booking_id'],
                booking['client_name'],
                booking['service'],
                booking['staff'],
                booking['date'],
                booking['time'],
                booking['duration'],
                booking['status'],
                booking['created_at'],
                booking.get('cancelled_at', '')
            ])
    
    # Check cancellation policy
    created_at = datetime.fromisoformat(booking_to_cancel['created_at'])
    hours_notice = (datetime.now() - created_at).total_seconds() / 3600
    
    if hours_notice < 24:
        return {
            "status": "cancelled",
            "booking_id": booking_to_cancel['booking_id'],
            "message": f"Booking cancelled. Note: Cancellations with less than 24 hours notice incur a 50% fee.",
            "fee_applicable": True
        }
    else:
        return {
            "status": "cancelled",
            "booking_id": booking_to_cancel['booking_id'],
            "message": "Booking cancelled successfully. No cancellation fee applies.",
            "fee_applicable": False
        }


@FunctionTool(
    name_override="check_availability",
    description="Check availability for a service and staff member on a specific date."
)
def check_availability(input: AvailabilityInput) -> Dict[str, Any]:
    """
    Check availability for a service.
    
    Args:
        input: Availability check details
    
    Returns:
        Dictionary with availability information
    """
    ensure_bookings_file()
    
    # Read existing bookings
    existing_bookings = []
    if os.path.exists(BOOKINGS_CSV):
        with open(BOOKINGS_CSV, 'r', newline='') as f:
            reader = csv.DictReader(f)
            existing_bookings = [b for b in reader if b['status'] == 'confirmed' and b['date'] == input.date]
    
    # Filter by staff if specified
    if input.staff:
        existing_bookings = [b for b in existing_bookings if b['staff'].lower() == input.staff.lower()]
    
    # Simple availability check (can be enhanced)
    available_slots = [
        "09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00", "17:00"
    ]
    
    booked_times = [b['time'] for b in existing_bookings]
    available_times = [t for t in available_slots if t not in booked_times]
    
    return {
        "date": input.date,
        "service": input.service,
        "staff": input.staff,
        "available": len(available_times) > 0,
        "available_times": available_times[:5],  # Return first 5 available times
        "message": f"Available times on {input.date}: {', '.join(available_times[:5])}" if available_times else "No availability on this date."
    }


@FunctionTool(
    name_override="get_booking_info",
    description="Get information about a specific booking by ID or client name."
)
def get_booking_info(booking_id: Optional[str] = None, client_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Retrieve booking information.
    
    Args:
        booking_id: Booking ID
        client_name: Client name
    
    Returns:
        Booking information
    """
    ensure_bookings_file()
    
    if not os.path.exists(BOOKINGS_CSV):
        return {"status": "error", "message": "No bookings found."}
    
    with open(BOOKINGS_CSV, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for booking in reader:
            if booking_id and booking['booking_id'] == booking_id:
                return {"status": "found", "booking": booking}
            elif client_name and booking['client_name'].lower() == client_name.lower():
                return {"status": "found", "booking": booking}
    
    return {"status": "not_found", "message": "Booking not found."}


@FunctionTool(
    name_override="list_bookings",
    description="List all bookings for a client or all bookings on a date."
)
def list_bookings(client_name: Optional[str] = None, date: Optional[str] = None) -> Dict[str, Any]:
    """
    List bookings filtered by client name or date.
    
    Args:
        client_name: Filter by client name
        date: Filter by date
    
    Returns:
        List of bookings
    """
    ensure_bookings_file()
    
    if not os.path.exists(BOOKINGS_CSV):
        return {"status": "empty", "bookings": []}
    
    bookings = []
    with open(BOOKINGS_CSV, 'r', newline='') as f:
        reader = csv.DictReader(f)
        for booking in reader:
            if booking['status'] == 'cancelled':
                continue
            if client_name and booking['client_name'].lower() != client_name.lower():
                continue
            if date and booking['date'] != date:
                continue
            bookings.append(booking)
    
    return {
        "status": "success",
        "count": len(bookings),
        "bookings": bookings
    }


# Export all tools
RECEPTIONIST_TOOLS = [
    create_booking,
    cancel_booking,
    check_availability,
    get_booking_info,
    list_bookings
]

