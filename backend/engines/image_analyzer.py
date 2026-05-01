import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

class ImageAnalyzerEngine:
    def __init__(self):
        # We must use a vision model for images
        self.model = "llama-3.2-11b-vision-preview"

    def analyze_image(self, base64_image: str) -> str:
        if not client:
            return "Error: Groq API Key is missing. Cannot perform image recognition."

        prompt = """
        You are a Biosafety Hazard Inspector.
        Analyze this image for any potential biological hazards, chemical spills, safety violations, or improper PPE.
        Provide a very concise assessment, bulleted if necessary, focusing entirely on safety risks.
        If the image is completely normal, simply state that no visible hazards are detected.
        """

        try:
            # Format base64 properly if it has the data URI prefix
            if "," in base64_image:
                base64_image = base64_image.split(",")[1]

            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}",
                                }
                            }
                        ]
                    }
                ],
                model=self.model,
                temperature=0.2,
                max_tokens=300
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            return f"Error analyzing image: {str(e)}"

image_analyzer = ImageAnalyzerEngine()
