import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# Setup Groq Client
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

class AIRecommendationEngine:
    def __init__(self):
        self.model = "llama-3.3-70b-versatile"
        self._cache = {} # Map hazard_type -> recommendation

    def get_recommendations(self, hazard_type: str, severity: str, bsl_level: int, temp: float, gas: int):
        if not client:
            return "Groq API Key not found. Please configure .env to receive AI recommendations."

        if severity == "Low":
            self._cache.clear() # Clear cache when normal
            return "No immediate hazards detected. Maintain standard lab protocols."

        # Check cache
        if hazard_type in self._cache:
            return self._cache[hazard_type]

        prompt = f"""
        You are an expert biosafety officer and AI Lab Assistant.
        
        Current Lab Status:
        - Hazard Detected: {hazard_type}
        - Severity: {severity}
        - Current Assigned BSL Level: {bsl_level}
        - Sensor Data Context: Temperature {temp}C, Gas Level {gas}
        
        Provide actionable, concise safety recommendations to mitigate this hazard.
        Include required PPE adjustments and immediate protocol corrections.
        Structure your response with bullet points. Avoid hallucinating metrics. Focus on immediate safety.
        """

        try:
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a highly structured biosafety expert. Answer only with safety procedures."
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model=self.model,
                temperature=0.2, 
                max_tokens=256
            )
            rec = chat_completion.choices[0].message.content
            self._cache[hazard_type] = rec
            return rec
        except Exception as e:
            return f"Error connecting to AI Engine: {str(e)}"

ai_engine = AIRecommendationEngine()
