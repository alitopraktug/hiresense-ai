"""HireSense AI - Streamlit user interface.

Run:
    streamlit run main.py
"""

from __future__ import annotations

import html
import textwrap
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from analyzer import (
    analyze_resume_for_job,
    analyze_standalone_resume,
    load_embedding_model,
)
from report_generator import (
    generate_csv_report,
    generate_json_report,
    generate_text_report,
)
from resume_parser import extract_text_from_uploaded_file, normalize_text


st.set_page_config(
    page_title="HireSense AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
:root {
    --bg: #07101d;
    --border: rgba(151, 170, 204, .16);
    --text: #f4f7fb;
    --muted: #93a4bd;
    --primary: #7c8cff;
    --secondary: #3fc7e8;
    --success: #51d88a;
    --warning: #f6c85f;
}
.stApp {
    background:
        radial-gradient(circle at 88% 4%, rgba(88, 101, 242, .18), transparent 28rem),
        radial-gradient(circle at 8% 92%, rgba(29, 181, 214, .10), transparent 30rem),
        linear-gradient(180deg, #081221 0%, var(--bg) 100%);
}
.block-container {
    max-width: 1320px;
    padding-top: 1.6rem;
    padding-bottom: 3.5rem;
}
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
section[data-testid="stSidebar"] {
    border-right: 1px solid var(--border);
    background: linear-gradient(180deg, rgba(9, 20, 35, .99), rgba(7, 15, 27, .99));
}
.brand { padding: .35rem 0 .9rem; }
.brand-mark {
    display: grid;
    place-items: center;
    width: 44px;
    height: 44px;
    margin-bottom: .8rem;
    border: 1px solid rgba(124, 140, 255, .34);
    border-radius: 14px;
    background: linear-gradient(135deg, rgba(124, 140, 255, .24), rgba(63, 199, 232, .12));
    color: #e8ecff;
    font-weight: 800;
    letter-spacing: -.04em;
}
.brand-title {
    color: var(--text);
    font-size: 1.35rem;
    font-weight: 800;
    letter-spacing: -.035em;
}
.brand-subtitle {
    margin-top: .25rem;
    color: var(--muted);
    font-size: .83rem;
    line-height: 1.5;
}
.engine-status {
    margin-top: .85rem;
    padding: .68rem .78rem;
    border: 1px solid rgba(81, 216, 138, .18);
    border-radius: 12px;
    background: rgba(81, 216, 138, .06);
    color: #bceecf;
    font-size: .78rem;
}
.engine-dot {
    display: inline-block;
    width: 7px;
    height: 7px;
    margin-right: .45rem;
    border-radius: 50%;
    background: var(--success);
    box-shadow: 0 0 12px rgba(81, 216, 138, .75);
}
.hero {
    position: relative;
    overflow: hidden;
    padding: 2.15rem 2.3rem;
    margin-bottom: 1.25rem;
    border: 1px solid var(--border);
    border-radius: 24px;
    background: linear-gradient(135deg, rgba(14, 28, 48, .96), rgba(25, 39, 68, .88));
    box-shadow: 0 24px 64px rgba(0, 0, 0, .26);
}
.hero::after {
    content: "";
    position: absolute;
    width: 330px;
    height: 330px;
    right: -110px;
    top: -170px;
    border-radius: 50%;
    background: rgba(112, 98, 255, .24);
    filter: blur(10px);
}
.hero-kicker, .hero h1, .hero p, .hero-tags {
    position: relative;
    z-index: 1;
}
.hero-kicker {
    display: inline-block;
    padding: .34rem .7rem;
    border: 1px solid rgba(124, 140, 255, .34);
    border-radius: 999px;
    background: rgba(124, 140, 255, .09);
    color: #cbd3ff;
    font-size: .72rem;
    font-weight: 750;
    letter-spacing: .10em;
    text-transform: uppercase;
}
.hero h1 {
    margin: .9rem 0 0;
    color: var(--text);
    font-size: 2.65rem;
    font-weight: 820;
    letter-spacing: -.055em;
    line-height: 1.05;
}
.hero p {
    max-width: 760px;
    margin: .8rem 0 0;
    color: #aebbd0;
    font-size: 1rem;
    line-height: 1.68;
}
.hero-tags { margin-top: 1.15rem; }
.hero-tag, .chip {
    display: inline-block;
    margin: .18rem .18rem .18rem 0;
    padding: .36rem .68rem;
    border-radius: 999px;
    font-size: .79rem;
}
.hero-tag {
    border: 1px solid rgba(255, 255, 255, .09);
    background: rgba(255, 255, 255, .045);
    color: #c7d0df;
}
.score-card {
    min-height: 126px;
    padding: 1.05rem;
    border: 1px solid var(--border);
    border-radius: 17px;
    background: linear-gradient(145deg, rgba(21, 39, 65, .72), rgba(11, 24, 42, .82));
    box-shadow: 0 14px 32px rgba(0, 0, 0, .15);
}
.score-line {
    width: 34px;
    height: 3px;
    margin-bottom: 1rem;
    border-radius: 999px;
    background: linear-gradient(90deg, var(--primary), var(--secondary));
}
.score-value {
    overflow-wrap: anywhere;
    color: var(--text);
    font-size: 1.62rem;
    font-weight: 780;
    letter-spacing: -.035em;
    line-height: 1.16;
}
.score-label {
    margin-top: .48rem;
    color: var(--muted);
    font-size: .70rem;
    font-weight: 700;
    letter-spacing: .08em;
    text-transform: uppercase;
}
.chip { border: 1px solid rgba(151, 170, 204, .18); }
.chip-good {
    border-color: rgba(81, 216, 138, .26);
    background: rgba(81, 216, 138, .08);
    color: #bceecf;
}
.chip-warning {
    border-color: rgba(246, 200, 95, .28);
    background: rgba(246, 200, 95, .08);
    color: #f9df9d;
}
.chip-neutral {
    border-color: rgba(124, 140, 255, .27);
    background: rgba(124, 140, 255, .08);
    color: #cbd3ff;
}
.feedback-card {
    margin-bottom: .62rem;
    padding: .82rem .95rem;
    border: 1px solid var(--border);
    border-radius: 11px;
    line-height: 1.55;
}
.feedback-good {
    border-left: 3px solid var(--success);
    background: rgba(81, 216, 138, .05);
}
.feedback-tip {
    border-left: 3px solid var(--primary);
    background: rgba(124, 140, 255, .05);
}
.privacy-note {
    margin-top: .7rem;
    padding: .78rem .9rem;
    border: 1px solid var(--border);
    border-radius: 11px;
    background: rgba(9, 20, 35, .52);
    color: var(--muted);
    font-size: .80rem;
}
div[data-testid="stRadio"] {
    margin-bottom: .9rem;
    padding: .45rem .6rem;
    border: 1px solid var(--border);
    border-radius: 14px;
    background: rgba(10, 23, 40, .60);
}
div[data-testid="stMetric"],
div[data-testid="stDataFrame"],
div[data-testid="stPlotlyChart"] {
    border: 1px solid var(--border);
    border-radius: 15px;
    overflow: hidden;
    background: rgba(10, 23, 40, .34);
}
div[data-testid="stMetric"] { padding: .9rem; }
div[data-testid="stTextArea"] textarea {
    border-color: var(--border);
    border-radius: 13px;
    background: rgba(9, 20, 35, .65);
}
div.stButton > button,
div[data-testid="stDownloadButton"] button {
    min-height: 2.95rem;
    border-radius: 12px;
    font-weight: 700;
}
button[data-baseweb="tab"] {
    padding-left: .85rem;
    padding-right: .85rem;
    font-weight: 650;
}
details {
    border-color: var(--border) !important;
    border-radius: 12px !important;
    background: rgba(10, 23, 40, .32);
}
hr { border-color: var(--border); }
@media (max-width: 760px) {
    .hero { padding: 1.55rem 1.25rem; }
    .hero h1 { font-size: 2.05rem; }
    .block-container { padding-top: .8rem; }
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


def html_block(markup: str) -> None:
    """Render HTML without Markdown turning indentation into a code block."""
    st.markdown(textwrap.dedent(markup).strip(), unsafe_allow_html=True)


@st.cache_resource(show_spinner=False)
def get_embedding_model():
    """Load the semantic model once per Streamlit process."""
    return load_embedding_model()


def read_resume_input(uploaded_file: Any, pasted_text: str) -> str:
    """Return normalized resume text from a file or text box."""
    if uploaded_file is not None:
        return normalize_text(extract_text_from_uploaded_file(uploaded_file))
    if pasted_text.strip():
        return normalize_text(pasted_text)
    raise ValueError("Upload a PDF/TXT resume or paste the resume text.")


def render_score_card(label: str, value: Any) -> None:
    html_block(
        f"""
        <div class="score-card">
            <div class="score-line"></div>
            <div class="score-value">{html.escape(str(value))}</div>
            <div class="score-label">{html.escape(label)}</div>
        </div>
        """
    )


def render_chips(
    items: list[str] | None,
    kind: str = "neutral",
    empty_message: str = "None detected.",
) -> None:
    if not items:
        st.caption(empty_message)
        return

    css_class = {
        "good": "chip-good",
        "warning": "chip-warning",
        "neutral": "chip-neutral",
    }.get(kind, "chip-neutral")

    chips = "".join(
        f'<span class="chip {css_class}">{html.escape(str(item))}</span>'
        for item in items
    )
    html_block(chips)


def render_feedback(items: list[str] | None, kind: str) -> None:
    if not items:
        st.info("No additional feedback was generated.")
        return

    css_class = "feedback-good" if kind == "good" else "feedback-tip"
    symbol = "✓" if kind == "good" else "→"

    for item in items:
        html_block(
            f"""
            <div class="feedback-card {css_class}">
                <strong>{symbol}</strong>&nbsp; {html.escape(str(item))}
            </div>
            """
        )


def plotly_base(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=24, r=44, t=58, b=28),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#b9c5d7"),
        title_font=dict(color="#f4f7fb", size=17),
    )
    return fig


def gauge_chart(score: float, title: str) -> go.Figure:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=float(score),
            number=dict(suffix="/100", font=dict(size=36, color="#f4f7fb")),
            title=dict(text=title, font=dict(size=17, color="#b9c5d7")),
            gauge=dict(
                axis=dict(range=[0, 100], tickcolor="rgba(185,197,215,.38)"),
                bar=dict(color="#7c8cff", thickness=.25),
                bgcolor="rgba(0,0,0,0)",
                borderwidth=0,
                steps=[
                    dict(range=[0, 40], color="rgba(238,90,90,.12)"),
                    dict(range=[40, 55], color="rgba(246,200,95,.12)"),
                    dict(range=[55, 70], color="rgba(235,205,83,.11)"),
                    dict(range=[70, 85], color="rgba(63,199,232,.11)"),
                    dict(range=[85, 100], color="rgba(81,216,138,.11)"),
                ],
            ),
        )
    )
    return plotly_base(fig, 285)


