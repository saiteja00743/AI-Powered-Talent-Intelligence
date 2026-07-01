"""
app.py -- Redrob Intelligent Candidate Discovery Demo
=====================================================
Gradio UI that runs the ranking engine on the sample dataset
and displays ranked candidates with scores, reasoning, and insights.

Deployed on IBM Cloud Code Engine.
"""

import gradio as gr
import json
import os
import csv
import io
from datetime import date

# ─────────────────────────────────────────────────────────────────────────────
# All files (rank.py, sample_candidates.json) live in the same directory
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ─────────────────────────────────────────────────────────────────────────────
# Import the scoring engine from rank.py (same directory)
# ─────────────────────────────────────────────────────────────────────────────
try:
    from rank import (
        score_candidate, score_skills, score_career,
        score_experience, score_education, score_behavioral,
        REFERENCE_DATE,
    )
    RANKER_AVAILABLE = True
    IMPORT_ERR = ""
except ImportError as e:
    RANKER_AVAILABLE = False
    IMPORT_ERR = str(e)

# ─────────────────────────────────────────────────────────────────────────────
# Candidate data path — sample_candidates.json bundled in same directory
# ─────────────────────────────────────────────────────────────────────────────
CANDIDATES_PATH = os.path.join(BASE_DIR, "sample_candidates.json")

# ─────────────────────────────────────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────────────────────────────────────
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --bg:      #08090e;
    --bg2:     #0f1117;
    --card:    rgba(255,255,255,0.03);
    --border:  rgba(255,255,255,0.07);
    --accent:  #6366f1;
    --accent2: #8b5cf6;
    --green:   #10b981;
    --orange:  #f59e0b;
    --red:     #ef4444;
    --txt:     #f1f5f9;
    --txt2:    #94a3b8;
    --muted:   #475569;
    --glow:    rgba(99,102,241,0.12);
    --glowb:   rgba(99,102,241,0.28);
}

*, *::before, *::after { box-sizing: border-box; }

body, .gradio-container {
    background: var(--bg) !important;
    font-family: 'Inter', sans-serif !important;
    color: var(--txt) !important;
}

/* ── Hero ── */
.hero {
    text-align: center;
    padding: 52px 20px 28px;
    position: relative;
}
.hero::before {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(ellipse 70% 50% at 50% 0%, var(--glowb), transparent);
    pointer-events: none;
}
.badge {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(99,102,241,0.10);
    border: 1px solid rgba(99,102,241,0.28);
    border-radius: 100px;
    padding: 5px 14px;
    font-size: 11px; font-weight: 700;
    color: var(--accent);
    letter-spacing: 0.08em; text-transform: uppercase;
    margin-bottom: 18px;
}
.hero-title {
    font-size: clamp(2.2rem, 4.5vw, 3.6rem);
    font-weight: 800;
    background: linear-gradient(135deg, #fff 0%, #818cf8 50%, #a78bfa 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0 0 12px;
    letter-spacing: -0.025em;
    line-height: 1.1;
}
.hero-sub {
    font-size: 1rem; color: var(--txt2);
    max-width: 520px; margin: 0 auto; line-height: 1.6;
}

/* ── JD Card ── */
.jd-card {
    background: rgba(99,102,241,0.06);
    border: 1px solid rgba(99,102,241,0.20);
    border-radius: 16px;
    padding: 20px 24px;
    margin-bottom: 8px;
}
.jd-title {
    font-size: 12px; font-weight: 700; letter-spacing: 0.08em;
    text-transform: uppercase; color: var(--accent);
    margin-bottom: 6px;
}
.jd-role {
    font-size: 18px; font-weight: 700; color: var(--txt);
}
.jd-meta {
    font-size: 12px; color: var(--txt2); margin-top: 4px;
}

/* ── Form card ── */
.form-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 24px 28px;
    margin-bottom: 8px;
}
.form-title {
    font-size: 11px; font-weight: 700; letter-spacing: 0.10em;
    text-transform: uppercase; color: var(--accent);
    margin-bottom: 16px;
    display: flex; align-items: center; gap: 8px;
}
.form-title::after {
    content: ''; flex: 1; height: 1px; background: var(--border);
}

