import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError


load_dotenv(Path(__file__).resolve().parents[1] / ".env")

st.set_page_config(page_title="Chatbot with Memory", page_icon="💬")
st.title("Chatbot with Memory")
st.caption("Chat with Gemini and ask follow-up questions about earlier messages.")

if "conversation" not in st.session_state:
    st.session_state.conversation = []


def chat(user_message: str, api_key: str, model: str) -> str | None:
    conversation = st.session_state.conversation
    conversation.append({"role": "user", "parts": [{"text": user_message}]})
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model.strip(),
            contents=conversation,
        )
    except APIError as error:
        conversation.pop()
        st.error(f"Gemini could not respond: {error}")
        return None

    reply = response.text
    if not reply:
        conversation.pop()
        st.error("Gemini returned an empty response. Try again.")
        return None

    conversation.append({"role": "model", "parts": [{"text": reply}]})
    return reply


with st.sidebar:
    st.subheader("Gemini settings")
    model = st.text_input(
        "Model",
        value=os.getenv("GEMINI_MODEL", "gemini-3.5-flash"),
    )
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.conversation = []
        st.rerun()

for message in st.session_state.conversation:
    role = "assistant" if message["role"] == "model" else "user"
    with st.chat_message(role):
        st.markdown(message["parts"][0]["text"])

user_message = st.chat_input("Type a message")
if user_message:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        st.error(
            "Gemini API key not found. Add GEMINI_API_KEY to the project-root "
            ".env file, then restart the app."
        )
    elif not model.strip():
        st.error("Enter a Gemini model name in the sidebar.")
    else:
        with st.spinner("Thinking..."):
            reply = chat(user_message, api_key, model)
        if reply:
            st.rerun()
