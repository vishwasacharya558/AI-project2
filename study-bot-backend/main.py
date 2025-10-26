import os
import google.generativeai as genai
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import json

# Load the new API key
load_dotenv()

# --- 1. Configure the Gemini Client ---
try:
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    if not GOOGLE_API_KEY:
        raise ValueError("GOOGLE_API_KEY not found in .env file")
    genai.configure(api_key=GOOGLE_API_KEY)
except Exception as e:
    print(f"Error initializing Gemini client: {e}")

# --- 2. Setup The Model Configuration ---
# We are using 'gemini-pro', the most stable and common text model.
# The new library (from the re-install) will know where to find it.
try:
    quiz_model = genai.GenerativeModel('gemini-pro')
    summary_model = genai.GenerativeModel('gemini-pro')
except Exception as e:
    print(f"Error initializing GenerativeModel: {e}")
    quiz_model = None
    summary_model = None


# --- FastAPI App Setup (Same as before) ---
app = FastAPI()

origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class StudyRequest(BaseModel):
    text: str

class QuizRequest(BaseModel):
    text: str
    num_questions: int = 5

# --- API Endpoints (Updated for Gemini) ---

@app.get("/")
def read_root():
    return {"message": "Study Bot API (Gemini Edition) is running!"}


@app.post("/generate-quiz")
async def generate_quiz(request: QuizRequest):
    """
    Generates a multiple-choice quiz using Gemini.
    """
    if not quiz_model:
        raise HTTPException(status_code=500, detail="Quiz model not initialized.")
        
    print(f"Received request for Gemini quiz with {request.num_questions} questions.")

    prompt = f"""
    Based on the following text, create a multiple-choice quiz with {request.num_questions} questions.
    Each question should have one correct answer and three plausible incorrect 'distractor' answers.
    
    IMPORTANT: Respond *only* with a valid JSON array. Do not include any text before or after the JSON.
    The format should be an array of objects, where each object has:
    "question": "The question text",
    "options": ["option A", "option B", "option C", "option D"],
    "correct_answer": "The correct option text"

    Text:
    ---
    {request.text}
    ---
    """
    
    response = None  # Define response here to prevent UnboundLocalError
    try:
        # Call the Gemini API
        response = await quiz_model.generate_content_async(prompt)
        
        # Get the response text (which should be a JSON string)
        # We also clean it, just in case the AI adds markdown backticks
        quiz_json = response.text.strip().replace("```json", "").replace("```", "")
        
        print("Successfully generated Gemini quiz.")
        
        # We return the JSON string directly.
        return json.loads(quiz_json) # Parse it to ensure it's valid JSON

    except Exception as e:
        print(f"Error during Gemini API call: {e}")
        # This checks if the 'response' variable was created before the error
        if response and hasattr(response, 'prompt_feedback'):
             print(f"Prompt Feedback: {response.prompt_feedback}")
        raise HTTPException(status_code=500, detail=f"Error generating quiz: {e}")

@app.post("/generate-summary")
async def generate_summary(request: StudyRequest):
    """
    Generates a bullet-point summary using Gemini.
    """
    if not summary_model:
        raise HTTPException(status_code=500, detail="Summary model not initialized.")
        
    print("Received request for Gemini summary.")

    prompt = f"""
    You are an expert academic assistant. Summarize the following text for a university student. 
    Focus on the core concepts, key definitions, and main arguments. 
    Present the summary as a set of clear, concise bullet points.

    Text:
    ---
    {request.text}
    ---
    """

    response = None # Define response here to prevent UnboundLocalError
    try:
        # Call the text-only model
        response = await summary_model.generate_content_async(prompt)
        
        summary_text = response.text
        print("Successfully generated Gemini summary.")
        
        # Return in the exact same format as before
        return {"summary": summary_text}

    except Exception as e:
        print(f"Error during Gemini API call: {e}")
        if response and hasattr(response, 'prompt_feedback'):
             print(f"Prompt Feedback: {response.prompt_feedback}")
        raise HTTPException(status_code=500, detail=f"Error generating summary: {e}")

