"""
AI Summarizer wrapper for local/offline execution.

Uses rule-based insights engine and optional local Ollama LLM to generate
natural language summaries.
"""

from ai.insight_engine import generate_deterministic_insights
from ai.local_llm import generate_local_llm_response, is_ollama_available
from db.mongodb import get_db
import pandas as pd
import numpy as np


def summarize_benchmarks(
    benchmark_data: list[dict],
    department: str = "All",
    industry: str = "All",
    context: str = "",
) -> str:
    """
    Generate natural language benchmark summaries offline.
    Uses local rule-based engine + local Ollama if available.
    """
    if not benchmark_data:
        return "No benchmark data available for analysis."

    # 1. Fetch deterministic statistical insights
    insights = []
    if department != "All":
        insights = generate_deterministic_insights(department, industry)

    # 2. Compute aggregate metrics
    scores = [d.get("score", 50) for d in benchmark_data if "score" in d]
    avg_score = np.mean(scores) if scores else 50.0

    # Group by pillar
    pillar_scores = {}
    for d in benchmark_data:
        p = d.get("pillar", "Efficiency")
        if p not in pillar_scores:
            pillar_scores[p] = []
        if "score" in d:
            pillar_scores[p].append(d["score"])

    pillar_avgs = {
        p: round(np.mean(s), 1) for p, s in pillar_scores.items() if s
    }

    # Format insights list
    insights_text = ""
    if insights:
        insights_text = "\n".join(f"- {i['text']}" for i in insights)
    else:
        insights_text = "- All metrics are within normal bounds. No major trend changes detected."

    # 3. Format structured template fallback
    markdown_fallback = f"""## 📊 Rule-Based Benchmark Report

**Department:** {department}
**Industry:** {industry}
**Overall Health Score:** {avg_score:.1f}/100

### 💡 Key Findings
{insights_text}

### 📏 Pillar Performance Breakdown
"""
    for pillar, avg in sorted(pillar_avgs.items(), key=lambda x: x[1], reverse=True):
        bar = "█" * int(avg / 5) + "░" * (20 - int(avg / 5))
        markdown_fallback += f"- **{pillar}:** {avg:.1f}/100 `{bar}`\n"

    markdown_fallback += f"\n*Analysis generated locally using rule-based metrics across {len(benchmark_data)} indicators.*"

    # 4. Try Local LLM enrichment if Ollama is available
    if is_ollama_available():
        prompt = f"""
You are a senior business analyst. Rewrite this rule-based report into a professional executive summary.
Keep it under 300 words, highly professional, and do not make up any numbers. Focus on the highlights and suggestions.

Rules & Findings:
{insights_text}

Pillar Scores:
{str(pillar_avgs)}

Overall Score: {avg_score:.1f}/100
Context: {context}
"""
        system_prompt = "You are a professional internal research assistant."
        llm_response = generate_local_llm_response(prompt, system_prompt)
        if llm_response:
            return llm_response

    return markdown_fallback
