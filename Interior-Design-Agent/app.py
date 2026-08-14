"""
app.py
Streamlit front end for DesignNest.

Run with:
    streamlit run app.py
"""

import io
import json

import streamlit as st

import config
from chat_agent import DesignChatAgent
from image_processing import generate_redesign_image, load_image
from rag_pipeline import InteriorDesignRAGPipeline
from utils import format_budget, load_metadata, setup_logger

logger = setup_logger(__name__)

st.set_page_config(page_title="DesignNest", page_icon="🛋️", layout="wide")


@st.cache_resource
def get_pipeline():
    return InteriorDesignRAGPipeline()


@st.cache_data
def get_filter_options():
    try:
        df = load_metadata()
        return sorted(df["room_type"].unique()), sorted(df["style"].unique())
    except Exception:
        return [], []


st.title("🛋️ DesignNest")
st.caption(
    "Upload a room photo, describe what you want, and get a grounded, "
    "explainable redesign recommendation."
)

if not config.GOOGLE_API_KEY:
    st.warning(
        "No GOOGLE_API_KEY found. Copy `.env.example` to `.env` and add your "
        "key before generating recommendations."
    )

room_types, styles = get_filter_options()

with st.sidebar:
    st.header("Filters")
    room_type_filter = st.selectbox("Room type", ["Any"] + list(room_types))
    style_filter = st.selectbox("Preferred style", ["Any"] + list(styles))
    max_budget = st.number_input("Max budget (\u20b9)", min_value=0, value=0, step=5000)
    top_k = st.slider("Reference designs to retrieve", 1, 10, config.TOP_K)
    st.markdown("---")
    st.caption(
        "No results? Make sure you've run `python vector_store.py` "
        "to build the index from `data/metadata.csv` first."
    )

col1, col2 = st.columns(2)
with col1:
    uploaded_file = st.file_uploader("Upload a room photo", type=["jpg", "jpeg", "png"])
    if uploaded_file:
        st.image(uploaded_file, caption="Uploaded room", use_container_width=True)

with col2:
    user_prompt = st.text_area(
        "Describe what you want",
        placeholder=(
            "e.g. I want a modern Scandinavian living room with warm "
            "lighting, wooden furniture, neutral colors, and a budget "
            "below \u20b92,00,000."
        ),
        height=180,
    )

want_preview = st.checkbox(
    "Also render a visual 'after' preview (uses image generation — costs "
    "more, needs billing enabled)",
    value=False,
)

generate = st.button(
    "Generate Recommendations", type="primary", disabled=not config.GOOGLE_API_KEY
)

# ---------------------------------------------------------------------------
# Run the pipeline ONLY when the button is clicked, but store everything
# in session_state so it survives later reruns (e.g. typing in the chat box).
# ---------------------------------------------------------------------------
if generate:
    if not uploaded_file:
        st.error("Please upload a room photo first.")
    elif not user_prompt.strip():
        st.error("Please describe what you're looking for.")
    else:
        filters = {
            "room_type": None if room_type_filter == "Any" else room_type_filter,
            "style": None if style_filter == "Any" else style_filter,
            "max_budget": max_budget or None,
        }
        with st.spinner("Analyzing your room and generating recommendations..."):
            try:
                pipeline = get_pipeline()
                result = pipeline.run(
                    uploaded_file.getvalue(), user_prompt, filters=filters, top_k=top_k
                )
            except Exception as exc:
                logger.exception("Pipeline failed")
                st.error(f"Something went wrong: {exc}")
                result = None

        if result:
            # Persist everything needed to redraw the page after a rerun
            st.session_state.result = result
            st.session_state.uploaded_file_bytes = uploaded_file.getvalue()
            st.session_state.want_preview = want_preview

            analysis = result["room_analysis"]
            rec = result["recommendation"]
            examples = result["retrieved_examples"]

            # Start a fresh chat session grounded in THIS generated design
            st.session_state.chat_agent = DesignChatAgent(
                room_analysis=analysis,
                recommendation=rec,
                retrieved_examples=examples,
            )
            st.session_state.chat_history = []

            if want_preview:
                with st.spinner("Rendering a visual preview... this can take a bit longer."):
                    try:
                        original_image = load_image(uploaded_file.getvalue())
                        preview_image = generate_redesign_image(original_image, rec)
                        preview_buf = io.BytesIO()
                        preview_image.save(preview_buf, format="PNG")
                        st.session_state.preview_image_bytes = preview_buf.getvalue()
                        st.session_state.preview_error = None
                    except Exception as exc:
                        logger.exception("Preview generation failed")
                        st.session_state.preview_image_bytes = None
                        st.session_state.preview_error = str(exc)
            else:
                st.session_state.preview_image_bytes = None
                st.session_state.preview_error = None

