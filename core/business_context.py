"""
Business Context for Lumina Spa & Salon
Contains all business rules, staff information, services, and policies.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from enum import Enum


class ServiceType(Enum):
    MASSAGE = "massage"
    HAIR = "hair"
    NAILS = "nails"
    MED_SPA = "med_spa"


class StaffMember:
    def __init__(self, name: str, role: str, specialties: List[str], 
                 availability: Dict[str, List[Tuple[int, int]]], 
                 special_notes: str = ""):
        self.name = name
        self.role = role
        self.specialties = specialties
        self.availability = availability  # {"monday": [(9, 17)], ...}
        self.special_notes = special_notes
        self.bookings = []  # List of (start_time, end_time, service, client_name)
    
    def is_available(self, day: str, start_time: int, duration: int) -> bool:
        """Check if staff member is available at given time"""
        if day.lower() not in self.availability:
            return False
        
        end_time = start_time + duration
        available_slots = self.availability[day.lower()]
        
        # Check if time falls within any available slot
        for slot_start, slot_end in available_slots:
            if start_time >= slot_start and end_time <= slot_end:
                # Check for conflicts with existing bookings
                for booking_start, booking_end, _, _ in self.bookings:
                    if not (end_time <= booking_start or start_time >= booking_end):
                        return False
                return True
        return False
    
    def add_booking(self, start_time: int, end_time: int, service: str, client_name: str):
        """Add a booking to staff member's schedule"""
        self.bookings.append((start_time, end_time, service, client_name))
        self.bookings.sort()


class Service:
    def __init__(self, name: str, duration: int, service_type: ServiceType,
                 required_staff: Optional[str] = None,
                 special_requirements: List[str] = None,
                 buffer_time: int = 0):
        self.name = name
        self.duration = duration  # in minutes
        self.service_type = service_type
        self.required_staff = required_staff  # Staff name if specific
        self.special_requirements = special_requirements or []
        self.buffer_time = buffer_time  # Time needed before/after (e.g., for heating stones)


# Business Profile
BUSINESS_NAME = "Lumina Spa & Salon"
LOCATION = "Downtown Metro Area"
VIBE = "Accessible Luxury"

# Staff Members
STAFF = {
    "sarah": StaffMember(
        name="Sarah",
        role="Massage Lead",
        specialties=["Swedish Massage", "Hot Stone Massage", "Aromatherapy"],
        availability={
            "monday": [(9, 17)],
            "tuesday": [(9, 17)],
            "wednesday": [(9, 17)],
            "thursday": [(9, 17)],
            "friday": [(9, 17)],
            "saturday": [(10, 16)],
        },
        special_notes="Local celebrity, booked 3 weeks in advance"
    ),
    "mike": StaffMember(
        name="Mike",
        role="Deep Tissue Specialist",
        specialties=["Deep Tissue Massage", "Sports Massage", "Therapeutic Massage"],
        availability={
            "monday": [(10, 18)],
            "tuesday": [(10, 18)],
            "wednesday": [(10, 18)],
            "thursday": [(10, 18)],
            "friday": [(10, 18)],
            "saturday": [(9, 15)],
        },
        special_notes="Known for 'painful but effective' work"
    ),
    "elena": StaffMember(
        name="Elena",
        role="Nail Specialist",
        specialties=["Manicure", "Pedicure", "Gel Nails", "Nail Art"],
        availability={
            "monday": [(9, 18)],
            "tuesday": [(9, 18)],
            "wednesday": [(9, 18)],
            "thursday": [(9, 18)],
            "friday": [(9, 18)],
            "saturday": [(9, 17)],
        },
        special_notes="Very fast, can handle quick appointments"
    ),
    "dr_aesha": StaffMember(
        name="Dr. Aesha",
        role="Med-Spa Doctor",
        specialties=["Botox", "Fillers", "Medical Consultations"],
        availability={
            "thursday": [(10, 16)],
        },
        special_notes="Only available on Thursdays"
    ),
}

