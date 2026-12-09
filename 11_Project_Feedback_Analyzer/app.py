import html
import os

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

from database import get_reviews, initialize_database, insert_review, insert_reviews


load_dotenv()
initialize_database()


class AnalysisResponse(BaseModel):
    label: str
    score: int
    theme: str


@st.cache_resource
def get_client():
    return genai.Client()


def analyze_feedback(review_text: str) -> AnalysisResponse:
    prompt = (
        "Analyze the following customer feedback and provide a summary of the key "
        f"points, sentiment, and any actionable insights:\n\n{review_text}"
    )

    response = get_client().models.generate_content(
        model="gemini-3.5-flash",
        contents=(
            prompt,
            "Please provide the analysis in the following JSON format: "
            "{'label': 'positive/negative/neutral', 'score': sentiment_score, "
            "'theme': 'key_theme'}",
        ),
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=AnalysisResponse,
        ),
    )
    return response.parsed


def sentiment_style(label: str):
    normalized = label.lower()
    if normalized == "positive":
        return "positive", "Positive"
    if normalized == "negative":
        return "negative", "Negative"
    return "neutral", "Neutral"


st.set_page_config(
    page_title="InsightDesk",
    page_icon=":sparkles:",
    layout="wide",
)

st.markdown(
    """
    <style>
        :root {
            --ink: #172033;
            --muted: #6f7787;
            --line: #e8eaf0;
            --violet: #6558d9;
            --violet-soft: #f0efff;
            --green: #14866d;
            --green-soft: #eaf7f2;
            --red: #c44a54;
            --red-soft: #fff0f1;
            --amber: #a07116;
            --amber-soft: #fff7df;
        }
        [data-testid="stAppViewContainer"] {
            background: #f6f7fb;
        }
        [data-testid="stHeader"] {
            background: transparent;
        }
        [data-testid="stMainBlockContainer"] {
            max-width: 1180px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        #MainMenu, footer {
            visibility: hidden;
        }
        .topbar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 1.5rem;
        }
        .brand {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .brand-mark {
            width: 42px;
            height: 42px;
            border-radius: 13px;
            display: grid;
            place-items: center;
            background: linear-gradient(135deg, #7165df, #9b92ef);
            color: white;
            font-size: 20px;
            box-shadow: 0 8px 20px rgba(101, 88, 217, 0.22);
        }
        .brand-name {
            color: var(--ink);
            font-size: 20px;
            font-weight: 750;
            line-height: 1;
        }
        .brand-subtitle {
            color: var(--muted);
            font-size: 12px;
            margin-top: 5px;
        }
        .hero {
            background: linear-gradient(135deg, #ffffff 0%, #fbfbff 100%);
            border: 1px solid var(--line);
            border-radius: 20px;
            padding: 22px 24px;
            margin-bottom: 18px;
        }
        .hero h1 {
            color: var(--ink);
            font-size: 28px;
            margin: 0 0 6px 0;
        }
        .hero p {
            color: var(--muted);
            margin: 0;
        }
        [data-testid="stMetric"] {
            background: white;
            border: 1px solid var(--line);
            border-radius: 16px;
            padding: 16px 18px;
            box-shadow: 0 5px 18px rgba(31, 35, 48, 0.035);
        }
        [data-testid="stMetricLabel"] {
            color: var(--muted);
        }
        [data-testid="stMetricValue"] {
            color: var(--ink);
        }
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background: white;
            border: 1px solid var(--line);
            border-radius: 14px;
            padding: 6px;
            margin: 8px 0 18px 0;
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 9px;
            height: 42px;
            padding: 0 18px;
        }
        .stTabs [aria-selected="true"] {
            background: var(--violet-soft);
            color: var(--violet) !important;
        }
        .panel {
            background: white;
            border: 1px solid var(--line);
            border-radius: 18px;
            padding: 22px;
            box-shadow: 0 8px 24px rgba(31, 35, 48, 0.04);
        }
        .panel-title {
            color: var(--ink);
            font-size: 17px;
            font-weight: 700;
            margin-bottom: 4px;
        }
        .panel-caption {
            color: var(--muted);
            font-size: 13px;
            margin-bottom: 16px;
        }
        textarea {
            border-radius: 12px !important;
        }
        .stButton > button {
            border-radius: 10px;
            min-height: 43px;
            font-weight: 650;
            border: 1px solid var(--line);
        }
        .stButton > button[kind="primary"] {
            background: var(--violet);
            border: 1px solid var(--violet);
        }
        .result-card {
            background: white;
            border: 1px solid var(--line);
            border-radius: 18px;
            padding: 20px;
            height: 100%;
        }
        .sentiment-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 18px;
        }
        .badge {
            display: inline-flex;
            align-items: center;
            border-radius: 999px;
            padding: 7px 11px;
            font-size: 12px;
            font-weight: 750;
        }
        .badge.positive { background: var(--green-soft); color: var(--green); }
        .badge.neutral { background: var(--amber-soft); color: var(--amber); }
        .badge.negative { background: var(--red-soft); color: var(--red); }
        .score {
            color: var(--ink);
            font-size: 28px;
            font-weight: 800;
        }
        .score-label {
            color: var(--muted);
            font-size: 12px;
            text-align: right;
        }
        .theme-label {
            color: var(--muted);
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin-bottom: 7px;
        }
        .theme-value {
            color: var(--ink);
            font-size: 16px;
            font-weight: 700;
        }
        .review-card {
            background: white;
            border: 1px solid var(--line);
            border-radius: 14px;
            padding: 16px;
            margin-bottom: 10px;
        }
        .review-card-header {
            display: flex;
            justify-content: space-between;
            gap: 12px;
            margin-bottom: 8px;
        }
        .review-text {
            color: var(--ink);
            line-height: 1.55;
        }
        [data-testid="stDataFrame"] {
            border: 1px solid var(--line);
            border-radius: 12px;
            overflow: hidden;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="topbar">
        <div class="brand">
            <div class="brand-mark">✦</div>
            <div>
                <div class="brand-name">InsightDesk</div>
                <div class="brand-subtitle">Customer feedback intelligence</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
    saved_reviews = get_reviews()
except Exception:
    saved_reviews = []

positive_count = sum(
    1 for review in saved_reviews if str(review["label"]).lower() == "positive"
)
negative_count = sum(
    1 for review in saved_reviews if str(review["label"]).lower() == "negative"
)

st.markdown(
    """
    <div class="hero">
        <h1>Feedback overview</h1>
        <p>Turn customer comments into clear sentiment, themes, and actionable insights.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

metric1, metric2, metric3, metric4 = st.columns(4)
metric1.metric("Saved reviews", len(saved_reviews))
metric2.metric("Positive", positive_count)
metric3.metric("Negative", negative_count)
metric4.metric("Unique themes", len({review["theme"] for review in saved_reviews}))

tab_analyze, tab_sample, tab_history = st.tabs(
    ["Analyze review", "Sample batch", "Review history"]
)

with tab_analyze:
    col_input, col_result = st.columns([1.15, 0.85], gap="large")

    with col_input:
        st.markdown(
            '<div class="panel"><div class="panel-title">Customer feedback</div>'
            '<div class="panel-caption">Paste or type a review to analyze its sentiment.</div></div>',
            unsafe_allow_html=True,
        )
        review_text = st.text_area(
            "Review text",
            height=190,
            label_visibility="collapsed",
            placeholder="Example: The food was delicious, but the delivery took over an hour.",
        )

        analyze_button = st.button(
            "Analyze feedback",
            type="primary",
            use_container_width=True,
        )

    with col_result:
        st.markdown(
            '<div class="panel"><div class="panel-title">Analysis result</div>'
            '<div class="panel-caption">Sentiment, score, and key theme will appear here.</div></div>',
            unsafe_allow_html=True,
        )

        if analyze_button:
            if not review_text.strip():
                st.warning("Please enter a review to analyze.")
            else:
                try:
                    with st.spinner("Analyzing feedback..."):
                        result = analyze_feedback(review_text)

                    insert_review(
                        review_text,
                        result.label,
                        result.score,
                        result.theme,
                    )
                    st.session_state["latest_review"] = review_text
                    st.session_state["latest_result"] = result
                    st.toast("Review saved to the database", icon="✅")
                except Exception as error:
                    st.error(f"Unable to analyze the review: {error}")

        result = st.session_state.get("latest_result")
        if result:
            style, label = sentiment_style(result.label)
            safe_theme = html.escape(str(result.theme))
            st.markdown(
                f"""
                <div class="result-card">
                    <div class="sentiment-row">
                        <span class="badge {style}">{label}</span>
                        <div>
                            <div class="score">{result.score}</div>
                            <div class="score-label">sentiment score</div>
                        </div>
                    </div>
                    <div class="theme-label">Key theme</div>
                    <div class="theme-value">{safe_theme}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

with tab_sample:
    st.markdown(
        '<div class="panel"><div class="panel-title">Analyze sample reviews</div>'
        '<div class="panel-caption">Run batch analysis for every review in sample_reviews.txt.</div></div>',
        unsafe_allow_html=True,
    )
    sample_path = os.path.join(os.path.dirname(__file__), "sample_reviews.txt")

    if st.button("Run batch analysis", type="primary"):
        try:
            with open(sample_path, "r", encoding="utf-8") as file:
                reviews = [line.strip() for line in file if line.strip()]

            if not reviews:
                st.warning("The sample_reviews.txt file is empty.")
            else:
                with st.spinner("Analyzing sample reviews..."):
                    results = [
                        (review, analyze_feedback(review))
                        for review in reviews
                    ]
                    insert_reviews(results)

                st.success(f"{len(results)} reviews analyzed and saved")
                for index, (review, result) in enumerate(results, start=1):
                    style, label = sentiment_style(result.label)
                    st.markdown(
                        f"""
                        <div class="review-card">
                            <div class="review-card-header">
                                <span class="badge {style}">{label}</span>
                                <span class="score-label">Score {result.score}</span>
                            </div>
                            <div class="review-text">{html.escape(review)}</div>
                            <div class="theme-label" style="margin-top:12px">Theme</div>
                            <div class="theme-value">{html.escape(result.theme)}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
        except Exception as error:
            st.error(f"Unable to analyze sample reviews: {error}")

with tab_history:
    st.markdown(
        '<div class="panel"><div class="panel-title">Saved review history</div>'
        '<div class="panel-caption">Search and filter the analyses stored in SQLite.</div></div>',
        unsafe_allow_html=True,
    )

    try:
        history = get_reviews()

        if history:
            labels = sorted(
                {str(review["label"]).lower() for review in history}
            )
            filter_col, search_col = st.columns([0.35, 0.65])

            with filter_col:
                sentiment_filter = st.selectbox(
                    "Sentiment",
                    ["All", *[label.title() for label in labels]],
                )

            with search_col:
                search_text = st.text_input(
                    "Search",
                    placeholder="Search reviews or themes",
                )

            filtered_history = history
            if sentiment_filter != "All":
                filtered_history = [
                    review
                    for review in filtered_history
                    if str(review["label"]).lower()
                    == sentiment_filter.lower()
                ]

            if search_text.strip():
                query = search_text.lower()
                filtered_history = [
                    review
                    for review in filtered_history
                    if query in str(review["text"]).lower()
                    or query in str(review["theme"]).lower()
                ]

            if filtered_history:
                st.dataframe(
                    filtered_history,
                    use_container_width=True,
                    hide_index=True,
                    column_order=["id", "text", "label", "score", "theme", "created_at"],
                )
            else:
                st.info("No reviews match the selected filters.")
        else:
            st.info("No reviews have been saved yet.")
    except Exception as error:
        st.error(f"Unable to load saved reviews: {error}")
