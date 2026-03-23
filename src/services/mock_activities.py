"""
services/mock_activities.py — Day-wise activity planner for mock mode.

Generates a realistic daily itinerary covering all trip days. Activities
are filtered and weighted by the user's selected interests.
"""

import hashlib
import random
from datetime import timedelta
from typing import List

from src.schemas.activity import ActivityItem
from src.schemas.request import Interest, TravelRequest

# ── Activity templates per interest ────────────────────────────────────────
_ACTIVITY_TEMPLATES: dict[str, list[dict]] = {
    "sightseeing": [
        {"name": "Old Town Walking Tour", "time_slot": "Morning", "cost": 20, "hours": 3,
         "desc": "Guided walk through historic streets and landmarks.", "tips": "Wear comfortable shoes."},
        {"name": "City Panorama Viewpoint", "time_slot": "Afternoon", "cost": 0, "hours": 1.5,
         "desc": "Free viewpoint with sweeping city panoramas.", "tips": "Best at sunset."},
        {"name": "National Museum Visit", "time_slot": "Morning", "cost": 15, "hours": 2.5,
         "desc": "Explore thousand years of local history and culture.", "tips": "Book online to skip queues."},
        {"name": "Cathedral & Old Quarter Tour", "time_slot": "Afternoon", "cost": 10, "hours": 2,
         "desc": "Explore the iconic cathedral and medieval quarter.", "tips": "Free on Sunday mornings."},
    ],
    "food": [
        {"name": "Local Food Market Tour", "time_slot": "Morning", "cost": 35, "hours": 2.5,
         "desc": "Sample street food and local delicacies at the central market.", "tips": "Go hungry!"},
        {"name": "Cooking Class — Regional Cuisine", "time_slot": "Afternoon", "cost": 65, "hours": 3,
         "desc": "Learn to cook 3 traditional dishes with a local chef.", "tips": "Book 2 days in advance."},
        {"name": "Sunset Rooftop Dining", "time_slot": "Evening", "cost": 55, "hours": 2,
         "desc": "Dinner with panoramic views at a top-rated rooftop restaurant.", "tips": "Reserve a window table."},
        {"name": "Wine & Tapas Evening", "time_slot": "Evening", "cost": 40, "hours": 2.5,
         "desc": "Guided tapas bar crawl with local wine pairings.", "tips": "Start at 8 PM."},
    ],
    "adventure": [
        {"name": "Half-Day Hiking Trail", "time_slot": "Morning", "cost": 25, "hours": 4,
         "desc": "Scenic hike through national park with waterfall stop.", "tips": "Bring water and sunscreen."},
        {"name": "Kayaking & Snorkelling", "time_slot": "Afternoon", "cost": 70, "hours": 3.5,
         "desc": "Kayak along the coast and snorkel in crystal-clear waters.", "tips": "Suitable for beginners."},
        {"name": "Rock Climbing Session", "time_slot": "Morning", "cost": 55, "hours": 3,
         "desc": "Guided outdoor climbing on scenic limestone cliffs.", "tips": "No experience required."},
        {"name": "Zip-line Canopy Tour", "time_slot": "Afternoon", "cost": 80, "hours": 2.5,
         "desc": "Fly through the forest canopy on 10 exhilarating zip-lines.", "tips": "Weight limit 120 kg."},
    ],
    "nightlife": [
        {"name": "Live Jazz Bar", "time_slot": "Evening", "cost": 20, "hours": 3,
         "desc": "Intimate jazz bar with world-class musicians and craft cocktails.", "tips": "No cover on weekdays."},
        {"name": "Rooftop Cocktail Bar", "time_slot": "Evening", "cost": 30, "hours": 2,
         "desc": "Signature cocktails with a skyline backdrop.", "tips": "Happy hour 6–8 PM."},
        {"name": "Night Market Experience", "time_slot": "Evening", "cost": 15, "hours": 2.5,
         "desc": "Browse night market stalls for street food and souvenirs.", "tips": "Bargaining is expected."},
    ],
    "family": [
        {"name": "Theme Park Day", "time_slot": "Morning", "cost": 60, "hours": 6,
         "desc": "A full day at the region's best family theme park.", "tips": "Buy tickets online for 20% off."},
        {"name": "Aquarium & Marine Centre", "time_slot": "Afternoon", "cost": 30, "hours": 2.5,
         "desc": "Interactive aquarium with touch pools and shark tank.", "tips": "Kids under 3 are free."},
        {"name": "Bicycle Ride Along the River", "time_slot": "Morning", "cost": 18, "hours": 2,
         "desc": "Easy flat cycle route along the scenic riverfront.", "tips": "Tandem bikes available."},
    ],
    "culture": [
        {"name": "Art Gallery & Contemporary Museum", "time_slot": "Morning", "cost": 12, "hours": 2,
         "desc": "World-class contemporary art collection with rotating exhibitions.", "tips": "Free on Tuesdays."},
        {"name": "Traditional Dance Performance", "time_slot": "Evening", "cost": 45, "hours": 2,
         "desc": "Authentic folk dance show in a heritage venue.", "tips": "Dress smart casual."},
        {"name": "Historical Quarters Exploration", "time_slot": "Afternoon", "cost": 0, "hours": 2.5,
         "desc": "Self-guided walk through UNESCO-listed historic district.", "tips": "Download offline map."},
    ],
    "nature": [
        {"name": "Botanical Garden Visit", "time_slot": "Morning", "cost": 8, "hours": 2,
         "desc": "Wander through stunning tropical botanical gardens.", "tips": "Guided tours at 10 AM."},
        {"name": "National Park Safari Ride", "time_slot": "Morning", "cost": 90, "hours": 5,
         "desc": "Jeep safari through national park for wildlife spotting.", "tips": "Book with official guides only."},
        {"name": "Sunrise Yoga in the Park", "time_slot": "Morning", "cost": 0, "hours": 1,
         "desc": "Free community yoga session at the city's central park.", "tips": "Bring your own mat."},
        {"name": "Scenic Valley Picnic", "time_slot": "Afternoon", "cost": 15, "hours": 3,
         "desc": "Packed picnic hamper in a scenic mountain valley.", "tips": "Weather-dependent; check forecast."},
    ],
}

