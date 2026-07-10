"""
Benchmark Intelligence System — Central Configuration.

All settings are loaded from environment variables with sensible defaults.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# ──────────────────────────────────────────────
# Paths
# ──────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

DATA_DIR = PROJECT_ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
SEED_DIR = DATA_DIR / "seed"

# Ensure directories exist
CACHE_DIR.mkdir(parents=True, exist_ok=True)
SEED_DIR.mkdir(parents=True, exist_ok=True)

# Try loading from streamlit secrets if available
import streamlit as st

def get_secret_or_env(key, default=""):
    try:
        # Check streamlit secrets
        if key in st.secrets:
            return st.secrets[key]
    except Exception:
        pass
    # Fallback to os.environ
    return os.getenv(key, default)

# ──────────────────────────────────────────────
# Database (MongoDB)
# ──────────────────────────────────────────────
MONGO_URI = get_secret_or_env("MONGO_URI", "mongodb://localhost:27017/")
MONGO_DB = get_secret_or_env("MONGO_DB", "benchmark_intel")

# ──────────────────────────────────────────────
# API Keys & Local AI Settings
# ──────────────────────────────────────────────
GITHUB_TOKEN = get_secret_or_env("GITHUB_TOKEN", "")
OLLAMA_HOST = get_secret_or_env("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = get_secret_or_env("OLLAMA_MODEL", "llama3.2")



# ──────────────────────────────────────────────
# Scheduler
# ──────────────────────────────────────────────
SCHEDULER_ENABLED = os.getenv("SCHEDULER_ENABLED", "true").lower() == "true"
DAILY_REFRESH_HOUR = int(os.getenv("DAILY_REFRESH_HOUR", "2"))
WEEKLY_REFRESH_DAY = os.getenv("WEEKLY_REFRESH_DAY", "sun")
WEEKLY_REFRESH_HOUR = int(os.getenv("WEEKLY_REFRESH_HOUR", "3"))

# ──────────────────────────────────────────────
# Logging
# ──────────────────────────────────────────────
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# ──────────────────────────────────────────────
# Data Source Configuration
# ──────────────────────────────────────────────
WORLD_BANK_INDICATORS = {
    "NY.GDP.PCAP.CD": {"name": "GDP per Capita", "department": "Finance", "pillar": "Business Impact"},
    "GB.XPD.RSDV.GD.ZS": {"name": "R&D Expenditure (% GDP)", "department": "Engineering", "pillar": "Efficiency"},
    "SL.TLF.CACT.ZS": {"name": "Labor Force Participation Rate", "department": "HR", "pillar": "Efficiency"},
    "IT.NET.USER.ZS": {"name": "Internet Users (% Population)", "department": "Engineering", "pillar": "Speed"},
    "IC.BUS.EASE.XQ": {"name": "Ease of Doing Business Score", "department": "Operations", "pillar": "Efficiency"},
    "SL.GDP.PCAP.EM.KD": {"name": "GDP per Person Employed", "department": "Operations", "pillar": "Business Impact"},
    "SE.XPD.TOTL.GD.ZS": {"name": "Education Expenditure (% GDP)", "department": "HR", "pillar": "Quality"},
    "NY.GDP.MKTP.KD.ZG": {"name": "GDP Growth Rate", "department": "Finance", "pillar": "Business Impact"},
}

OECD_DATASETS = {
    "QNA": {
        "name": "Quarterly National Accounts",
        "subjects": ["B1_GE"],  # GDP
        "department": "Finance",
        "pillar": "Business Impact",
    },
    "STLABOUR": {
        "name": "Short-Term Labour Statistics",
        "subjects": ["LREM64TT"],  # Employment rate
        "department": "HR",
        "pillar": "Efficiency",
    },
}

GITHUB_REPOS_TO_TRACK = [
    "microsoft/vscode",
    "facebook/react",
    "tensorflow/tensorflow",
    "kubernetes/kubernetes",
    "python/cpython",
    "golang/go",
    "rust-lang/rust",
    "apache/spark",
    "pytorch/pytorch",
    "openai/openai-python",
]

# ──────────────────────────────────────────────
# Departments & Pillars (canonical lists)
# ──────────────────────────────────────────────
DEPARTMENTS = [
    "Engineering",
    "Product",
    "Sales",
    "Marketing",
    "Operations",
    "Finance",
    "HR",
    "Legal",
    "Customer Support",
]

PILLARS = [
    "Speed",
    "Quality",
    "Efficiency",
    "Business Impact",
    "Collaboration",
]

COMPANY_SIZES = ["Startup (1-50)", "SMB (51-200)", "Mid-Market (201-1000)", "Enterprise (1000+)"]
REGIONS = ["North America", "Europe", "Asia Pacific", "Latin America", "Middle East & Africa", "Global"]
INDUSTRIES = [
    "Technology",
    "Finance & Banking",
    "Healthcare",
    "Manufacturing",
    "Retail & E-commerce",
    "Education",
    "Energy",
    "Government",
    "Media & Entertainment",
    "Professional Services",
]
