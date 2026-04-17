import os
from langchain_groq import ChatGroq
from tenacity import retry, stop_after_attempt, wait_exponential
from dotenv import load_dotenv

load_dotenv()

class GroqClient:
    def __init__(self):
        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0.0,           # Deterministic as requested
            max_tokens=4096,
            max_retries=3,
            api_key=os.getenv("GROQ_API_KEY")
        )

    @retry(stop=stop_after_attempt(5), wait=wait_exponential(multiplier=1, min=2, max=10))
    def invoke(self, messages: list) -> str:
        response = self.llm.invoke(messages)
        return response.content

groq_client = GroqClient()