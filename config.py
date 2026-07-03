import os
import logging
from dotenv import load_dotenv
from crewai import LLM

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("business-plan-ai")

# Load environment variables
load_dotenv()

def get_llm():
    """
    Checks for available API keys and returns the configured CrewAI LLM instance.
    First tries GEMINI_API_KEY, then OPENAI_API_KEY.
    """
    gemini_key = os.getenv("GEMINI_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    
    if gemini_key:
        logger.info("Configuring LLM with Gemini (gemini/gemini-3.5-flash)")
        return LLM(
            model="gemini/gemini-3.5-flash",
            api_key=gemini_key
        )
    elif openai_key:
        logger.info("Configuring LLM with OpenAI (gpt-4o-mini)")
        return LLM(
            model="gpt-4o-mini",
            api_key=openai_key
        )
    else:
        # If neither is set, let crewai try to load from default system environment
        logger.warning("Neither GEMINI_API_KEY nor OPENAI_API_KEY set. Defaulting to gemini/gemini-3.5-flash.")
        return LLM(
            model="gemini/gemini-3.5-flash"
        )
