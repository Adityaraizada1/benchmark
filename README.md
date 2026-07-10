# 📊 Benchmark Intelligence System

A modular, Python-based internal research tool that collects benchmark data from trusted public sources, processes and normalizes it into a local database, and displays interactive statistics via a premium custom-styled Streamlit dashboard with offline local AI capability.

---

## ⚡ Key Architectural Upgrades

1. **MongoDB Document Storage**
   - Swapped out SQLite/SQLAlchemy for **MongoDB** (supporting both local instances and remote MongoDB Atlas clusters).
   - Dynamic, semi-structured document model allows flexible benchmark dimensions across various business departments.
   - Compound index constraints ensure full data integrity and zero duplication.

2. **Offline local Insight Engine & Ollama**
   - Zero external LLM API dependencies (no paid keys for OpenAI, Gemini, etc.).
   - Built a local **Insight Engine** executing mathematical Z-Score and IQR anomalies, percentile calculations, and median comparisons.
   - Local offline LLM integration via **Ollama** (`llama3.2`) for natural language summaries, with an automatic template-rendered fallback if the local Ollama server is offline.

3. **Premium Custom UI Navigation**
   - Replaced native Streamlit sidebars with a sleek top horizontal **Navigation Bar** using `st.switch_page`.
   - Sidebar filters have been moved into a clean, collapsible **collapsible filters expander** (`🎯 Filter Dataset`) at the top of active pages, maximizing canvas space.

---

## 🏗️ System Architecture

```mermaid
graph TD
    A[Public Sources: WB, OECD, Stack Overflow, GitHub] -->|BaseCollector| B[(MongoDB: raw_benchmarks)]
    B -->|Cleaner & Deduplicator| C[(MongoDB: benchmarks)]
    C -->|Normalizer Scoring| C
    C -->|Trend Analyzer Snapshot| D[(MongoDB: historical_data)]
    C -->|Insight Engine| E[AI Insights Panel]
    D -->|Trend Analyzer Snapshot| E
    O[Local Ollama Server] -.->|Offline Enrichment| E
    E -->|Custom Top Navbar UI| F[Streamlit Dashboard Interface]
```

---

## 🚀 Getting Started

### 1. Clone & Setup Environment

```bash
cd benchmarks
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment variables

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Define connection strings and options in `.env`:

```env
# Database (MongoDB connection details)
MONGO_URI=mongodb://localhost:27017/
MONGO_DB=benchmark_intel

# GitHub API (optional — increases rate limit from 60 to 5000 req/hr)
GITHUB_TOKEN=your_token_here

# Offline local AI (optional — Ollama local host URL and model)
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3.2

# Scheduler Settings
SCHEDULER_ENABLED=true
DAILY_REFRESH_HOUR=2
WEEKLY_REFRESH_DAY=sun
WEEKLY_REFRESH_HOUR=3
```

### 3. Initialize Collections & Seed Data

Ensure MongoDB is running (e.g. `brew services start mongodb-community@7.0` on Mac) and execute:

```bash
# Create indexes, load curated csv data, and test db connection
python scripts/init_db.py --seed
```

### 4. Run Data Collection Pipeline

```bash
# Collect from World Bank, OECD, GitHub, and Stack Overflow, clean, score, and snapshot
python scripts/run_pipeline.py
```

### 5. Launch Streamlit Dashboard

```bash
streamlit run dashboard/app.py
```

Open your browser at **[http://localhost:8501](http://localhost:8501)**.

---

## 📁 Project Directory Structure

```
benchmarks/
├── config/           # App configuration settings and logger setup
├── db/               # MongoDB driver layer (mongodb.py connection)
├── collectors/       # REST API Collectors (Base, GitHub, SO, World Bank, OECD)
├── processing/       # Data processing (Cleaner, Normalizer, Trend Analyzer)
├── ai/               # Custom local Insight Engine and local Ollama client
├── scheduler/        # APScheduler orchestration on top of MongoDB jobs
├── dashboard/        # Streamlit pages (Search, Trends, Compare, Insights, Sources)
├── scripts/          # Ingestion runner scripts (init, run pipeline, run scheduler)
├── data/seed/        # Curated CSV initial benchmarks
└── tests/            # Database mock pipeline and parsing tests
```

---

## 🗄️ Database Collections Schema

| Collection | Description | Key Indexes |
|:---|:---|:---|
| `data_sources` | Tracks status, active status, schedules, and last execution results | `name` (unique) |
| `raw_benchmarks` | Stores immutable raw source JSON documents | `source_id`, `collection_key` |
| `benchmarks` | Stores standardized, cleaned records with nested `scores` | Compound index (`kpi_name` + `department` + `industry` + `company_size` + `region` + `year`), text search on `kpi_name` |
| `kpi_definitions` | Stores descriptions and optimization bounds for indicators | `kpi_name` (unique) |
| `historical_data` | Stores quarterly/yearly rolling stats snapshots | `kpi_name` + `year` |

---

## 📊 Analytics Calculations

* **0–100 Normalization**: Min-max scoring scales raw metrics between `0` and `100` dynamically, matching directionality requirements (`is_higher_better` flag).
* **Z-Score Anomaly**: Tags benchmarks with a Z-score greater than `2.0` or less than `-2.0` compared to their category's rolling mean as anomaly entries.
* **IQR Anomaly**: Matches data points that fall below $Q1 - 1.5 \times IQR$ or exceed $Q3 + 1.5 \times IQR$ to flag system outliers.
* **Rolling Percentile**: Computes the percentile position of any KPI value compared to historical records of the same department and company size bracket.

---

## 🧪 Testing

Confirm everything works using `pytest` (backed by `mongomock` in-memory database mocks):

```bash
pytest tests/ -v
```
