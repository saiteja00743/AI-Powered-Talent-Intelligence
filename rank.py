"""
rank.py -- Redrob Intelligent Candidate Discovery & Ranking
===========================================================
Challenge: Redrob India.Runs Data & AI Challenge
Role:      Senior AI Engineer (Founding Team)

Usage:
    python rank.py --candidates ./candidates.jsonl --out ./submission.csv

Constraints:
    - No network calls during ranking
    - Runs in ≤ 5 minutes on CPU with 16 GB RAM
    - Output: CSV with columns [candidate_id, rank, score, reasoning]
    - Scores are in [0.0, 1.0], ranks are 1-indexed (ascending)
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from datetime import date, datetime
from typing import Any

# ─────────────────────────────────────────────────────────────────────────────
# JD CONSTANTS  (hardcoded for Senior AI Engineer @ Redrob)
# ─────────────────────────────────────────────────────────────────────────────

# Reference date for activity calculations
REFERENCE_DATE = date(2026, 6, 20)

# ── Tier-A skills: core retrieval/ranking/ML (weight 1.0 each) ───────────────
SKILLS_TIER_A: set[str] = {
    "nlp", "natural language processing",
    "rag", "retrieval augmented generation",
    "llm", "large language model", "large language models",
    "fine-tuning", "fine tuning", "llm fine-tuning", "llm finetuning",
    "lora", "qlora", "peft", "instruction tuning",
    "sentence transformers", "sentence-transformers",
    "embeddings", "text embeddings", "dense retrieval",
    "vector database", "vector databases", "vector db",
    "faiss", "pinecone", "milvus", "qdrant", "weaviate",
    "opensearch", "elasticsearch",
    "information retrieval", "semantic search", "hybrid search",
    "learning to rank", "learning-to-rank", "ltr",
    "ndcg", "mrr", "map", "ranking evaluation", "offline evaluation",
    "bm25", "tfidf", "tf-idf",
    "recommendation system", "recommendation systems", "recommender system",
    "transformers", "hugging face", "huggingface",
    "bert", "roberta", "gpt", "llama",
    "a/b testing", "a/b test", "ab testing", "online evaluation",
    "mlops", "ml platform", "model serving",
    "reranking", "re-ranking", "cross-encoder",
    "tts", "speech recognition",  # included but lower relevance handled by tier
}

# ── Tier-B skills: supporting ML stack (weight 0.6 each) ─────────────────────
SKILLS_TIER_B: set[str] = {
    "pytorch", "tensorflow", "keras", "jax",
    "scikit-learn", "sklearn", "xgboost", "lightgbm",
    "mlflow", "weights & biases", "wandb", "weights and biases",
    "spark", "pyspark", "apache spark",
    "databricks", "snowflake",
    "python", "pydantic", "fastapi",
    "milvus", "onnx", "triton", "bentoml",
    "statistical modeling", "bayesian", "probabilistic",
    "feature engineering", "feature store",
    "data pipelines", "etl",
    "apache beam", "apache flink", "kafka",
    "image classification", "object detection", "computer vision",  # nice-to-have
    "gans", "generative ai",
    "speech", "audio processing",
}

# ── Tier-C skills: engineering/infra/misc (weight 0.3 each) ──────────────────
SKILLS_TIER_C: set[str] = {
    "aws", "gcp", "azure", "cloud",
    "docker", "kubernetes", "k8s",
    "airflow", "prefect", "dagster",
    "sql", "postgresql", "mysql",
    "git", "github", "gitlab",
    "flask", "django",
    "node.js", "javascript", "typescript",
    "react", "angular", "vue",
    "go", "java", "scala", "rust", "c++",
    "redis", "mongodb",
    "linux", "bash", "shell",
    "excel", "powerpoint", "tableau", "power bi",
    "sap", "six sigma", "project management",
    "accounting", "marketing", "seo", "content writing",  # non-tech filler
}

# ── AI-specific assessment skills to look for bonuses ────────────────────────
AI_ASSESSMENT_SKILLS: set[str] = {
    "nlp", "natural language processing",
    "fine-tuning", "llm fine-tuning",
    "embeddings", "information retrieval",
    "recommendation system",
    "image classification", "speech recognition",
    "transformers", "bert",
}

# ── Proficiency multipliers ───────────────────────────────────────────────────
PROFICIENCY_MULT: dict[str, float] = {
    "expert":       1.00,
    "advanced":     0.85,
    "intermediate": 0.65,
    "beginner":     0.40,
}

# ── Target job titles (AI/ML focus) ───────────────────────────────────────────
TITLES_PERFECT: set[str] = {
    "ml engineer", "machine learning engineer", "ai engineer",
    "senior ml engineer", "senior machine learning engineer", "senior ai engineer",
    "lead ml engineer", "principal ml engineer", "staff ml engineer",
    "research engineer", "applied scientist", "applied ml engineer",
    "data scientist", "senior data scientist", "lead data scientist",
    "nlp engineer", "nlp scientist", "search engineer",
    "ranking engineer", "recommendation engineer", "retrieval engineer",
    "ai researcher", "ml researcher",
    "junior ml engineer", "junior machine learning engineer",
}

TITLES_GOOD: set[str] = {
    "software engineer", "backend engineer", "backend developer",
    "full stack engineer", "senior software engineer", "staff software engineer",
    "data engineer", "analytics engineer", "senior data engineer",
    "platform engineer", "infrastructure engineer",
    "tech lead", "engineering lead",
    "solutions architect", "cloud architect",
    "senior machine learning engineer",  # already in perfect but just in case
}

TITLES_NEUTRAL: set[str] = {
    "product manager", "program manager", "engineering manager",
    "devops engineer", "sre", "site reliability engineer",
    "qa engineer", "quality assurance",
    "business analyst",
    "consultant",
    "junior software engineer", "associate engineer",
    "intern",
}

# Job titles that are red-flags if AI skills are absent from actual work history
TITLES_IRRELEVANT: set[str] = {
    "hr manager", "human resources manager", "hr", "recruiter",
    "marketing manager", "content writer", "content marketer",
    "accountant", "finance manager", "financial analyst",
    "sales executive", "sales manager", "account executive",
    "customer support", "customer service", "support specialist",
    "operations manager", "project manager",
    "graphic designer", "ui designer", "ux designer",
    "mechanical engineer", "civil engineer", "electrical engineer",
    "chemical engineer",
    "supply chain", "logistics",
}

# ── Pure-services-company names (penalty if ALL jobs are here) ────────────────
SERVICES_COMPANIES: set[str] = {
    "tcs", "tata consultancy services",
    "infosys",
    "wipro",
    "accenture",
    "cognizant",
    "capgemini",
    "hcl", "hcl technologies",
    "tech mahindra",
    "mphasis",
    "hexaware",
    "ltimindtree", "larsen & toubro infotech",
    "persistent systems",
    "niit technologies",
    "birlasoft",
    "zensar",
    "syntel",
}

# ── Keywords signaling production ML experience in descriptions ───────────────
PROD_ML_KEYWORDS: list[str] = [
    "deployed", "production", "served", "serving",
    "embeddings", "embedding",
    "retrieval", "search", "ranking", "ranked",
    "recommendation", "recommender",
    "faiss", "pinecone", "milvus", "qdrant", "weaviate",
    "opensearch", "elasticsearch",
    "fine-tuned", "fine tuning", "finetuned",
    "a/b test", "a/b testing", "online experiment",
    "ndcg", "mrr", "recall@", "precision@",
    "vector", "semantic search",
    "llm", "large language model",
    "bert", "gpt", "transformer",
    "mlflow", "wandb", "model registry",
    "inference", "latency", "throughput",
    "real-time", "real time",
    "scale", "scalable", "million", "billion",
]

# ── Education field bonuses ───────────────────────────────────────────────────
EDU_FIELD_AI: set[str] = {
    "computer science", "cs", "artificial intelligence", "ai",
    "machine learning", "ml", "data science", "statistics",
    "information technology", "it", "software engineering",
    "electronics", "electrical engineering", "mathematics",
    "computational linguistics", "natural language processing",
}


# ─────────────────────────────────────────────────────────────────────────────
# SCORING FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def _normalise(s: str) -> str:
    """Lowercase and strip a string for fuzzy matching."""
    return s.lower().strip()


def _days_since(date_str: str) -> int:
    """Return days from date_str (YYYY-MM-DD) to REFERENCE_DATE."""
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d").date()
        return (REFERENCE_DATE - d).days
    except Exception:
        return 9999


def score_skills(candidate: dict[str, Any]) -> tuple[float, list[str]]:
    """
    Score candidate's skill section against the JD skill taxonomy.
    Returns (normalised_score 0-1, reasoning_fragments).
    """
    skills: list[dict] = candidate.get("skills", [])
    assessment_scores: dict[str, float] = (
        candidate.get("redrob_signals", {}).get("skill_assessment_scores", {})
    )

    raw = 0.0
    max_possible = 0.0
    matched_tier_a: list[str] = []
    matched_tier_b: list[str] = []

    for skill_obj in skills:
        name_raw = skill_obj.get("name", "")
        name = _normalise(name_raw)
        proficiency = _normalise(skill_obj.get("proficiency", "intermediate"))
        endorsements = int(skill_obj.get("endorsements", 0))
        duration_months = int(skill_obj.get("duration_months", 0))
        prof_mult = PROFICIENCY_MULT.get(proficiency, 0.65)

        # Endorsement boost (soft signal, small)
        endorsement_boost = min(endorsements / 100.0, 0.15)
        # Duration boost: > 24 months → small bonus
        duration_boost = 0.05 if duration_months >= 24 else 0.0

        # Assessment bonus
        assessment_bonus = 0.0
        for a_name, a_score in assessment_scores.items():
            if _normalise(a_name) == name and a_score >= 70:
                assessment_bonus = 0.15
                break

        if name in SKILLS_TIER_A:
            base = 1.0
            skill_score = base * prof_mult + endorsement_boost + duration_boost + assessment_bonus
            raw += skill_score
            max_possible += 1.0 + 0.15 + 0.05 + 0.15
            if proficiency in ("advanced", "expert"):
                matched_tier_a.append(name_raw)
        elif name in SKILLS_TIER_B:
            base = 0.6
            skill_score = base * prof_mult + endorsement_boost * 0.5 + duration_boost * 0.5
            raw += skill_score
            max_possible += 0.6 + 0.075 + 0.025
        elif name in SKILLS_TIER_C:
            base = 0.3
            skill_score = base * prof_mult
            raw += skill_score
            max_possible += 0.3

    # Normalise against a "perfect" candidate ceiling of 12 tier-A skills
    ceiling = 12 * (1.0 + 0.15 + 0.05 + 0.15)  # ~16.8
    score = min(raw / ceiling, 1.0)

    reasoning = []
    if matched_tier_a:
        n = len(matched_tier_a)
        reasoning.append(f"{n} core AI skill{'s' if n != 1 else ''} (adv/expert)")
    else:
        reasoning.append("0 core AI skills (adv/expert)")

    return score, reasoning


def _title_score(title: str) -> tuple[float, str]:
    """Return (0-1, label) for a job title string."""
    t = _normalise(title)
    if t in TITLES_PERFECT:
        return 1.0, "perfect"
    if t in TITLES_GOOD:
        return 0.65, "good"
    if t in TITLES_NEUTRAL:
        return 0.35, "neutral"
    if t in TITLES_IRRELEVANT:
        return 0.05, "irrelevant"
    # Fuzzy: check substrings
    for kw in ("engineer", "scientist", "researcher", "developer"):
        if kw in t:
            return 0.55, "partial"
    for kw in ("manager", "analyst", "consultant", "lead"):
        if kw in t:
            return 0.30, "neutral"
    return 0.30, "unknown"


def score_career(candidate: dict[str, Any]) -> tuple[float, list[str]]:
    """
    Score career history: title relevance, production ML evidence, services penalty.
    Returns (normalised_score 0-1, reasoning_fragments).
    """
    profile = candidate.get("profile", {})
    career: list[dict] = candidate.get("career_history", [])

    current_title = profile.get("current_title", "")
    reasoning: list[str] = []

    # ── 1. Current title score ────────────────────────────────────────────────
    curr_title_score, curr_label = _title_score(current_title)

    # ── 2. Best historical title (take max) ───────────────────────────────────
    best_hist_score = 0.0
    for job in career:
        ts, _ = _title_score(job.get("title", ""))
        best_hist_score = max(best_hist_score, ts)

    # Blend: current title 60%, best history 40%
    title_combined = 0.60 * curr_title_score + 0.40 * best_hist_score

    # ── 3. Production ML evidence from descriptions ────────────────────────────
    all_descriptions = " ".join(
        _normalise(job.get("description", "")) for job in career
    )
    prod_hits = sum(
        1 for kw in PROD_ML_KEYWORDS if kw in all_descriptions
    )
    prod_score = min(prod_hits / 8.0, 1.0)  # 8 hits = full score

    # ── 4. Services-only penalty ───────────────────────────────────────────────
    if career:
        companies = [_normalise(j.get("company", "")) for j in career]
        all_services = all(
            any(svc in c for svc in SERVICES_COMPANIES) for c in companies
        )
    else:
        all_services = False

    services_mult = 0.70 if all_services else 1.0

    # ── 5. Anti-trap: irrelevant current title with AI keyword stuffing ────────
    # If current title is irrelevant AND no production ML evidence → heavy penalty
    trap_mult = 1.0
    if curr_label == "irrelevant" and prod_hits < 2:
        trap_mult = 0.20  # hard penalty for keyword stuffers

    # ── 6. Combine ─────────────────────────────────────────────────────────────
    raw = (0.65 * title_combined + 0.35 * prod_score)
    score = min(raw * services_mult * trap_mult, 1.0)

    # Reasoning
    reasoning.append(f"{current_title} ({prod_hits} prod-ML signals)")
    if all_services:
        reasoning.append("services-only background")
    if trap_mult < 1.0:
        reasoning.append("keyword-stuffer detected")

    return score, reasoning


def score_experience(candidate: dict[str, Any]) -> tuple[float, list[str]]:
    """Score years of experience against JD target of 5-9 years."""
    yoe = float(candidate.get("profile", {}).get("years_of_experience", 0))

    if yoe < 2:
        score = 0.20
    elif yoe < 4:
        score = 0.50
    elif yoe < 6:
        score = 0.80
    elif yoe <= 10:
        score = 1.00
    elif yoe <= 15:
        score = 0.85  # slightly over-senior but still good
    else:
        score = 0.65  # very senior, may be over-qualified

    return score, [f"{yoe:.1f} yrs exp"]


def score_education(candidate: dict[str, Any]) -> tuple[float, list[str]]:
    """Score education tier and field relevance."""
    education: list[dict] = candidate.get("education", [])
    if not education:
        return 0.40, ["no education listed"]

    tier_scores = {
        "tier_1": 1.00,
        "tier_2": 0.80,
        "tier_3": 0.60,
        "tier_4": 0.40,
        "unknown": 0.50,
    }

    best_score = 0.0
    best_degree = ""
    for edu in education:
        tier = _normalise(edu.get("tier", "unknown"))
        field = _normalise(edu.get("field_of_study", ""))
        degree = edu.get("degree", "")
        base = tier_scores.get(tier, 0.50)

        # Field bonus
        field_bonus = 0.0
        if any(f in field for f in EDU_FIELD_AI):
            field_bonus = 0.10

        # Degree level bonus
        degree_lower = _normalise(degree)
        degree_bonus = 0.0
        if any(d in degree_lower for d in ["ph.d", "phd", "m.tech", "m.e.", "m.sc", "ms"]):
            degree_bonus = 0.05

        total = min(base + field_bonus + degree_bonus, 1.0)
        if total > best_score:
            best_score = total
            best_degree = f"{degree}, {edu.get('field_of_study', '')}"

    return best_score, [best_degree] if best_degree else []


def score_behavioral(candidate: dict[str, Any]) -> tuple[float, list[str]]:
    """
    Compute a behavioral multiplier (0.3–1.2) from Redrob signals.
    High availability and engagement → multiplier > 1.
    Inactive / unresponsive → multiplier < 1.
    """
    sig = candidate.get("redrob_signals", {})
    reasoning: list[str] = []

    base = 0.0  # additive contributions

    # Open to work
    if sig.get("open_to_work_flag", False):
        base += 0.15
        reasoning.append("open to work")

    # Last active
    days_inactive = _days_since(sig.get("last_active_date", "2000-01-01"))
    if days_inactive <= 30:
        base += 0.15
    elif days_inactive <= 90:
        base += 0.08
    elif days_inactive <= 180:
        base += 0.0
    else:
        base -= 0.20
        reasoning.append(f"inactive {days_inactive}d")

    # Recruiter response rate (very important signal)
    rrr = float(sig.get("recruiter_response_rate", 0.0))
    # 0.0 → penalty, 1.0 → bonus
    rrr_contrib = (rrr - 0.3) * 0.4  # centred around 0.3, range roughly -0.12 to +0.28
    base += rrr_contrib
    reasoning.append(f"response rate {rrr:.2f}")

    # Notice period
    notice = int(sig.get("notice_period_days", 60))
    if notice <= 30:
        base += 0.10
    elif notice <= 60:
        base += 0.00
    elif notice <= 90:
        base -= 0.03
    else:
        base -= 0.07

    # Interview completion rate
    icr = float(sig.get("interview_completion_rate", 0.5))
    base += (icr - 0.5) * 0.20  # range -0.10 to +0.10

    # GitHub activity score
    ghas = float(sig.get("github_activity_score", -1))
    if ghas >= 70:
        base += 0.12
        reasoning.append("high GitHub activity")
    elif ghas >= 40:
        base += 0.06
    elif ghas == -1:
        base -= 0.03  # no GitHub at all — slight negative for AI role

    # Profile completeness
    pcs = float(sig.get("profile_completeness_score", 50))
    base += (pcs / 100.0) * 0.08  # max +0.08

    # Verifications
    if sig.get("verified_email", False):
        base += 0.04
    if sig.get("verified_phone", False):
        base += 0.04

    # Relocation
    if sig.get("willing_to_relocate", False):
        base += 0.04

    # Offer acceptance rate (if known)
    oar = float(sig.get("offer_acceptance_rate", -1))
    if oar >= 0 and oar >= 0.6:
        base += 0.04
    elif oar >= 0 and oar < 0.3:
        base -= 0.04

    # Saved by recruiters (validation signal)
    saved = int(sig.get("saved_by_recruiters_30d", 0))
    if saved >= 5:
        base += 0.05

    # Clamp multiplier to [0.3, 1.3]
    multiplier = max(0.30, min(1.30, 1.0 + base))
    return multiplier, reasoning


# ─────────────────────────────────────────────────────────────────────────────
# FINAL SCORER
# ─────────────────────────────────────────────────────────────────────────────

WEIGHTS = {
    "skills":   0.35,
    "career":   0.30,
    "exp":      0.15,
    "edu":      0.05,
    "behavior": 0.15,  # behavioral applied as multiplier, but also additive here
}


def score_candidate(candidate: dict[str, Any]) -> tuple[float, str]:
    """
    Score a single candidate against the Senior AI Engineer JD.
    Returns (final_score 0-1, reasoning_string).
    """
    skill_score, skill_rsn    = score_skills(candidate)
    career_score, career_rsn  = score_career(candidate)
    exp_score, exp_rsn        = score_experience(candidate)
    edu_score, edu_rsn        = score_education(candidate)
    beh_mult, beh_rsn         = score_behavioral(candidate)

    # Base composite score
    raw = (
        WEIGHTS["skills"]  * skill_score +
        WEIGHTS["career"]  * career_score +
        WEIGHTS["exp"]     * exp_score +
        WEIGHTS["edu"]     * edu_score
    )

    # Apply behavioral multiplier (captures availability/engagement)
    final = min(raw * beh_mult, 1.0)
    final = max(final, 0.0)
    # Round to 4 decimal places
    final = round(final, 4)

    # Build reasoning string (≤ 120 chars for CSV)
    profile = candidate.get("profile", {})
    yoe = profile.get("years_of_experience", 0)
    title = profile.get("current_title", "Unknown")

    parts: list[str] = []
    parts.append(f"{title} with {yoe:.1f} yrs")
    parts += skill_rsn
    parts.append(f"response rate {candidate.get('redrob_signals', {}).get('recruiter_response_rate', 0):.2f}")

    reasoning = "; ".join(parts)[:250]
    return final, reasoning


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Rank candidates for the Senior AI Engineer role at Redrob."
    )
    p.add_argument(
        "--candidates",
        default="./candidates.jsonl",
        help="Path to candidates.jsonl (default: ./candidates.jsonl)",
    )
    p.add_argument(
        "--out",
        default="./submission.csv",
        help="Output CSV path (default: ./submission.csv)",
    )
    p.add_argument(
        "--top-n",
        type=int,
        default=100,
        help="Only output top-N candidates (default: 100, as required by submission spec)",
    )
    p.add_argument(
        "--verbose",
        action="store_true",
        help="Print progress every 10,000 candidates",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()

    print(f"[rank.py] Reading candidates from: {args.candidates}", flush=True)

    results: list[tuple[float, str, str]] = []  # (score, candidate_id, reasoning)
    n_processed = 0

    with open(args.candidates, "r", encoding="utf-8") as f:
        raw = f.read(1).strip()
        f.seek(0)
        if raw == "[":
            # JSON array format (e.g. sample_candidates.json)
            candidates_iter = iter(json.load(f))
        else:
            # JSONL format (one JSON object per line)
            def _jsonl_iter(fh):
                for line in fh:
                    line = line.strip()
                    if line:
                        try:
                            yield json.loads(line)
                        except json.JSONDecodeError:
                            pass
            candidates_iter = _jsonl_iter(f)

        for candidate in candidates_iter:
            cid = candidate.get("candidate_id", f"UNKNOWN_{n_processed}")
            score, reasoning = score_candidate(candidate)
            results.append((score, cid, reasoning))

            n_processed += 1
            if args.verbose and n_processed % 10_000 == 0:
                print(f"  ... processed {n_processed:,} candidates", flush=True)

    print(f"[rank.py] Scored {n_processed:,} candidates. Sorting ...", flush=True)

    # Sort descending by score; tie-break by candidate_id ASCENDING (validator rule)
    results.sort(key=lambda x: (-x[0], x[1]))

    # Trim to top-N (default 100 as required by submission spec)
    if args.top_n > 0:
        results = results[: args.top_n]

    # Validate score is non-increasing (should always be true after sort)
    for i in range(len(results) - 1):
        assert results[i][0] >= results[i + 1][0], f"Score not non-increasing at rank {i+2}"

    print(f"[rank.py] Writing output to: {args.out}", flush=True)

    with open(args.out, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])
        for rank, (score, cid, reasoning) in enumerate(results, start=1):
            writer.writerow([cid, rank, f"{score:.4f}", reasoning])

    print(f"[rank.py] Done. {len(results):,} rows written to {args.out}", flush=True)

    # Quick sanity check: print top-5
    print("\nTop 5 candidates:")
    for rank, (score, cid, reasoning) in enumerate(results[:5], start=1):
        print(f"  #{rank:>5}  {cid}  score={score:.4f}  {reasoning[:80]}")

    # Print bottom-5 (sanity check for trap candidates)
    print("\nBottom 5 candidates:")
    for rank, (score, cid, reasoning) in enumerate(
        results[max(0, len(results) - 5):], start=max(1, len(results) - 4)
    ):
        print(f"  #{rank:>5}  {cid}  score={score:.4f}  {reasoning[:80]}")


if __name__ == "__main__":
    main()