def horizontal_chart(scores: dict[str, float], title: str, color: str) -> go.Figure:
    labels = list(scores.keys())
    values = [float(scores[label]) for label in labels]

    order = sorted(range(len(values)), key=values.__getitem__)
    ordered_labels = [labels[index] for index in order]
    ordered_values = [values[index] for index in order]

    fig = go.Figure(
        go.Bar(
            x=ordered_values,
            y=ordered_labels,
            orientation="h",
            marker_color=color,
            text=[f"{value:.1f}%" for value in ordered_values],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
        )
    )
    fig.update_layout(
        title=title,
        xaxis=dict(
            title="Score (%)",
            range=[0, 108],
            gridcolor="rgba(151,170,204,.10)",
            zeroline=False,
        ),
        yaxis=dict(title="", gridcolor="rgba(0,0,0,0)"),
    )
    return plotly_base(fig, max(350, len(scores) * 52))


def normalized_category_scores(
    scores: dict[str, int],
    maximums: dict[str, int],
) -> dict[str, float]:
    return {
        category: round((score / maximums.get(category, 1)) * 100, 2)
        for category, score in scores.items()
    }


def section_table(sections: dict[str, bool]) -> None:
    rows = [
        {
            "Resume Section": section,
            "Status": "Detected" if detected else "Not detected",
        }
        for section, detected in sections.items()
    ]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def category_table(scores: dict[str, int], maximums: dict[str, int]) -> None:
    rows = []
    for category, score in scores.items():
        maximum = maximums.get(category, 0)
        percentage = score / maximum * 100 if maximum else 0
        rows.append(
            {
                "Category": category,
                "Score": score,
                "Maximum": maximum,
                "Performance": f"{percentage:.1f}%",
            }
        )
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def download_panel(result: dict[str, Any], prefix: str) -> None:
    st.markdown("### Download report")
    left, middle, right = st.columns(3)

    with left:
        st.download_button(
            "JSON report",
            generate_json_report(result),
            f"{prefix}.json",
            "application/json",
            use_container_width=True,
        )

    with middle:
        st.download_button(
            "Text report",
            generate_text_report(result),
            f"{prefix}.txt",
            "text/plain",
            use_container_width=True,
        )

    with right:
        st.download_button(
            "CSV report",
            generate_csv_report(result),
            f"{prefix}.csv",
            "text/csv",
            use_container_width=True,
        )

    html_block(
        """
        <div class="privacy-note">
            Exported reports do not include the full resume text, email address,
            or phone number.
        </div>
        """
    )