# Services Catalog
SERVICES = {
    "hair_color": Service(
        name="Hair Color",
        duration=240,  # 4 hours
        service_type=ServiceType.HAIR,
        special_requirements=["Requires 4-hour block"]
    ),
    "root_touchup": Service(
        name="Root Touch-up",
        duration=120,  # 2 hours
        service_type=ServiceType.HAIR
    ),
    "haircut": Service(
        name="Haircut",
        duration=60,
        service_type=ServiceType.HAIR
    ),
    "balayage": Service(
        name="Balayage",
        duration=240,  # 4 hours
        service_type=ServiceType.HAIR
    ),
    "swedish_massage": Service(
        name="Swedish Massage",
        duration=60,
        service_type=ServiceType.MASSAGE,
        required_staff="sarah"
    ),
    "hot_stone_massage": Service(
        name="Hot Stone Massage",
        duration=90,
        service_type=ServiceType.MASSAGE,
        required_staff="sarah",
        buffer_time=60  # 1 hour gap needed to heat stones
    ),
    "deep_tissue_massage": Service(
        name="Deep Tissue Massage",
        duration=60,
        service_type=ServiceType.MASSAGE,
        required_staff="mike"
    ),
    "manicure": Service(
        name="Manicure",
        duration=45,
        service_type=ServiceType.NAILS,
        required_staff="elena"
    ),
    "pedicure": Service(
        name="Pedicure",
        duration=60,
        service_type=ServiceType.NAILS,
        required_staff="elena"
    ),
    "gel_nails": Service(
        name="Gel Nails",
        duration=60,
        service_type=ServiceType.NAILS,
        required_staff="elena"
    ),
    "botox": Service(
        name="Botox",
        duration=30,
        service_type=ServiceType.MED_SPA,
        required_staff="dr_aesha",
        special_requirements=["Medical Waiver Required"]
    ),
    "fillers": Service(
        name="Fillers",
        duration=45,
        service_type=ServiceType.MED_SPA,
        required_staff="dr_aesha",
        special_requirements=["Medical Waiver Required"]
    ),
}

# Service Aliases (for natural language understanding)
SERVICE_ALIASES = {
    "haircut": ["haircut", "cut", "trim"],
    "hair_color": ["hair color", "coloring", "dye", "color"],
    "root_touchup": ["root touchup", "roots", "touch up", "gray roots"],
    "balayage": ["balayage", "balayage color"],
    "swedish_massage": ["swedish massage", "swedish", "relaxation massage"],
    "hot_stone_massage": ["hot stone", "hot stone massage", "stone massage"],
    "deep_tissue_massage": ["deep tissue", "deep tissue massage", "therapeutic"],
    "manicure": ["manicure", "mani"],
    "pedicure": ["pedicure", "pedi"],
    "gel_nails": ["gel nails", "gel", "gel manicure"],
    "botox": ["botox", "botulinum"],
    "fillers": ["fillers", "dermal fillers"],
}

# Policies
POLICIES = {
    "cancellation_fee": {
        "threshold_hours": 24,
        "fee_percentage": 50,
        "message": "Cancellations with less than 24 hours notice incur a 50% fee."
    },
    "lateness_policy": {
        "grace_period_minutes": 15,
        "auto_cancel": True,
        "message": "Arriving more than 15 minutes late results in automatic cancellation."
    },
    "parking_note": "Parking is challenging in our downtown location. Please plan extra time."
}

# Common customer pain points and contexts
CUSTOMER_CONTEXTS = {
    "parking_stress": "Customer is running late due to parking",
    "pain_urgent": "Customer is in pain and needs immediate relief",
    "celebrity_request": "Customer specifically wants Sarah (booked out)",
    "time_constraint": "Customer has limited time available",
    "med_spa_timing": "Customer wants med-spa service on wrong day",
    "cancellation_dispute": "Customer disputing cancellation fee",
    "first_time": "First-time caller, unfamiliar with services",
    "regular_customer": "Returning customer, knows the system",
}


