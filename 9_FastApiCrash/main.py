from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()



#fastapi dev
# uv run fastapi dev main.py
app=FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/margin")
def margin(revenue: float, cost: float):
    margin = (revenue - cost) / revenue if revenue > 0 else 0
    return {"margin": margin}

class Review(BaseModel):
    text: str


class Sentiment(BaseModel):
    label: str
    score:int

@app.post("/sentiment")
def analyze_sentiment(review:Review):
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=(
            "Find the sentiment of the following review and return it as a JSON object with 'label' and 'score':\n\n"
            f"{review.text}"
        ),
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=Sentiment,
               
        ),
    )
    return response.parsed