_FALLBACK = [
    {"name": "City Exploration Walk", "time_slot": "Morning", "cost": 0, "hours": 2,
     "desc": "Explore the city's streets and squares at your own pace.", "tips": "Pick up a free map at the hotel."},
    {"name": "Local Café & Relax", "time_slot": "Afternoon", "cost": 10, "hours": 1.5,
     "desc": "Unwind at a charming local café with coffee and pastries.", "tips": "Ask the barista for recommendations."},
    {"name": "Souvenir Shopping", "time_slot": "Afternoon", "cost": 20, "hours": 1.5,
     "desc": "Browse local artisan markets for authentic keepsakes.", "tips": "Prices are often negotiable."},
    {"name": "Scenic Drive / Taxi Tour", "time_slot": "Afternoon", "cost": 30, "hours": 2,
     "desc": "Hire a local driver for a 2-hour scenic overview of the region.", "tips": "Negotiate price upfront."},
]


def _seed(request: TravelRequest) -> int:
    key = f"{request.destination.lower()}-{''.join(i.value for i in request.interests)}"
    return int(hashlib.md5(key.encode()).hexdigest(), 16) % (2**31)


def generate_mock_activities(request: TravelRequest) -> List[ActivityItem]:
    """
    Generate day-wise activities for each day of the trip.

    3 activities per day (Morning / Afternoon / Evening mix) aligned with
    the user's interests. Falls back to generic activities when interest
    template count runs low.
    """
    rng = random.Random(_seed(request))
    duration = request.duration_nights
    interests = [i.value for i in request.interests] or ["sightseeing"]

    # Collect templates from selected interests
    pool: list[dict] = []
    for interest in interests:
        pool.extend(_ACTIVITY_TEMPLATES.get(interest, []))
    rng.shuffle(pool)
    pool.extend(_FALLBACK * 3)  # pad with fallback

    activities: List[ActivityItem] = []
    used: set[str] = set()
    pool_iter = iter(pool)

    for day in range(1, duration + 1):
        trip_date = request.start_date + timedelta(days=day - 1)
        slots_used: set[str] = set()

        for _ in range(3):
            # Pick next unused activity
            tmpl = None
            for candidate in pool:
                if candidate["name"] not in used and candidate["time_slot"] not in slots_used:
                    tmpl = candidate
                    break
            if tmpl is None:
                # Relax uniqueness constraint if pool exhausted
                for candidate in pool:
                    if candidate["time_slot"] not in slots_used:
                        tmpl = candidate
                        break
            if tmpl is None:
                continue

            used.add(tmpl["name"])
            slots_used.add(tmpl["time_slot"])
            is_free = tmpl["cost"] == 0

            # Normalise category from active interests
            category_map = {
                "sightseeing": "Sightseeing", "food": "Food & Drink",
                "adventure": "Adventure", "nightlife": "Nightlife",
                "family": "Family", "culture": "Culture", "nature": "Nature",
            }
            category = "General"
            for interest in interests:
                if tmpl in _ACTIVITY_TEMPLATES.get(interest, []):
                    category = category_map.get(interest, "General")
                    break

            activities.append(
                ActivityItem(
                    day=day,
                    time_slot=tmpl["time_slot"],
                    name=tmpl["name"],
                    category=category,
                    description=tmpl["desc"],
                    estimated_cost=float(tmpl["cost"]),
                    is_free=is_free,
                    duration_hours=float(tmpl["hours"]),
                    tips=tmpl["tips"],
                )
            )

    return activities
