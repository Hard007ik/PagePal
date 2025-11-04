"""
What: The "Ingest" (Librarian) part of the system.
Why:  Takes the full text of a webpage, splits it, and saves it
      to a local FAISS vector database AND a raw text file.
"""
import os
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Import settings from our new config file
try:
    from config import GEMINI_API_KEY, FAISS_INDEX_PATH, FULL_TEXT_PATH
except ImportError:
    print("Error: Could not import settings from config.py.")
    GEMINI_API_KEY = None 
    FAISS_INDEX_PATH = "faiss_index"
    FULL_TEXT_PATH = "webpage_context.txt"


CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100

def create_vectorstore(page_content: str):
    """
    Takes raw page content, splits it, embeds it,
    and saves it to a local FAISS index and a raw text file.
    """
    if not page_content:
        print(f'{"!"*20} Ingest Error: Page Content is empty. {"!"*20}')
        return False
    
    if not GEMINI_API_KEY:
        print(f'{"!"*20} Ingest Error: GEMINI_API_KEY is not set. {"!"*20}')
        return False

    print(f"Ingesting {len(page_content)} characters of content.")

    # --- NEW: Save raw text for summarizer ---
    try:
        with open(FULL_TEXT_PATH, "w", encoding="utf-8") as f:
            f.write(page_content)
        print(f"Successfully saved raw text to '{FULL_TEXT_PATH}'")
    except Exception as e:
        print(f"Error saving raw text file: {e}")
        return False # Fail fast if we can't save this
    # --- End of new part ---

    print(f"Splitting text into chunks (size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len
    )
    chunks = text_splitter.split_text(page_content)

    if not chunks:
        print(f'{"!"*20} Ingest Error: Text splitting resulted in zero chunks. {"!"*20}')
        return False
    
    print(f"Created {len(chunks)} text chunks.")
    try:
        embeddings = GoogleGenerativeAIEmbeddings(
            model="models/text-embedding-004",  # The latest embedding model
            google_api_key=GEMINI_API_KEY
        )
    except Exception as e:
        print(f"Error initializing embedding model: {e}")
        return False

    print("Creating FAISS vector store from chunks...")
    try:
        # This creates the vector store in memory from all chunks
        db = FAISS.from_texts(texts=chunks, embedding=embeddings)
        
        # Save the vector store to disk
        db.save_local(FAISS_INDEX_PATH)
        
        print(f"Successfully saved FAISS index to '{FAISS_INDEX_PATH}'")
        return True

    except Exception as e:
        print(f"Error creating or saving FAISS index: {e}")
        return False