def resume_inputs(key_prefix: str) -> tuple[Any, str]:
    uploaded_file = st.file_uploader(
        "Upload resume",
        type=["pdf", "txt"],
        key=f"{key_prefix}_file",
        help="Text-based PDF and TXT files are supported.",
    )
    pasted_text = st.text_area(
        "Or paste resume text",
        height=220,
        key=f"{key_prefix}_text",
        placeholder="Paste the complete resume text here...",
    )
    return uploaded_file, pasted_text


def show_unexpected_error(error: Exception) -> None:
    st.error("The analysis could not be completed.")
    with st.expander("Technical detail"):
        st.code(f"{type(error).__name__}: {error}")


def render_job_results(result: dict[str, Any]) -> None:
    st.divider()
    st.subheader("Compatibility report")

    score_columns = st.columns(4)
    card_data = [
        ("Overall match", f"{result.get('overall_score', 0):.1f}/100"),
        ("Semantic similarity", f"{result.get('semantic_score', 0):.1f}%"),
        ("Skill coverage", f"{result.get('skill_coverage_score', 0):.1f}%"),
        ("Match level", result.get("match_level", "Not available")),
    ]
    for column, (label, value) in zip(score_columns, card_data):
        with column:
            render_score_card(label, value)

    overview, skills, quality, recommendations, downloads = st.tabs(
        ["Overview", "Skill gap", "CV quality", "Recommendations", "Export"]
    )

    with overview:
        left, right = st.columns([1, 1.25])
        with left:
            st.plotly_chart(
                gauge_chart(result.get("overall_score", 0), "Overall match"),
                use_container_width=True,
            )
        with right:
            components = {
                "Semantic similarity": result.get("semantic_score", 0),
                "Required skill coverage": result.get("skill_coverage_score", 0),
                "Resume structure": result.get("section_score", 0),
                "Content quality": result.get("content_quality_score", 0),
            }
            st.plotly_chart(
                horizontal_chart(components, "Score components", "#7c8cff"),
                use_container_width=True,
            )

        weights = result.get("scoring_weights", {})
        if weights:
            st.markdown("### Scoring weights")
            st.dataframe(
                pd.DataFrame(
                    [{"Component": name, "Weight": f"{weight}%"} for name, weight in weights.items()]
                ),
                use_container_width=True,
                hide_index=True,
            )

        st.info(
            "The score combines semantic similarity, required-skill coverage, "
            "resume structure, and content evidence."
        )

    with skills:
        matched_col, missing_col, additional_col = st.columns(3)

        with matched_col:
            st.markdown("### Matched")
            render_chips(result.get("matched_skills"), "good", "No direct match detected.")

        with missing_col:
            st.markdown("### Missing or unclear")
            render_chips(result.get("missing_skills"), "warning", "No missing skill detected.")

        with additional_col:
            st.markdown("### Additional resume skills")
            render_chips(
                result.get("additional_resume_skills"),
                "neutral",
                "No additional skill detected.",
            )

        category_matches = result.get("category_matches", {})
        if category_matches:
            st.plotly_chart(
                horizontal_chart(category_matches, "Coverage by category", "#3fc7e8"),
                use_container_width=True,
            )
        else:
            st.info(
                "No predefined technical category was detected in the job description. "
                "Semantic similarity was weighted more heavily."
            )

        with st.expander("Detected job-description skills"):
            render_chips(
                result.get("detected_job_skills"),
                "neutral",
                "No predefined skill detected.",
            )

    with quality:
        review = result.get("standalone_review", {})
        profile = result.get("resume_profile", {})
        scores = review.get("category_scores", {})
        maximums = review.get("category_max_scores", {})

        left, right = st.columns([1.35, 1])
        with left:
            if scores:
                st.plotly_chart(
                    horizontal_chart(
                        normalized_category_scores(scores, maximums),
                        "Standalone CV rubric",
                        "#7c8cff",
                    ),
                    use_container_width=True,
                )
        with right:
            st.metric("Standalone CV score", f"{review.get('total_score', 0)}/100")
            st.metric("Profile level", review.get("profile_level", "Not available"))
            st.metric("Detected skills", len(profile.get("skills", [])))

        if scores:
            category_table(scores, maximums)

        st.markdown("### Detected sections")
        section_table(profile.get("sections", {}))

    with recommendations:
        left, right = st.columns(2)
        with left:
            st.markdown("### Strengths")
            render_feedback(review.get("strengths"), "good")
        with right:
            st.markdown("### Priority improvements")
            render_feedback(result.get("recommendations"), "tip")

        st.warning(
            "A skill should only be added when it reflects genuine experience. "
            "The application does not recommend inventing qualifications."
        )

    with downloads:
        download_panel(result, "hiresense_job_match_report")


