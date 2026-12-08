import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError


load_dotenv(Path(__file__).resolve().parents[1] / ".env")

st.set_page_config(page_title="Recipe Maker", page_icon="🍲", layout="centered")
st.title("Recipe Maker")
st.write("Tell me what you have, and I'll turn it into a recipe.")

with st.sidebar:
    st.subheader("Gemini settings")
    model = st.text_input(
        "Model",
        value=os.getenv("GEMINI_MODEL", "gemini-3.5-flash"),
        help="Defaults to the model used in callllms.ipynb.",
    )

with st.form("recipe_form"):
    ingredients = st.text_area(
        "Ingredients you have",
        placeholder="For example: chickpeas, tomatoes, spinach, rice",
    )
    cuisine = st.selectbox(
        "Cuisine",
        ["Any", "Indian", "Italian", "Mexican", "Japanese", "Mediterranean", "Other"],
    )
    if cuisine == "Other":
        cuisine = st.text_input("Cuisine preference")

    dietary_preferences = st.multiselect(
        "Dietary preferences",
        ["Vegetarian", "Vegan", "Gluten-free", "Dairy-free", "High-protein"],
    )
    allergies = st.text_input("Allergies or ingredients to avoid")

    servings_col, time_col = st.columns(2)
    with servings_col:
        servings = st.number_input("Servings", min_value=1, max_value=12, value=2)
    with time_col:
        time_limit = st.number_input(
            "Maximum cooking time (minutes)", min_value=5, max_value=240, value=30
        )

    difficulty = st.selectbox("Difficulty", ["Easy", "Moderate", "Any"])
    extra_request = st.text_input(
        "Anything else?",
        placeholder="For example: use one pot, make it spicy",
    )
    submitted = st.form_submit_button("Generate recipe", type="primary")

if submitted:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not ingredients.strip():
        st.error("Add at least one ingredient to generate a recipe.")
    elif not api_key:
        st.error(
            "Gemini API key not found. Add GEMINI_API_KEY to the project-root .env "
            "file, then restart the app."
        )
    elif not model.strip():
        st.error("Enter a Gemini model name in the sidebar.")
    else:
        prompt = f"""Create one practical recipe using these details:

Ingredients available: {ingredients.strip()}
Cuisine: {cuisine}
Dietary preferences: {", ".join(dietary_preferences) or "None"}
Allergies or ingredients to avoid: {allergies.strip() or "None stated"}
Servings: {int(servings)}
Maximum cooking time: {int(time_limit)} minutes
Difficulty: {difficulty}
Additional request: {extra_request.strip() or "None"}

Use the listed ingredients where practical and clearly identify any extra pantry
staples needed. Respect all stated allergies and restrictions. Do not claim that a
recipe is guaranteed allergen-free; remind the reader to check ingredient labels
and avoid cross-contamination when allergies are involved.

Format the answer with a recipe title, a short description, prep and cook time,
servings, a measured ingredient list, numbered cooking steps, and useful
substitutions. Keep the total cooking time within the requested limit where
possible, and clearly say if that is not practical."""

        st.session_state.pop("recipe", None)
        try:
            with st.spinner("Creating your recipe..."):
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(
                    model=model.strip(),
                    contents=prompt,
                )
            recipe = response.text
            if not recipe:
                st.error("Gemini returned an empty response. Try again.")
            else:
                st.session_state["recipe"] = recipe
        except APIError as error:
            st.error(f"Gemini could not generate the recipe: {error}")

if st.session_state.get("recipe"):
    st.markdown("---")
    st.markdown(st.session_state["recipe"])
