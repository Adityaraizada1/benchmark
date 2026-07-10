# 📊 Benchmark Intelligence System

A modular, Python-based internal tool that collects benchmark data from public sources, normalizes KPIs into a 0–100 scoring system across five performance pillars, and presents insights via a premium Streamlit dashboard with AI-powered summaries.

---

## ✨ Features

- **Multi-Source Data Collection** — World Bank, OECD, GitHub, Stack Overflow, and curated seed data
- **5-Pillar Scoring** — Speed · Quality · Efficiency · Business Impact · Collaboration
- **9 Department Coverage** — Engineering, Product, Sales, Marketing, Operations, Finance, HR, Legal, Customer Support
- **0–100 Normalization** — Min-max scaling with configurable bounds and directionality
- **Historical Tracking** — Append-only snapshots for trend analysis and YoY comparisons
- **AI Insights** — Google Gemini-powered summaries and gap analysis (with structured fallback)
- **Premium Dashboard** — Dark-themed Streamlit UI with Plotly charts, radar comparisons, and export
- **Automated Refresh** — APScheduler with daily/weekly collection jobs
- **Deduplication** — SHA256-based collection keys prevent duplicate records

---

## 🚀 Quick Start

### 1. Clone & Setup

```bash
cd benchmarks
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your API keys (optional):
#   GEMINI_API_KEY=your-key    ← for AI insights
#   GITHUB_TOKEN=your-token    ← for higher API rate limits
```

### 3. Initialize Database & Load Data

```bash
# Create tables + load seed data (500+ benchmarks)
python scripts/init_db.py --seed
```

### 4. Run Full Pipeline (Optional)

```bash
# Collect from all sources, clean, normalize, and snapshot
python scripts/run_pipeline.py

# Or run specific sources only
python scripts/run_pipeline.py --sources seed github
```

### 5. Launch Dashboard

```bash
streamlit run dashboard/app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 📁 Project Structure

```
benchmarks/
├── config/           # Settings, logging, environment config
├── db/               # SQLAlchemy models, session management
├── collectors/       # Data collection pipeline (one per source)
├── processing/       # Cleaner, normalizer, pillar mapper, trends
├── ai/               # Gemini-powered summarizer & gap analyzer
├── scheduler/        # APScheduler job orchestration
├── dashboard/        # Streamlit UI (5 pages + components)
├── scripts/          # CLI scripts (init, pipeline, scheduler)
├── data/seed/        # Curated CSV seed data
└── tests/            # Pytest test suite
```

---

## 🗄️ Database Schema

| Table | Purpose |
|:---|:---|
| `data_sources` | Registry of collection sources with health tracking |
| `raw_benchmarks` | Immutable raw data as collected (JSON blobs) |
| `benchmarks` | Cleaned, deduplicated canonical records |
| `benchmark_scores` | Normalized 0–100 pillar scores |
| `benchmark_history` | Append-only time-series snapshots |
| `ai_insights` | Cached AI-generated summaries (24h TTL) |

---

## 📊 Dashboard Pages

| Page | Description |
|:---|:---|
| **🏠 Home** | Overview metrics, department coverage, quick actions |
| **🔍 Search** | Full-text KPI search with multi-filter + CSV export |
| **📊 Trends** | Time-series charts, YoY bars, multi-KPI comparison |
| **🏢 Compare** | Radar chart overlays, side-by-side pillar analysis |
| **🤖 AI Insights** | AI summaries + interactive gap analysis |
| **⚙️ Data Sources** | Source health, manual refresh, database info |

---

## 🔄 Automated Refresh

Start the scheduler daemon:

```bash
python scripts/run_scheduler.py
```

Default schedule:
- **Daily** (2:00 AM) — GitHub stats, seed data
- **Weekly** (Sunday 3:00 AM) — World Bank, OECD, Stack Overflow

Configure in `.env`:
```
DAILY_REFRESH_HOUR=2
WEEKLY_REFRESH_DAY=sun
WEEKLY_REFRESH_HOUR=3
```

---

## 🧪 Testing

```bash
pytest tests/ -v
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|:---|:---|
| Database | SQLAlchemy + SQLite (WAL mode) |
| Data | pandas, numpy |
| Collection | requests, wbgapi, tenacity |
| Scheduling | APScheduler |
| Dashboard | Streamlit + Plotly |
| AI | Google Gemini (google-generativeai) |
| Testing | pytest |

---

## 🔮 Future Improvements

- **PostgreSQL migration** — Change one line in `.env`
- **Docker Compose** — Containerized deployment
- **CSV Upload UI** — Import internal benchmark data
- **Slack/Email Alerts** — Notifications on significant changes
- **RBAC** — Role-based access control
- **PDF/Excel Export** — Report generation
- **RAG Pipeline** — Semantic search over benchmark descriptions
- **FastAPI Layer** — REST API for programmatic access

---

## 📄 License

Internal use only. Not for distribution.
# benchmark