def render_job_mode() -> None:
    st.subheader("Resume–job compatibility")
    st.caption(
        "Compare a resume with a job description using semantic embeddings, "
        "skill-gap detection, and explainable scoring."
    )

    with st.form("job_match_form"):
        resume_col, job_col = st.columns(2)
        with resume_col:
            st.markdown("#### Resume")
            uploaded_file, pasted_text = resume_inputs("job")
        with job_col:
            st.markdown("#### Job description")
            job_text = st.text_area(
                "Paste the job description",
                height=342,
                placeholder=(
                    "Paste responsibilities, required skills, and preferred qualifications..."
                ),
            )

        submitted = st.form_submit_button(
            "Analyze compatibility",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        try:
            resume_text = read_resume_input(uploaded_file, pasted_text)

            if len(resume_text.split()) < 40:
                raise ValueError(
                    "The resume contains too little text for a reliable analysis."
                )
            if len(job_text.split()) < 25:
                raise ValueError(
                    "The job description contains too little text for a reliable analysis."
                )

            with st.spinner("Loading the semantic model and evaluating compatibility..."):
                model = get_embedding_model()
                result = analyze_resume_for_job(model, resume_text, job_text)

            st.session_state["job_result"] = result
            st.success("Compatibility analysis completed.")

        except ValueError as error:
            st.error(str(error))
        except Exception as error:
            show_unexpected_error(error)

    result = st.session_state.get("job_result")
    if result:
        render_job_results(result)


def render_standalone_results(result: dict[str, Any]) -> None:
    st.divider()
    st.subheader("Computer Engineering CV report")

    profile = result.get("resume_profile", {})
    score_columns = st.columns(4)
    card_data = [
        ("Overall CV score", f"{result.get('overall_score', 0)}/100"),
        ("Profile level", result.get("profile_level", "Not available")),
        ("Primary direction", result.get("primary_direction", "Not available")),
        ("Detected skills", len(profile.get("skills", []))),
    ]
    for column, (label, value) in zip(score_columns, card_data):
        with column:
            render_score_card(label, value)

    overview, technical, careers, recommendations, downloads = st.tabs(
        ["Score overview", "Technical profile", "Career alignment", "Recommendations", "Export"]
    )

    scores = result.get("category_scores", {})
    maximums = result.get("category_max_scores", {})

    with overview:
        left, right = st.columns([1, 1.35])
        with left:
            st.plotly_chart(
                gauge_chart(result.get("overall_score", 0), "CV score"),
                use_container_width=True,
            )
        with right:
            if scores:
                st.plotly_chart(
                    horizontal_chart(
                        normalized_category_scores(scores, maximums),
                        "Computer Engineering rubric",
                        "#7c8cff",
                    ),
                    use_container_width=True,
                )

        if scores:
            category_table(scores, maximums)

        st.markdown("### Detected CV sections")
        section_table(profile.get("sections", {}))

    with technical:
        st.markdown("### Detected technical evidence")

        categories = {
            category: skills
            for category, skills in profile.get("skills_by_category", {}).items()
            if skills
        }

        if not categories:
            st.warning("No technical skill from the current database was detected.")

        for category, skills in categories.items():
            with st.expander(f"{category} · {len(skills)}"):
                render_chips(skills)

        left, right = st.columns(2)
        with left:
            st.markdown("### Action verbs")
            render_chips(
                profile.get("action_verbs"),
                "good",
                "No strong action verb detected.",
            )
        with right:
            stats = profile.get("statistics", {})
            st.markdown("### Resume statistics")
            st.dataframe(
                pd.DataFrame(
                    [
                        {"Metric": "Word count", "Value": stats.get("word_count", 0)},
                        {"Metric": "Line count", "Value": stats.get("line_count", 0)},
                        {"Metric": "Sentence count", "Value": stats.get("sentence_count", 0)},
                        {
                            "Metric": "Average sentence length",
                            "Value": stats.get("average_sentence_length", 0),
                        },
                    ]
                ),
                use_container_width=True,
                hide_index=True,
            )

        st.markdown("### Measurable achievements")
        achievements = profile.get("achievements", [])
        if achievements:
            for achievement in achievements:
                st.success(achievement)
        else:
            st.info(
                "No measurable achievement was detected. Add evidence such as "
                "accuracy, dataset size, performance gain, user count, or project scale."
            )

        contact = profile.get("contact", {})
        st.markdown("### Professional links and contact presence")
        st.dataframe(
            pd.DataFrame(
                [
                    {"Item": "Email", "Detected": bool(contact.get("has_email"))},
                    {"Item": "Phone", "Detected": bool(contact.get("has_phone"))},
                    {"Item": "LinkedIn", "Detected": bool(contact.get("has_linkedin"))},
                    {"Item": "GitHub", "Detected": bool(contact.get("has_github"))},
                ]
            ),
            use_container_width=True,
            hide_index=True,
        )

    with careers:
        alignment = result.get("career_alignment", [])
        if alignment:
            chart_scores = {
                item.get("career", "Unknown"): item.get("alignment_score", 0)
                for item in alignment[:7]
            }
            st.plotly_chart(
                horizontal_chart(
                    chart_scores,
                    "Career alignment based on CV evidence",
                    "#3fc7e8",
                ),
                use_container_width=True,
            )

            st.info(
                "Career alignment reflects evidence found in the CV. "
                "It is not a hiring decision or a measure of personal potential."
            )

            st.markdown("### Best-fit career areas")
            for index, item in enumerate(alignment[:5], start=1):
                title = (
                    f"{index}. {item.get('career', 'Unknown')} · "
                    f"{item.get('alignment_score', 0):.1f}%"
                )
                with st.expander(title, expanded=index == 1):
                    st.markdown("**Supporting skills**")
                    render_chips(
                        item.get("matched_skills"),
                        "good",
                        "No direct supporting skill detected.",
                    )
                    st.markdown("**Profile skills not demonstrated**")
                    render_chips(
                        item.get("missing_profile_skills"),
                        "warning",
                        "All profile skills were detected.",
                    )
        else:
            st.info("Not enough technical evidence was found for career alignment.")

    with recommendations:
        left, right = st.columns(2)
        with left:
            st.markdown("### Strengths")
            render_feedback(result.get("strengths"), "good")
        with right:
            st.markdown("### Priority improvements")
            render_feedback(result.get("recommendations"), "tip")

        notes = result.get("category_notes", {})
        if notes:
            st.markdown("### Category notes")
            for category, category_notes in notes.items():
                with st.expander(category):
                    for note in category_notes or ["No additional note was generated."]:
                        st.write(f"• {note}")

    with downloads:
        download_panel(result, "hiresense_cv_review_report")


def render_standalone_mode() -> None:
    st.subheader("Computer Engineering CV review")
    st.caption(
        "Evaluate a technical CV using a transparent 100-point rubric covering "
        "skills, projects, experience, structure, links, and measurable evidence."
    )

    rubric = pd.DataFrame(
        [
            ("Technical Skills", 20),
            ("Projects", 20),
            ("Experience & Internships", 15),
            ("Education", 10),
            ("GitHub & Portfolio", 10),
            ("Measurable Achievements", 10),
            ("ATS Structure & Readability", 10),
            ("Professional Identity", 5),
        ],
        columns=["Category", "Maximum"],
    )

    with st.form("standalone_form"):
        input_col, info_col = st.columns([1.4, 1])
        with input_col:
            uploaded_file, pasted_text = resume_inputs("standalone")
        with info_col:
            st.markdown("#### Evaluation rubric")
            st.dataframe(rubric, use_container_width=True, hide_index=True)
            st.info(
                "The score does not use name, age, gender, photograph, location, "
                "or university prestige."
            )

        submitted = st.form_submit_button(
            "Review CV",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        try:
            resume_text = read_resume_input(uploaded_file, pasted_text)
            if len(resume_text.split()) < 40:
                raise ValueError(
                    "The resume contains too little text for a meaningful review."
                )

            with st.spinner("Evaluating technical evidence and CV quality..."):
                result = analyze_standalone_resume(resume_text)

            st.session_state["standalone_result"] = result
            st.success("CV review completed.")

        except ValueError as error:
            st.error(str(error))
        except Exception as error:
            show_unexpected_error(error)

    result = st.session_state.get("standalone_result")
    if result:
        render_standalone_results(result)


def render_sidebar() -> None:
    with st.sidebar:
        html_block(
            """
            <div class="brand">
                <div class="brand-mark">HS</div>
                <div class="brand-title">HireSense AI</div>
                <div class="brand-subtitle">
                    Explainable resume intelligence for technical careers.
                </div>
                <div class="engine-status">
                    <span class="engine-dot"></span>Analysis engine ready
                </div>
            </div>
            """
        )

        st.divider()
        st.markdown("#### What it evaluates")
        st.caption(
            "Semantic compatibility, skill coverage, CV structure, project quality, "
            "measurable outcomes, and career alignment."
        )

        with st.expander("Methodology"):
            st.write(
                "Job matching combines Sentence-BERT document embeddings with "
                "rule-based skill extraction and transparent weighted scoring."
            )
            st.caption("Embedding model")
            st.code("all-MiniLM-L6-v2", language=None)

        with st.expander("Privacy and limitations"):
            st.caption(
                "Resume content is processed during the active app session. "
                "Results are for CV improvement and should not be treated as an "
                "automated hiring decision."
            )

        st.divider()
        st.caption(
            "Python · Streamlit · Sentence Transformers · Scikit-learn · Plotly"
        )


def render_hero() -> None:
    html_block(
        """
        <div class="hero">
            <div class="hero-kicker">Resume intelligence platform</div>
            <h1>HireSense AI</h1>
            <p>
                Measure job compatibility, review Computer Engineering resumes,
                uncover technical skill gaps, and turn CV evidence into clear,
                actionable feedback.
            </p>
            <div class="hero-tags">
                <span class="hero-tag">Semantic matching</span>
                <span class="hero-tag">Skill-gap analysis</span>
                <span class="hero-tag">100-point CV review</span>
                <span class="hero-tag">Career alignment</span>
            </div>
        </div>
        """
    )


def main() -> None:
    render_sidebar()
    render_hero()

    selected_mode = st.radio(
        "Analysis mode",
        ["Resume–job compatibility", "Computer Engineering CV review"],
        horizontal=True,
        label_visibility="collapsed",
    )

    if selected_mode == "Resume–job compatibility":
        render_job_mode()
    else:
        render_standalone_mode()

    st.divider()
    st.caption(
        "HireSense AI provides automated educational feedback. "
        "Do not use its score as the sole basis for hiring, rejection, or career decisions."
    )


if __name__ == "__main__":
    main()