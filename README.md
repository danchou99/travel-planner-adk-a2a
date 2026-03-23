# ✈️ Travel Planner ADK-A2A

[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776ab?logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-ff4b4b?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Pydantic v2](https://img.shields.io/badge/Pydantic-v2-e92063?logo=pydantic&logoColor=white)](https://docs.pydantic.dev)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

> A **production-ready, portfolio-quality** multi-agent travel planning system demonstrating **ADK-style agent orchestration** and **A2A-style structured communication** — built with Python, Pydantic, and Streamlit.

---

## 🎯 What This Project Demonstrates

| Skill | Implementation |
|---|---|
| Multi-agent orchestration | `HostAgent` coordinates 3 specialized agents |
| Structured inter-agent communication | JSON-only A2A contracts via Pydantic models |
| ADK-style agent abstraction | `BaseAgent` with retry, error wrapping, logging |
| LLM-ready architecture | Mock providers easily swappable for real APIs |
| Streamlit production UI | Tabs, expandable cards, budget visualisation |
| Defensive engineering | Partial failure handling, validation, retries |
| Clean code | Type hints, docstrings, modular folder structure |

---

## 🏗️ Architecture

### ADK Pattern (Agent Development Kit style)
Each agent follows a strict interface contract:
- **Single responsibility** — one agent, one domain
- **Standardised I/O** — all agents consume `TravelRequest`, return `AgentResponse`
- **Retry built-in** — exponential backoff via `BaseAgent` decorator
- **Swappable providers** — mock services replaced by real APIs in one line

### A2A Pattern (Agent-to-Agent communication)
Agents communicate through **typed JSON contracts**, not direct function calls:
- `TravelRequest` → inbound A2A contract (shared by all agents)
- `AgentResponse` → outbound A2A envelope (standardised wrapper)
- `FinalItinerary` → assembled output contract (consumed by UI)

```mermaid
graph TD
    UI[🖥️ Streamlit UI] -->|TravelRequest| HA[🧠 HostAgent]

    HA -->|A2A: TravelRequest| FA[✈️ FlightAgent]
    HA -->|A2A: TravelRequest| HO[🏨 HotelAgent]
    HA -->|A2A: TravelRequest| AA[🎯 ActivitiesAgent]

    FA -->|AgentResponse: FlightOption list| HA
    HO -->|AgentResponse: HotelOption list| HA
    AA -->|AgentResponse: ActivityItem list| HA

    HA --> B[💰 Budgeting Service]
    HA --> R[📊 Ranking Service]
    HA -->|FinalItinerary| UI

    subgraph Mock Providers
        MF[mock_flights.py]
        MH[mock_hotels.py]
        MA[mock_activities.py]
    end

    FA --> MF
    HO --> MH
    AA --> MA
```

---

## 📁 Folder Structure

```
travel-planner-adk-a2a/
├── app.py                      # Streamlit entrypoint
├── requirements.txt
├── .env.example
├── src/
│   ├── agents/
│   │   ├── base_agent.py       # ADK-style abstract base (retry, error wrap)
│   │   ├── host_agent.py       # Orchestrator — dispatches, merges, assembles
│   │   ├── flight_agent.py
│   │   ├── hotel_agent.py
│   │   └── activities_agent.py
│   ├── schemas/
│   │   ├── request.py          # TravelRequest — shared A2A input contract
│   │   ├── response.py         # AgentResponse — shared A2A output envelope
│   │   ├── flight.py           # FlightOption
│   │   ├── hotel.py            # HotelOption
│   │   ├── activity.py         # ActivityItem
│   │   └── itinerary.py        # FinalItinerary, BudgetSummary, DayPlan
│   ├── services/
│   │   ├── mock_flights.py     # Deterministic flight generator
│   │   ├── mock_hotels.py      # Style-aware hotel generator
│   │   ├── mock_activities.py  # Interest-aligned activity planner
│   │   ├── ranking.py          # Multi-criteria scoring
│   │   └── budgeting.py        # 35/40/25 budget split + warnings
│   ├── config/
│   │   └── settings.py         # Env-var based settings singleton
│   └── utils/
│       ├── logger.py           # Centralised logging
│       ├── validators.py       # Input validation helpers
│       └── helpers.py          # Date math, currency format, JSON serialiser
└── tests/
    ├── conftest.py             # Shared fixtures
    ├── test_flight_agent.py
    ├── test_hotel_agent.py
    ├── test_activities_agent.py
    └── test_host_agent.py      # Includes partial failure mock test
```

---

## 🚀 Quick Start

### 1. Clone and Set Up

```bash
git clone https://github.com/your-handle/travel-planner-adk-a2a.git
cd travel-planner-adk-a2a

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# MOCK_MODE=true is the default — no API keys needed
```

### 3. Run the App

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

### 4. Run Tests

```bash
pytest tests/ -v
```

---

## 📊 Sample Input

| Field | Example |
|---|---|
| Origin | New York (JFK) |
| Destination | Paris |
| Dates | Jun 1 – Jun 8, 2026 |
| Budget | $4,000 (2 travelers) |
| Style | Balanced |
| Interests | Sightseeing, Food, Culture |

## 📋 Sample Output (truncated)

```json
{
  "trip_overview": {
    "origin": "New York (JFK)",
    "destination": "Paris",
    "duration_nights": 7,
    "travelers": 2,
    "travel_style": "balanced"
  },
  "recommended_flights": [
    {
      "airline": "Air France",
      "flight_number": "AF 412",
      "departure_time": "09:15",
      "arrival_time": "22:30",
      "duration_mins": 435,
      "price_per_person": 680.00,
      "total_price": 1360.00,
      "stops": 0,
      "cabin_class": "Economy",
      "score": 8.74
    }
  ],
  "budget_summary": {
    "total_budget": 4000,
    "estimated_total": 3670.50,
    "remaining_budget": 329.50,
    "is_over_budget": false
  }
}
```

---

## 🌐 Deployment — Streamlit Community Cloud

1. Push this repo to GitHub (public)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your repo → set `app.py` as entrypoint
4. Add `MOCK_MODE=true` in the Secrets section
5. Deploy — live in ~60 seconds

---

## 🔮 Future Improvements

- **Real APIs** — [Amadeus](https://developers.amadeus.com/) for flights, [Booking.com](https://developers.booking.com) for hotels, [Viator](https://viator.com) for activities
- **LLM personalisation** — Use GPT-4o/Gemini to generate custom activity descriptions and trip narratives
- **Async orchestration** — `asyncio.gather()` for parallel agent dispatch (3× speed-up)
- **Agent memory** — Store past trips and surface personalised recommendations
- **Google Maps integration** — Show hotels and activities on an interactive map
- **Calendar export** — `.ics` download for the daily itinerary
- **Multi-destination routing** — Chain multiple legs into a round-world itinerary
- **Price tracking** — Monitor flight prices and alert users to drops
- **Authentication** — Save and revisit past itineraries

---

## 🏆 Recruiter Highlights

This project demonstrates:

1. **Multi-agent systems** — coordinator/specialist pattern with clear separation of concerns
2. **Structured LLM output design** — Pydantic contracts enforcing schema at every boundary
3. **Production patterns** — retry logic, graceful degradation, partial failure handling
4. **Clean architecture** — config-driven, testable, zero coupling between agents
5. **Streamlit expertise** — custom CSS, tabs, expandable cards, file downloads
6. **Test engineering** — unit tests with mocking, schema validation, edge cases

---

## 📄 License

MIT — free to use, fork, and extend.