/* ── Gradio overrides ── */
.gradio-container label > span {
    font-size: 12px !important; font-weight: 600 !important; color: var(--txt2) !important;
}
textarea, input[type="text"], select {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--txt) !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    padding: 10px 14px !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
textarea:focus, input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px var(--glow) !important;
    outline: none !important;
}

/* ── Buttons ── */
#rank-btn {
    background: linear-gradient(135deg, var(--accent), var(--accent2)) !important;
    color: #fff !important; border: none !important;
    border-radius: 10px !important; font-weight: 700 !important;
    font-size: 15px !important;
    box-shadow: 0 4px 18px rgba(99,102,241,0.35) !important;
    transition: opacity 0.2s, transform 0.2s !important;
}
#rank-btn:hover:not(:disabled) { transform: translateY(-2px) !important; opacity: 0.92 !important; }
#rank-btn:disabled { opacity: 0.45 !important; }
#clear-btn {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid var(--border) !important;
    color: var(--txt2) !important; border-radius: 10px !important;
    font-weight: 600 !important; transition: border-color 0.2s !important;
}

/* ── Stats row ── */
.stats-row {
    display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 20px;
}
.stat-pill {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px; padding: 12px 20px;
    display: flex; flex-direction: column; align-items: center;
    flex: 1; min-width: 100px;
}
.stat-val {
    font-size: 22px; font-weight: 800; color: var(--txt);
}
.stat-lbl {
    font-size: 10px; font-weight: 600; letter-spacing: 0.06em;
    text-transform: uppercase; color: var(--muted); margin-top: 2px;
}

/* ── Candidate card ── */
.cand-card {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 20px 22px;
    margin-bottom: 10px;
    transition: border-color 0.2s, box-shadow 0.2s;
    position: relative;
    overflow: hidden;
}
.cand-card:hover {
    border-color: rgba(99,102,241,0.35);
    box-shadow: 0 4px 24px rgba(99,102,241,0.10);
}
.cand-card::before {
    content: '';
    position: absolute; left: 0; top: 0; bottom: 0; width: 4px;
    border-radius: 4px 0 0 4px;
}
.cand-card.tier-s::before { background: var(--green); }
.cand-card.tier-a::before { background: var(--accent); }
.cand-card.tier-b::before { background: var(--orange); }
.cand-card.tier-c::before { background: var(--muted); }

