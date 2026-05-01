import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

class MultimodalEngine:
    def __init__(self):
        self.text_model = "llama-3.3-70b-versatile"
        self.vision_model = "llama-3.2-11b-vision-preview"

    def get_response(self, user_message: str, base64_image: str, bsl_level: int, hazard_type: str, severity: str, temp: float, gas: int, pm25: int) -> str:
        if not client:
            return "Error: Groq API Key is missing. I cannot process your request."

        system_prompt = f"""
        You are 'BioGuard', an advanced AI multimodal assistant for a Biosafety Lab.
        
        Current Lab Context:
        - BSL Level: {bsl_level}
        - Active Hazards: {hazard_type} (Severity: {severity})
        - Sensors -> Temp: {temp}C, Gas: {gas}, PM2.5: {pm25}
        
        Guidelines:
        1. Keep responses short, concise, and conversational.
        2. Answer the user's question directly.
        3. If an image is provided, analyze it for spills, hazards, or PPE compliance in relation to the user's question.
        4. Prioritize safety warnings if a hazard is active.
        """

        try:
            if base64_image:
                # Format base64 properly if it has the data URI prefix
                if "," in base64_image:
                    base64_image = base64_image.split(",")[1]
                    
                # Use Vision Model
                chat_completion = client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": user_message if user_message else "Analyze this image for safety hazards."},
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/jpeg;base64,{base64_image}",
                                    }
                                }
                            ]
                        }
                    ],
                    model=self.vision_model,
                    temperature=0.2,
                    max_tokens=300
                )
            else:
                # Use Text Model
                chat_completion = client.chat.completions.create(
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message}
                    ],
                    model=self.text_model,
                    temperature=0.3,
                    max_tokens=150
                )
            return chat_completion.choices[0].message.content
        except Exception as e:
            return f"I encountered an error connecting to my brain. Details: {str(e)}"

multimodal_assistant = MultimodalEngine()
