"""
What: Loads all secrets and configuration settings from a .env file.
Why:  Keeps API keys and paths out of the main application logic.
"""
import os
from dotenv import load_dotenv

# Load environment variables from a .env file in the same directory
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    print("Warning: GEMINI_API_KEY not found in .env file.")
    # raise EnvironmentError("GEMINI_API_KEY not found in .env file.")

# API key for the web search tool
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
if not TAVILY_API_KEY:
    print("Warning: TAVILY_API_KEY not found in .env file.")

FAISS_INDEX_PATH = "./db"

# Path to store the full, raw text for summarization
FULL_TEXT_PATH = "./context/context.txt"