.cand-header {
    display: flex; align-items: flex-start;
    justify-content: space-between; gap: 12px;
    margin-bottom: 10px;
}
.cand-rank {
    font-size: 24px; font-weight: 800; color: var(--muted);
    min-width: 48px; text-align: center;
    line-height: 1;
}
.cand-info { flex: 1; }
.cand-name { font-size: 16px; font-weight: 700; color: var(--txt); }
.cand-title-loc {
    font-size: 13px; color: var(--txt2); margin-top: 2px;
}
.cand-score-block { text-align: right; }
.score-badge {
    display: inline-block;
    background: rgba(99,102,241,0.14);
    border: 1px solid rgba(99,102,241,0.25);
    border-radius: 8px; padding: 6px 14px;
    font-size: 20px; font-weight: 800; color: #a5b4fc;
    font-family: 'JetBrains Mono', monospace;
}
.score-badge.green { background: rgba(16,185,129,0.14); border-color: rgba(16,185,129,0.3); color: #6ee7b7; }
.score-badge.orange { background: rgba(245,158,11,0.14); border-color: rgba(245,158,11,0.3); color: #fbbf24; }
.score-badge.red { background: rgba(239,68,68,0.12); border-color: rgba(239,68,68,0.25); color: #fca5a5; }

.cand-bars { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px; }
.bar-item { display: flex; flex-direction: column; gap: 3px; flex: 1; min-width: 80px; }
.bar-label { font-size: 9px; font-weight: 700; letter-spacing: 0.06em;
             text-transform: uppercase; color: var(--muted); }
.bar-track {
    height: 5px; border-radius: 4px;
    background: rgba(255,255,255,0.07); overflow: hidden;
}
.bar-fill { height: 100%; border-radius: 4px; transition: width 0.6s ease; }
.bar-fill.green { background: var(--green); }
.bar-fill.blue  { background: var(--accent); }
.bar-fill.orange { background: var(--orange); }
.bar-fill.purple { background: #a78bfa; }

.cand-reasoning {
    font-size: 12px; color: var(--txt2);
    font-family: 'JetBrains Mono', monospace;
    background: rgba(0,0,0,0.25); border-radius: 8px;
    padding: 8px 12px; margin-top: 10px;
    line-height: 1.5; word-break: break-word;
}

.cand-tags { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 8px; }
.tag {
    display: inline-block;
    background: rgba(99,102,241,0.10);
    border: 1px solid rgba(99,102,241,0.20);
    border-radius: 6px; padding: 3px 10px;
    font-size: 11px; font-weight: 500; color: var(--txt2);
}
.tag.warn {
    background: rgba(239,68,68,0.10);
    border-color: rgba(239,68,68,0.22);
    color: #fca5a5;
}
.tag.good {
    background: rgba(16,185,129,0.10);
    border-color: rgba(16,185,129,0.22);
    color: #6ee7b7;
}

/* ── Tabs ── */
.tabs-wrap button[role="tab"] {
    font-size: 13px !important; font-weight: 600 !important;
    color: var(--muted) !important; border: none !important;
    border-bottom: 2px solid transparent !important;
    background: transparent !important; border-radius: 0 !important;
    padding: 10px 18px !important; transition: color 0.2s, border-color 0.2s !important;
}
.tabs-wrap button[role="tab"][aria-selected="true"] {
    color: var(--accent) !important;
    border-bottom-color: var(--accent) !important;
}

/* ── Output area ── */
.output-html {
    background: var(--bg2); border: 1px solid var(--border);
    border-radius: 16px; padding: 20px; min-height: 200px;
}

/* ── Footer ── */
.footer {
    text-align: center; padding: 28px 20px;
    color: var(--muted); font-size: 12px;
    border-top: 1px solid var(--border); margin-top: 32px;
}

/* Hide Gradio chrome */
footer.svelte-1rjryqp, .built-with { display: none !important; }
"""

# ─────────────────────────────────────────────────────────────────────────────
# Candidate data loader
# ─────────────────────────────────────────────────────────────────────────────
_CANDIDATES_CACHE: list[dict] | None = None


def load_candidates(path: str = CANDIDATES_PATH) -> list[dict]:
    global _CANDIDATES_CACHE
    if _CANDIDATES_CACHE is not None:
        return _CANDIDATES_CACHE
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        first = f.read(1)
        f.seek(0)
        if first == "[":
            data = json.load(f)
        else:
            data = [json.loads(line) for line in f if line.strip()]
    _CANDIDATES_CACHE = data
    return data


# ─────────────────────────────────────────────────────────────────────────────
# Score all candidates and return ranked list
# ─────────────────────────────────────────────────────────────────────────────

def run_ranking(top_n: int = 20) -> list[dict]:
    """Score all loaded candidates and return top_n sorted by score."""
    candidates = load_candidates()
    if not candidates or not RANKER_AVAILABLE:
        return []

    scored = []
    for c in candidates:
        try:
            skill_s, _ = score_skills(c)
            career_s, _ = score_career(c)
            exp_s, _ = score_experience(c)
            edu_s, _ = score_education(c)
            beh_m, _ = score_behavioral(c)
            final, reasoning = score_candidate(c)
            scored.append({
                "candidate": c,
                "score": final,
                "skill_score": skill_s,
                "career_score": career_s,
                "exp_score": exp_s,
                "edu_score": edu_s,
                "beh_mult": beh_m,
                "reasoning": reasoning,
            })
        except Exception:
            pass

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_n]


# ─────────────────────────────────────────────────────────────────────────────
# HTML rendering helpers
# ─────────────────────────────────────────────────────────────────────────────

def _score_class(s: float) -> str:
    if s >= 0.60: return "green"
    if s >= 0.40: return "orange"
    return "red"


def _tier_class(s: float) -> str:
    if s >= 0.60: return "tier-s"
    if s >= 0.40: return "tier-a"
    if s >= 0.20: return "tier-b"
    return "tier-c"


def _bar_html(label: str, value: float, color: str = "blue") -> str:
    pct = min(100, round(value * 100))
    return f"""
    <div class="bar-item">
        <span class="bar-label">{label}</span>
        <div class="bar-track">
            <div class="bar-fill {color}" style="width:{pct}%"></div>
        </div>
    </div>"""


def _skills_tags(candidate: dict) -> str:
    """Return skill tags HTML for top 7 skills."""
    skills = candidate.get("skills", [])
    order = {"expert": 0, "advanced": 1, "intermediate": 2, "beginner": 3}
    skills_sorted = sorted(skills, key=lambda s: order.get(s.get("proficiency", "beginner"), 9))
    html = ""
    for sk in skills_sorted[:7]:
        name = sk.get("name", "")
        prof = sk.get("proficiency", "")
        is_good = prof in ("expert", "advanced")
        cls = "good" if is_good else ""
        html += f'<span class="tag {cls}">{name}</span>'
    return html


def render_candidate_card(rank: int, result: dict) -> str:
    c = result["candidate"]
    profile = c.get("profile", {})
    sig = c.get("redrob_signals", {})

    name = profile.get("anonymized_name", "Candidate")
    title = profile.get("current_title", "")
    company = profile.get("current_company", "")
    loc = profile.get("location", "")
    country = profile.get("country", "")
    yoe = profile.get("years_of_experience", 0)
    cid = c.get("candidate_id", "")

    score = result["score"]
    sc = _score_class(score)
    tc = _tier_class(score)

    rrr = sig.get("recruiter_response_rate", 0)
    open_flag = sig.get("open_to_work_flag", False)
    notice = sig.get("notice_period_days", 60)

    tags_html = _skills_tags(c)

    open_badge = '<span class="tag good">Open to Work</span>' if open_flag else ""
    notice_badge = f'<span class="tag {"good" if notice <= 30 else ""}">Notice: {notice}d</span>'

    bars = (
        _bar_html("Skills Match", result["skill_score"], "green") +
        _bar_html("Career Fit", result["career_score"], "blue") +
        _bar_html("Experience", result["exp_score"], "purple") +
        _bar_html("Behavioral", min(result["beh_mult"] - 0.3, 1.0) / 1.0, "orange")
    )

    return f"""
<div class="cand-card {tc}">
  <div class="cand-header">
    <div class="cand-rank">#{rank}</div>
    <div class="cand-info">
      <div class="cand-name">{name}</div>
      <div class="cand-title-loc">
        <strong>{title}</strong> @ {company} &middot; {loc}, {country} &middot; {yoe:.1f} yrs
      </div>
      <div style="font-size:11px;color:var(--muted);margin-top:2px;">{cid} &nbsp;&middot;&nbsp; Response rate: {rrr:.0%}</div>
    </div>
    <div class="cand-score-block">
      <div class="score-badge {sc}">{score:.3f}</div>
    </div>
  </div>
  <div class="cand-bars">{bars}</div>
  <div class="cand-tags">{open_badge}{notice_badge}{tags_html}</div>
  <div class="cand-reasoning">{result['reasoning']}</div>
</div>"""


def render_stats(results: list[dict]) -> str:
    if not results:
        return ""
    total = len(results)
    avg_score = sum(r["score"] for r in results) / total
    above_06 = sum(1 for r in results if r["score"] >= 0.60)
    above_04 = sum(1 for r in results if r["score"] >= 0.40)
    all_candidates = load_candidates()
    total_cands = len(all_candidates) if all_candidates else 0

    return f"""
<div class="stats-row">
  <div class="stat-pill">
    <span class="stat-val">{total_cands:,}</span>
    <span class="stat-lbl">Total Pool</span>
  </div>
  <div class="stat-pill">
    <span class="stat-val">{above_06}</span>
    <span class="stat-lbl">Strong Match (&gt;0.6)</span>
  </div>
  <div class="stat-pill">
    <span class="stat-val">{above_04}</span>
    <span class="stat-lbl">Good Match (&gt;0.4)</span>
  </div>
  <div class="stat-pill">
    <span class="stat-val">{avg_score:.3f}</span>
    <span class="stat-lbl">Top-{total} Avg Score</span>
  </div>
</div>"""


# ─────────────────────────────────────────────────────────────────────────────
# Main ranking function called by Gradio
# ─────────────────────────────────────────────────────────────────────────────

def rank_candidates(top_n: int, sort_by_active: bool, min_yoe: float, max_yoe: float):
    """Called by Gradio. Returns HTML output and CSV download data."""
    if not RANKER_AVAILABLE:
        return f"<p style='color:red'>Ranker not available: {IMPORT_ERR}</p>", None

    all_results = run_ranking(top_n=100)

    # Apply filters
    filtered = []
    for r in all_results:
        yoe = r["candidate"].get("profile", {}).get("years_of_experience", 0)
        if yoe < min_yoe or yoe > max_yoe:
            continue
        filtered.append(r)

    # Optional: sort by activity (behavioral mult) instead of pure score
    if sort_by_active:
        filtered.sort(key=lambda x: x["score"] * x["beh_mult"], reverse=True)

    filtered = filtered[:top_n]

    if not filtered:
        return "<p style='color:var(--txt2)'>No candidates match the current filters.</p>", None

    stats_html = render_stats(filtered)
    cards_html = "".join(
        render_candidate_card(rank, r)
        for rank, r in enumerate(filtered, 1)
    )

    html_out = f"""
<div class="output-html">
  {stats_html}
  {cards_html}
</div>"""

    # Build CSV for download
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["candidate_id", "rank", "score", "reasoning"])
    for rank, r in enumerate(filtered, 1):
        cid = r["candidate"].get("candidate_id", "")
        writer.writerow([cid, rank, f"{r['score']:.4f}", r["reasoning"]])
    csv_data = buf.getvalue()

    return html_out, csv_data


def clear_ui():
    return (
        "<div class='output-html'><p style='color:var(--muted);text-align:center;padding:40px 0;'>"
        "Click <strong>Rank Candidates</strong> to discover top candidates for the Senior AI Engineer role."
        "</p></div>",
        None
    )


# ─────────────────────────────────────────────────────────────────────────────
# Static HTML sections
# ─────────────────────────────────────────────────────────────────────────────

HERO_HTML = """
<div class="hero">
  <div class="badge">AI-Powered Talent Intelligence</div>
  <h1 class="hero-title">Intelligent Candidate Discovery</h1>
  <p class="hero-sub">
    Multi-signal ranking engine combining skills taxonomy, career trajectory analysis,
    behavioral signals, and anti-keyword-stuffing logic.
  </p>
</div>
"""

JD_HTML = """
<div class="jd-card">
  <div class="jd-title">Active Job Description</div>
  <div class="jd-role">Senior AI Engineer &mdash; Founding Team</div>
  <div class="jd-meta">
    Redrob AI &nbsp;&middot;&nbsp; Pune / Noida, India &nbsp;&middot;&nbsp;
    5&ndash;9 years &nbsp;&middot;&nbsp; Full-time
  </div>
  <div style="margin-top:10px;font-size:12px;color:var(--txt2);line-height:1.7;">
    <strong style="color:var(--txt)">Must-have:</strong>
    Production embeddings/retrieval systems, vector DB ops (FAISS/Pinecone/Milvus/Qdrant),
    strong Python, eval framework design (NDCG/MRR/MAP), NLP/IR background.
    <br>
    <strong style="color:var(--txt)">Anti-traps:</strong>
    Keyword-stuffing (AI skills on Marketing Manager profile),
    pure-services-only background, inactive for 6+ months.
  </div>
</div>
"""

# ─────────────────────────────────────────────────────────────────────────────
# Gradio UI
# ─────────────────────────────────────────────────────────────────────────────

with gr.Blocks(
    title="Redrob Candidate Discovery - India.Runs Challenge",
    css=CSS,
    theme=gr.themes.Base(
        primary_hue=gr.themes.colors.indigo,
        neutral_hue=gr.themes.colors.slate,
        font=gr.themes.GoogleFont("Inter"),
    ),
) as demo:

    gr.HTML(HERO_HTML)
    gr.HTML(JD_HTML)

    with gr.Row():
        # ── Left: Controls ────────────────────────────────────────────────────
        with gr.Column(scale=3, min_width=260):
            gr.HTML('<div class="form-card"><div class="form-title">Ranking Controls</div>')

            top_n_slider = gr.Slider(
                minimum=5, maximum=50, value=20, step=5,
                label="Show Top N Candidates",
            )
            min_yoe_slider = gr.Slider(
                minimum=0, maximum=20, value=3, step=0.5,
                label="Min Years of Experience",
            )
            max_yoe_slider = gr.Slider(
                minimum=0, maximum=25, value=12, step=0.5,
                label="Max Years of Experience",
            )
            sort_by_active = gr.Checkbox(
                label="Boost candidates with high availability signals",
                value=False,
            )

            gr.HTML('<div style="height:12px"></div>')
            with gr.Row():
                clear_btn = gr.Button("Clear", elem_id="clear-btn", scale=1)
                rank_btn  = gr.Button("Rank Candidates", elem_id="rank-btn", scale=3, variant="primary")

            gr.HTML("</div>")  # close form-card

            # Scoring breakdown card
            gr.HTML("""
<div class="form-card" style="margin-top:8px;">
  <div class="form-title">Scoring Weights</div>
  <div style="font-size:12px;color:var(--txt2);line-height:2.0;">
    <span style="color:var(--green)">&#9632;</span> <strong>Core AI Skills</strong> &nbsp; 35%<br>
    <span style="color:var(--accent)">&#9632;</span> <strong>Career Fit</strong> &nbsp; 30%<br>
    <span style="color:#a78bfa">&#9632;</span> <strong>Experience Years</strong> &nbsp; 15%<br>
    <span style="color:var(--orange)">&#9632;</span> <strong>Behavioral Signals</strong> &nbsp; 15%<br>
    <span style="color:var(--muted)">&#9632;</span> <strong>Education</strong> &nbsp; 5%<br>
  </div>
  <div style="margin-top:12px;font-size:11px;color:var(--muted);line-height:1.6;">
    Behavioral signals applied as a <em>multiplier</em> (0.3x&ndash;1.3x)
    based on last-active date, recruiter response rate, interview completion, GitHub activity, and more.
  </div>
</div>
""")

        # ── Right: Results ────────────────────────────────────────────────────
        with gr.Column(scale=7, min_width=400):
            results_html = gr.HTML(
                value="""
<div class='output-html'>
  <p style='color:var(--muted);text-align:center;padding:60px 0;font-size:14px;'>
    Click <strong>Rank Candidates</strong> to discover top candidates for the Senior AI Engineer role.
  </p>
</div>""",
                label="",
            )
            csv_output = gr.Textbox(
                visible=False,
                label="CSV Data",
                elem_id="csv-data",
            )

    # ── Footer ────────────────────────────────────────────────────────────────
    gr.HTML("""
<div class="footer">
  Built for <strong>Redrob India.Runs Data &amp; AI Challenge</strong> &middot;
  5-component scoring engine &middot; 100K candidate dataset &middot;
  Anti-keyword-stuffing logic &middot; Deployed on IBM Cloud
</div>
""")

    # ── Wire up ───────────────────────────────────────────────────────────────
    rank_btn.click(
        fn=rank_candidates,
        inputs=[top_n_slider, sort_by_active, min_yoe_slider, max_yoe_slider],
        outputs=[results_html, csv_output],
    )
    clear_btn.click(fn=clear_ui, inputs=[], outputs=[results_html, csv_output])


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    demo.launch(
        server_name="0.0.0.0",
        server_port=port,
        share=False,
    )
