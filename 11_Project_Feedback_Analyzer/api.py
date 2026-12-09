from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()

app = FastAPI()

class Review(BaseModel):
    text: str

class AnalysisResponse(BaseModel):
    label: str
    score:int
    theme:str

@app.post("/analyze_feedback")
def analyze_feedback(review: Review):
    prompt = f"Analyze the following customer feedback and provide a summary of the key points, sentiment, and any actionable insights:\n\n{review.text}"
    
    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=(prompt, f"Please provide the analysis in the following JSON format: {{'label': 'positive/negative/neutral', 'score': sentiment_score, 'theme': 'key_theme'}}"),
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=AnalysisResponse 
        )
    )
    
    return response.parsed