# ---------------------------------------------------------------------------
# Display block — reads from session_state, so it survives reruns triggered
# by the chat box (typing/sending a message no longer wipes the page).
# ---------------------------------------------------------------------------
if st.session_state.get("result"):
    result = st.session_state.result
    analysis = result["room_analysis"]
    rec = result["recommendation"]
    examples = result["retrieved_examples"]

    st.subheader("📷 Room Analysis")
    a1, a2, a3 = st.columns(3)
    a1.metric("Detected room type", analysis.get("room_type", "—"))
    a2.metric("Detected style", analysis.get("detected_style", "—"))
    a3.metric("Empty space", analysis.get("empty_spaces", "—"))
    st.write(analysis.get("layout_summary", ""))

    st.subheader("✨ Recommendation")
    b1, b2, b3 = st.columns(3)
    b1.metric("Room type", rec.get("room_type", "—"))
    b2.metric("Recommended style", rec.get("recommended_style", "—"))
    b3.metric("Estimated budget", format_budget(rec.get("estimated_budget", "—")))

    for item in rec.get("recommendations", []):
        with st.container(border=True):
            st.markdown(f"**{item.get('category', '')}** — {item.get('suggestion', '')}")
            st.caption(item.get("reason", ""))

    st.download_button(
        "Download recommendation as JSON",
        data=json.dumps(rec, indent=2),
        file_name="recommendation.json",
        mime="application/json",
    )

    if st.session_state.get("want_preview"):
        st.subheader("🖼️ Visualized Redesign")
        if st.session_state.get("preview_image_bytes"):
            p1, p2 = st.columns(2)
            p1.image(
                st.session_state.uploaded_file_bytes, caption="Before", use_container_width=True
            )
            p2.image(
                st.session_state.preview_image_bytes,
                caption="After (AI-generated preview)",
                use_container_width=True,
            )
            st.download_button(
                "Download preview image",
                data=st.session_state.preview_image_bytes,
                file_name="redesign_preview.png",
                mime="image/png",
            )
            st.caption(
                "AI-generated preview — treat it as a visual guide, not an "
                "exact plan. Verify any text, proportions, or fine details."
            )
        elif st.session_state.get("preview_error"):
            st.info(f"Couldn't generate a visual preview: {st.session_state.preview_error}")

    if examples:
        st.subheader("🔎 Similar Reference Designs")
        cols = st.columns(min(len(examples), 4))
        for i, ex in enumerate(examples):
            with cols[i % len(cols)]:
                image_path = config.IMAGES_DIR / ex.get("image_path", "")
                if image_path.exists():
                    st.image(str(image_path), use_container_width=True)
                st.caption(f"{ex.get('style', '')} · {ex.get('room_type', '')}")
        st.divider()

    # ---- Chat box: ask follow-up questions about this design ----
    st.subheader("💬 Ask About Your Design")

    for msg in st.session_state.get("chat_history", []):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_question = st.chat_input("Ask a question about your redesign…")
    if user_question:
        st.session_state.chat_history.append({"role": "user", "content": user_question})
        with st.chat_message("user"):
            st.markdown(user_question)

        with st.chat_message("assistant"):
            with st.spinner("Thinking…"):
                answer = st.session_state.chat_agent.ask(user_question)
                st.markdown(answer)
        st.session_state.chat_history.append({"role": "assistant", "content": answer})