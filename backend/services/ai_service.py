import google.generativeai as genai
from backend.config import config
import logging
import json

logger = logging.getLogger(__name__)

class AIService:
    def __init__(self):
        if config.GOOGLE_API_KEY:
            genai.configure(api_key=config.GOOGLE_API_KEY)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            logger.warning("GOOGLE_API_KEY not set. AI features will be disabled.")
            self.model = None

    def analyze_portfolio_image(self, image_data, mime_type="image/jpeg"):
        """
        Analyzes an image to extract traits, style, and generate a bio snippet.
        """
        if not self.model:
            return {
                "bio": "AI analysis unavailable (API Key missing).",
                "traits": ["Simulated", "AI", "Unavailable"],
                "vibe": "Default"
            }

        prompt = """
        Analyze this fashion/portfolio image. 
        1. List 5-7 key visual traits (e.g., 'Editorial', 'Bohemian', 'Streetwear', 'Minimalist', 'Redhead', 'Tattoos').
        2. Describe the overall 'vibe' in 2-3 words (e.g., 'Moody & Artistic').
        3. Write a 1-sentence professional bio snippet for this model based on the visual style.
        
        Return JSON format:
        {
            "traits": ["trait1", "trait2"],
            "vibe": "vibe description",
            "bio": "bio snippet"
        }
        """

        try:
            response = self.model.generate_content([
                prompt,
                {"mime_type": mime_type, "data": image_data}
            ])
            
            # Extract JSON from response
            text = response.text
            # Clean up potential markdown code blocks
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                text = text.split("```")[1].split("```")[0]
                
            return json.loads(text.strip())
            
        except Exception as e:
            logger.error(f"AI Analysis failed: {e}")
            return {
                "bio": "AI analysis failed.",
                "traits": ["Error"],
                "vibe": "Unknown"
            }

ai_service = AIService()
