import os
from mistralai import Mistral
from dotenv import load_dotenv

load_dotenv()


class MistralAgent:
    def __init__(self):
        self.api_key = os.getenv("MISTRAL_API_KEY")
        if not self.api_key:
            print("Warning: MISTRAL_API_KEY not found in environment variables.")
            self.client = None
        else:
            self.client = Mistral(api_key=self.api_key)

    def generate_content(self, prompt):
        if not self.client:
            return "Error: Mistral Client not initialized. Check API Key."

        try:
            response = self.client.chat.complete(
                model="mistral-large-latest",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            if response and response.choices:
                return response.choices[0].message.content
            return "Error: Empty response from Mistral."
        except Exception as e:
            print(f"Mistral API Error: {e}")
            return f"Error: {e}"