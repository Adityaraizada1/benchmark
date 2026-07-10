"""
AI Gap Analyzer — identifies performance gaps using local statistical calculations
and MongoDB queries, with optional local LLM analysis.
"""

from typing import Optional
from db.mongodb import get_db
from processing.normalizer import normalize_score
from processing.pillar_mapper import get_pillar_for_kpi
from ai.local_llm import generate_local_llm_response, is_ollama_available
import numpy as np

logger = setup_logging_val = None  # To prevent NameError; setup_logging is imported locally


def analyze_gaps(
    user_values: dict[str, float],
    department: str,
    industry: str = "All Industries",
    company_size: str = None,
    year: int = None,
) -> list[dict]:
    """
    Compare user-provided KPI values against benchmark medians in MongoDB.
    """
    db = get_db()
    gaps = []

    for kpi_name, user_value in user_values.items():
        # Match benchmarks in MongoDB
        query = {
            "kpi_name": kpi_name,
            "department": department
        }
        if industry != "All Industries":
            query["industry"] = industry
        if company_size:
            query["company_size"] = company_size
        if year:
            query["year"] = year

        matched_bms = list(db.benchmarks.find(query))

        if not matched_bms:
            # Try global search for KPI if specific filter yields nothing
            matched_bms = list(db.benchmarks.find({"kpi_name": kpi_name, "department": department}))
            if not matched_bms:
                continue

        kpi_values = [b["kpi_value"] for b in matched_bms if b.get("kpi_value") is not None]
        if not kpi_values:
            continue

        benchmark_median = np.median(kpi_values)
        is_higher_better = matched_bms[0].get("is_higher_better", True)
        unit = matched_bms[0].get("unit", "")
        pillar = get_pillar_for_kpi(kpi_name, department)

        # Get bounds for normalization
        kpi_def = db.kpi_definitions.find_one({"kpi_name": kpi_name})
        min_bound = kpi_def.get("min_bound") if kpi_def else None
        max_bound = kpi_def.get("max_bound") if kpi_def else None

        user_score, _, _ = normalize_score(user_value, kpi_name, is_higher_better, min_bound, max_bound)
        bm_score, _, _ = normalize_score(benchmark_median, kpi_name, is_higher_better, min_bound, max_bound)

        gap_pct = round(user_score - bm_score, 2)

        gaps.append({
            "kpi_name": kpi_name,
            "pillar": pillar,
            "unit": unit,
            "user_value": round(user_value, 2),
            "benchmark_median": round(benchmark_median, 2),
            "user_score": user_score,
            "benchmark_score": bm_score,
            "gap_pct": gap_pct,
            "is_higher_better": is_higher_better,
            "status": "above" if gap_pct >= 0 else "below",
            "recommendation": _generate_recommendation(kpi_name, gap_pct, pillar),
        })

    # Sort by gap (worst first)
    gaps.sort(key=lambda x: x["gap_pct"])
    return gaps


def get_gap_summary(gaps: list[dict]) -> str:
    """
    Generate a markdown summary of gap analysis results.
    Uses local Ollama if available, otherwise generates structured rule-based text.
    """
    if not gaps:
        return "No gaps identified. Provide KPI values to analyze."

    above = [g for g in gaps if g["status"] == "above"]
    below = [g for g in gaps if g["status"] == "below"]

    summary = "## 📊 Performance Gap Analysis\n\n"

    if below:
        summary += "### 🔴 Areas Below Benchmark\n"
        for g in below:
            emoji = "🔻" if g["gap_pct"] < -20 else "🔸"
            summary += (
                f"- {emoji} **{g['kpi_name']}**: Your value ({g['user_value']} {g['unit']}) "
                f"scores **{g['user_score']:.0f}**/100 vs benchmark median "
                f"**{g['benchmark_score']:.0f}**/100 ({g['gap_pct']:+.1f} pts)\n"
                f"  - *{g['recommendation']}*\n"
            )

    if above:
        summary += "\n### 🟢 Areas Meeting or Exceeding Benchmark\n"
        for g in above:
            summary += (
                f"- ✅ **{g['kpi_name']}**: Your value ({g['user_value']} {g['unit']}) "
                f"scores **{g['user_score']:.0f}**/100 vs benchmark median **{g['benchmark_score']:.0f}**/100 "
                f"({g['gap_pct']:+.1f} pts)\n"
            )

    # Try local LLM for summaries
    if is_ollama_available() and below:
        gap_text = "\n".join(
            f"- {g['kpi_name']} ({g['pillar']}): {g['gap_pct']:+.1f} pts gap, "
            f"your_value={g['user_value']}, benchmark_median={g['benchmark_median']}"
            for g in below
        )
        prompt = f"""
As a performance consultant, analyze these benchmark gaps and write 3 highly actionable bulleted recommendations.
Be concise (under 150 words). Do not include introductory text.

Gaps:
{gap_text}
"""
        system_prompt = "You are a professional corporate operations consultant."
        ai_summary = generate_local_llm_response(prompt, system_prompt)
        if ai_summary:
            summary += f"\n### 🤖 Offline Local LLM Consultation\n{ai_summary}\n"

    return summary


def _generate_recommendation(kpi_name: str, gap_pct: float, pillar: str) -> str:
    """Generate a contextual recommendation based on the gap."""
    if gap_pct >= 0:
        return "Performance is at or above benchmark. Maintain current approach."

    severity = "significantly" if gap_pct < -20 else "moderately" if gap_pct < -10 else "slightly"

    recommendations = {
        "Speed": f"Process is {severity} slower than benchmark. Review automation opportunities and bottleneck analysis.",
        "Quality": f"Quality metrics are {severity} below standard. Consider investment in testing, training, or process refinement.",
        "Efficiency": f"Efficiency is {severity} below benchmark. Evaluate resource allocation and tool optimization.",
        "Business Impact": f"Business impact is {severity} below peers. Review strategy alignment and growth levers.",
        "Collaboration": f"Collaboration metrics are {severity} behind. Consider cross-functional initiatives and tooling improvements.",
    }

    return recommendations.get(
        pillar,
        f"Performance is {severity} below benchmark ({gap_pct:+.1f} pts). Investigate root causes."
    )
