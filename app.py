"""
app.py — Streamlit frontend for the Travel Planner ADK-A2A system.

Run with:
    streamlit run app.py

The UI captures a full travel request, calls the HostAgent orchestrator,
and renders the resulting FinalItinerary in a tabbed, card-based layout.
"""

import json
import sys
from datetime import date, timedelta
from pathlib import Path

import streamlit as st

# ── Make sure src/ is importable when running from project root ───────────────
sys.path.insert(0, str(Path(__file__).parent))

from src.agents.host_agent import HostAgent
from src.config.settings import settings
from src.schemas.itinerary import FinalItinerary
from src.schemas.request import AccommodationPref, Interest, TravelRequest, TravelStyle
from src.utils.helpers import format_currency, format_duration_mins, to_json

# ─────────────────────────────────────────────────────────────────────────────
# Page config
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title=settings.app_title,
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# Custom CSS — premium dark-glass aesthetic
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    /* Hero gradient header */
    .hero {
        background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
        border-radius: 16px;
        padding: 2.5rem 2rem;
        margin-bottom: 1.5rem;
        text-align: center;
    }
    .hero h1 { color: #e0f7fa; font-size: 2.4rem; font-weight: 700; margin: 0; }
    .hero p  { color: #b0bec5; font-size: 1.05rem; margin-top: 0.5rem; }

    /* Info / stat cards */
    .stat-card {
        background: linear-gradient(135deg, #1a2332 0%, #232f3e 100%);
        border: 1px solid #2e3f55;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        margin-bottom: 0.8rem;
    }
    .stat-card h4 { color: #64b5f6; font-size: 0.78rem; font-weight: 600;
                    text-transform: uppercase; letter-spacing: 0.08em; margin: 0 0 0.3rem; }
    .stat-card p  { color: #eceff1; font-size: 1.1rem; font-weight: 500; margin: 0; }

    /* Recommendation cards */
    .rec-card {
        background: linear-gradient(135deg, #1c2b3a 0%, #243347 100%);
        border: 1px solid #2e4a6a;
        border-radius: 14px;
        padding: 1.4rem;
        margin-bottom: 1rem;
        transition: border-color 0.2s;
    }
    .rec-card:hover { border-color: #42a5f5; }
    .rec-card h3 { color: #81d4fa; font-size: 1.1rem; font-weight: 600; margin: 0 0 0.5rem; }
    .rec-card .meta { color: #90a4ae; font-size: 0.85rem; }
    .rec-card .price { color: #a5d6a7; font-size: 1.3rem; font-weight: 700; }
    .score-badge {
        display: inline-block;
        background: #1e3a5f;
        color: #64b5f6;
        border-radius: 20px;
        padding: 2px 10px;
        font-size: 0.78rem;
        font-weight: 600;
    }

    /* Activity timeline */
    .activity-card {
        background: #1a2636;
        border-left: 3px solid #42a5f5;
        border-radius: 0 10px 10px 0;
        padding: 0.9rem 1.2rem;
        margin-bottom: 0.7rem;
    }
    .activity-card h4 { color: #b3e5fc; font-size: 0.95rem; font-weight: 600; margin: 0 0 0.2rem; }
    .activity-card p  { color: #90a4ae; font-size: 0.83rem; margin: 0; }
    .time-tag {
        background: #0d47a1;
        color: #bbdefb;
        border-radius: 4px;
        padding: 1px 7px;
        font-size: 0.73rem;
        font-weight: 600;
        margin-right: 6px;
    }
    .free-tag { background: #1b5e20; color: #c8e6c9; }

    /* Budget bar */
    .budget-row { display: flex; justify-content: space-between; margin-bottom: 0.4rem; color: #cfd8dc; }
    .budget-bar-bg { background: #1e3a55; border-radius: 4px; height: 10px; margin-bottom: 0.8rem; }
    .budget-bar-fill { background: linear-gradient(90deg, #1565c0, #42a5f5); border-radius: 4px; height: 10px; }

    /* Warning / info banners */
    .warn-banner {
        background: #3e2723;
        border: 1px solid #bf360c;
        border-radius: 10px;
        padding: 0.9rem 1.2rem;
        color: #ff8a65;
        font-size: 0.88rem;
        margin-bottom: 0.7rem;
    }
    .info-banner {
        background: #0d2137;
        border: 1px solid #1565c0;
        border-radius: 10px;
        padding: 0.9rem 1.2rem;
        color: #90caf9;
        font-size: 0.88rem;
        margin-bottom: 0.7rem;
    }

    /* Sidebar */
    .mode-badge {
        background: #0a3d2e;
        color: #69f0ae;
        border-radius: 20px;
        padding: 4px 14px;
        font-size: 0.8rem;
        font-weight: 700;
    }
    section[data-testid="stSidebar"] { background: #0f1923; }

    /* Tabs */
    .stTabs [data-baseweb="tab"] { color: #90a4ae; }
    .stTabs [aria-selected="true"] { color: #42a5f5 !important; }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #1565c0, #0d47a1);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        transition: opacity 0.2s;
    }
    .stButton > button:hover { opacity: 0.88; }

    /* Hide Streamlit default header */
    #MainMenu, footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ✈️ Travel Planner AI")
    mode_label = "🟢 Mock Mode" if settings.mock_mode else "🔵 Live Mode"
    st.markdown(f'<span class="mode-badge">{mode_label}</span>', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("**Architecture**")
    st.markdown("""
- 🧠 **HostAgent** — orchestrator  
- ✈️ **FlightAgent** — recommends flights  
- 🏨 **HotelAgent** — finds accommodation  
- 🎯 **ActivitiesAgent** — plans daily itinerary
    """)
    st.markdown("---")
    st.markdown("**Tech Stack**")
    st.markdown("Python · Pydantic · Streamlit  \nADK pattern · A2A contracts")
    st.markdown("---")
    st.caption("github.com/your-handle/travel-planner-adk-a2a")


# ─────────────────────────────────────────────────────────────────────────────
# Hero
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>✈️ Travel Planner AI</h1>
    <p>Multi-agent itinerary planning · ADK orchestration · A2A communication</p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# Travel input form
# ─────────────────────────────────────────────────────────────────────────────
with st.form("travel_form"):
    st.subheader("🗺️ Plan Your Trip")

    col1, col2 = st.columns(2)
    with col1:
        origin = st.text_input("🛫 Origin City / Airport", value="New York (JFK)", placeholder="e.g. New York (JFK)")
        start_date = st.date_input("📅 Departure Date", value=date.today() + timedelta(days=30), min_value=date.today())
        budget = st.number_input("💰 Total Budget (USD)", min_value=200.0, max_value=200_000.0,
                                  value=3500.0, step=100.0, format="%.0f")
        travel_style = st.selectbox(
            "🎭 Travel Style",
            options=[s.value for s in TravelStyle],
            index=1,
            format_func=lambda x: {"budget": "💚 Budget", "balanced": "💛 Balanced", "luxury": "💜 Luxury"}[x],
        )
        accommodation_pref = st.selectbox(
            "🏨 Accommodation Preference",
            options=[a.value for a in AccommodationPref],
            index=0,
            format_func=lambda x: x.title(),
        )

    with col2:
        destination = st.text_input("🛬 Destination City", value="Paris", placeholder="e.g. Paris, Tokyo, Bali")
        end_date = st.date_input("📅 Return Date", value=date.today() + timedelta(days=37),
                                  min_value=date.today() + timedelta(days=1))
        travelers = st.number_input("👥 Number of Travelers", min_value=1, max_value=20, value=2, step=1)
        interests = st.multiselect(
            "🎯 Interests",
            options=[i.value for i in Interest],
            default=["sightseeing", "food", "culture"],
            format_func=lambda x: {
                "adventure": "🧗 Adventure", "food": "🍜 Food", "sightseeing": "🗼 Sightseeing",
                "nightlife": "🎵 Nightlife", "family": "👨‍👩‍👧 Family", "culture": "🎭 Culture", "nature": "🌿 Nature",
            }[x],
        )
        notes = st.text_area("📝 Special Requirements / Notes", placeholder="Vegetarian meals, wheelchair accessibility, etc.", height=70)

    submitted = st.form_submit_button("✨ Plan My Trip", use_container_width=True)


# ─────────────────────────────────────────────────────────────────────────────
# Helpers for rendering
# ─────────────────────────────────────────────────────────────────────────────
def _star(rating: float) -> str:
    full = int(rating)
    half = 1 if rating - full >= 0.5 else 0
    return "⭐" * full + ("½" if half else "")


def _highlight_pills(highlights: list[str]) -> str:
    return " ".join(
        f'<span style="background:#1a3a5c;color:#90caf9;border-radius:20px;'
        f'padding:2px 10px;font-size:0.75rem;margin-right:4px;">{h}</span>'
        for h in highlights
    )


def _render_flights(itinerary: FinalItinerary) -> None:
    flights = itinerary.recommended_flights
    if not flights:
        st.warning("No flight options were returned.")
        return
    st.markdown(f"**{len(flights)} options found** — sorted by recommendation score")
    for i, f in enumerate(flights):
        with st.expander(f"{'🥇' if i==0 else '✈️'} {f.airline} · {f.flight_number} · {format_currency(f.total_price)}", expanded=(i == 0)):
            st.markdown(f"""
<div class="rec-card">
  <h3>{f.airline} <span class="score-badge">Score {f.score}/10</span></h3>
  <p class="meta">
    {f.origin} → {f.destination} &nbsp;|&nbsp; {f.departure_time} – {f.arrival_time}
    &nbsp;|&nbsp; {format_duration_mins(f.duration_mins)} &nbsp;|&nbsp;
    {'Non-stop' if f.stops == 0 else f'{f.stops} stop(s)'} &nbsp;|&nbsp; {f.cabin_class}
  </p>
  <p class="price">{format_currency(f.total_price)} total &nbsp;<span style="font-size:0.85rem;color:#90a4ae;">({format_currency(f.price_per_person)}/person)</span></p>
  <p style="margin-top:0.5rem;">{_highlight_pills(f.highlights)}</p>
</div>
""", unsafe_allow_html=True)


def _render_hotels(itinerary: FinalItinerary) -> None:
    hotels = itinerary.recommended_hotels
    if not hotels:
        st.warning("No hotel options were returned.")
        return
    nights = itinerary.trip_overview.duration_nights
    st.markdown(f"**{len(hotels)} options found** for {nights} night(s) — sorted by recommendation score")
    for i, h in enumerate(hotels):
        with st.expander(f"{'🥇' if i==0 else '🏨'} {h.name} · {h.room_type} · {format_currency(h.total_cost)}", expanded=(i == 0)):
            st.markdown(f"""
<div class="rec-card">
  <h3>{h.name} <span class="score-badge">Score {h.score}/10</span></h3>
  <p class="meta">
    📍 {h.location} &nbsp;|&nbsp; {_star(h.rating)} ({h.rating}/5) &nbsp;|&nbsp;
    Guest score: {h.review_score}/10 &nbsp;|&nbsp; {h.cancellation_policy}
  </p>
  <p class="price">{format_currency(h.total_cost)} total &nbsp;<span style="font-size:0.85rem;color:#90a4ae;">({format_currency(h.nightly_rate)}/night)</span></p>
  <p style="margin-top:0.4rem;color:#90a4ae;font-size:0.85rem;">🛏 {h.room_type} &nbsp;&nbsp; 🏷 Amenities: {', '.join(h.amenities)}</p>
  <p style="margin-top:0.5rem;">{_highlight_pills(h.highlights)}</p>
</div>
""", unsafe_allow_html=True)


def _render_activities(itinerary: FinalItinerary) -> None:
    days = itinerary.daily_itinerary
    if not days:
        st.warning("No activities were planned.")
        return
    for day_plan in days:
        st.markdown(f"#### 📅 Day {day_plan.day} — {day_plan.date.strftime('%A, %b %d')}")
        for act in day_plan.activities:
            free_tag = '<span class="time-tag free-tag">FREE</span>' if act.is_free else ""
            cost_str = "" if act.is_free else f" · ${act.estimated_cost:.0f}/person"
            st.markdown(f"""
<div class="activity-card">
  <h4><span class="time-tag">{act.time_slot}</span>{free_tag} {act.name} <span style="color:#546e7a;font-size:0.8rem;">{act.category}{cost_str}</span></h4>
  <p>{act.description}{f' <em style="color:#607d8b;"> — {act.tips}</em>' if act.tips else ''}</p>
</div>
""", unsafe_allow_html=True)
        st.markdown("")


def _render_budget(itinerary: FinalItinerary) -> None:
    bs = itinerary.budget_summary
    if not bs:
        st.info("No budget summary available.")
        return

    # Status banner
    color = "#c62828" if bs.is_over_budget else "#1b5e20"
    icon = "⚠️" if bs.is_over_budget else "✅"
    label = "Over budget" if bs.is_over_budget else "Within budget"
    st.markdown(f"""
<div style="background:{color}22;border:1px solid {color};border-radius:10px;padding:1rem 1.5rem;margin-bottom:1rem;">
  <strong style="color:{'#ef9a9a' if bs.is_over_budget else '#a5d6a7'};">
    {icon} {label} — Estimated ${bs.estimated_total:,.0f} of ${bs.total_budget:,.0f} budget
  </strong>
</div>
""", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Budget Allocation vs Estimate**")
        items = [
            ("✈️ Flights",        bs.flight_allocation,        bs.estimated_flight_cost),
            ("🏨 Accommodation",   bs.accommodation_allocation,  bs.estimated_accommodation_cost),
            ("🎯 Activities",      bs.activities_allocation,     bs.estimated_activities_cost),
        ]
        for label_txt, alloc, est in items:
            pct = min(int(est / alloc * 100) if alloc else 0, 100)
            over = est > alloc
            bar_color = "#c62828" if over else "#1565c0,#42a5f5"
            st.markdown(f"""
<div class="budget-row"><span>{label_txt}</span><span>{format_currency(est)} / {format_currency(alloc)}</span></div>
<div class="budget-bar-bg"><div class="budget-bar-fill" style="width:{pct}%;background:{'#c62828' if over else 'linear-gradient(90deg,#1565c0,#42a5f5)'};"></div></div>
""", unsafe_allow_html=True)

    with col2:
        st.markdown("**Summary**")
        rows = [
            ("Total Budget", format_currency(bs.total_budget)),
            ("Estimated Flights", format_currency(bs.estimated_flight_cost)),
            ("Estimated Hotels", format_currency(bs.estimated_accommodation_cost)),
            ("Estimated Activities", format_currency(bs.estimated_activities_cost)),
            ("Estimated Total", format_currency(bs.estimated_total)),
            ("Remaining", format_currency(bs.remaining_budget)),
        ]
        for k, v in rows:
            st.markdown(f"""<div class="budget-row"><span>{k}</span><strong>{v}</strong></div>""", unsafe_allow_html=True)

    st.markdown("**Notes**")
    for note in bs.notes:
        st.markdown(f"""<div class="info-banner">{note}</div>""", unsafe_allow_html=True)


def _render_overview(itinerary: FinalItinerary) -> None:
    ov = itinerary.trip_overview
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="stat-card"><h4>Route</h4><p>{ov.origin} → {ov.destination}</p></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="stat-card"><h4>Duration</h4><p>{ov.duration_nights} nights</p></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="stat-card"><h4>Travelers</h4><p>{ov.travelers} person(s)</p></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="stat-card"><h4>Style</h4><p>{ov.travel_style.title()}</p></div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f'<div class="stat-card"><h4>Dates</h4><p>{ov.start_date} → {ov.end_date}</p></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="stat-card"><h4>Interests</h4><p>{", ".join(ov.interests) or "General"}</p></div>', unsafe_allow_html=True)

    if itinerary.warnings:
        st.markdown("**⚠️ Alerts**")
        for w in itinerary.warnings:
            st.markdown(f'<div class="warn-banner">{w}</div>', unsafe_allow_html=True)

    if itinerary.assumptions:
        with st.expander("ℹ️ Assumptions & Notes"):
            for a in itinerary.assumptions:
                st.markdown(f"- {a}")

    # Agent statuses
    st.markdown("**Agent Statuses**")
    cols = st.columns(3)
    for i, (agent, status) in enumerate(itinerary.agent_statuses.items()):
        icon = "✅" if status == "success" else "⚠️" if status == "partial" else "❌"
        cols[i].markdown(f'<div class="stat-card"><h4>{agent}</h4><p>{icon} {status}</p></div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# Orchestration & results
# ─────────────────────────────────────────────────────────────────────────────
if submitted:
    # Basic front-end validation
    errors = []
    if not origin.strip():
        errors.append("Origin city is required.")
    if not destination.strip():
        errors.append("Destination city is required.")
    if end_date <= start_date:
        errors.append("Return date must be after departure date.")
    if budget < 200:
        errors.append("Budget must be at least $200.")

    if errors:
        for e in errors:
            st.error(e)
    else:
        try:
            request = TravelRequest(
                origin=origin.strip(),
                destination=destination.strip(),
                start_date=start_date,
                end_date=end_date,
                budget=float(budget),
                travelers=int(travelers),
                travel_style=TravelStyle(travel_style),
                interests=[Interest(i) for i in interests],
                accommodation_pref=AccommodationPref(accommodation_pref),
                notes=notes.strip() or None,
            )

            with st.spinner("🤖 Agents are planning your trip…"):
                host = HostAgent()
                itinerary: FinalItinerary = host.run(request)

            st.success(f"✅ Your itinerary for **{destination}** is ready!")
            st.markdown("---")

            tab_overview, tab_flights, tab_hotels, tab_activities, tab_budget = st.tabs(
                ["🗺️ Overview", "✈️ Flights", "🏨 Hotels", "🎯 Activities", "💰 Budget"]
            )

            with tab_overview:
                _render_overview(itinerary)

            with tab_flights:
                _render_flights(itinerary)

            with tab_hotels:
                _render_hotels(itinerary)

            with tab_activities:
                _render_activities(itinerary)

            with tab_budget:
                _render_budget(itinerary)

            # JSON download
            st.markdown("---")
            json_str = to_json(itinerary)
            st.download_button(
                label="⬇️ Download Full Itinerary (JSON)",
                data=json_str,
                file_name=f"travel_plan_{destination.lower().replace(' ', '_')}.json",
                mime="application/json",
                use_container_width=True,
            )

        except ValueError as ve:
            st.error(f"❌ Validation error: {ve}")
        except Exception as exc:
            st.error(f"❌ An unexpected error occurred: {exc}")
            st.exception(exc)

else:
    # Landing state
    st.markdown("""
<div class="info-banner">
  👈 Fill in your travel details on the left and click <strong>Plan My Trip</strong> to get started.
  The AI agents will plan flights, accommodation, and a full day-by-day itinerary for you.
</div>
""", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
<div class="stat-card">
  <h4>✈️ Flight Agent</h4>
  <p>4–5 ranked flight options with pricing, duration & cabin class</p>
</div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""
<div class="stat-card">
  <h4>🏨 Hotel Agent</h4>
  <p>4–5 accommodation picks matched to your style and budget</p>
</div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""
<div class="stat-card">
  <h4>🎯 Activities Agent</h4>
  <p>Day-by-day itinerary aligned with your interests and duration</p>
</div>""", unsafe_allow_html=True)
