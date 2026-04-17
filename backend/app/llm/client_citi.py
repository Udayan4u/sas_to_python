"""
LLM Client Wrapper - Company Environment Version
This is the ONLY file you need to modify to use your company's LLM API.
"""

from datetime import datetime
import json

class CompanyLLMClient:
    def __init__(self):
        """
        Initialize your company LLM client here.
        You can load API keys, endpoints, models, etc.
        """
        # Example: self.model = "your-company-model"
        # self.api_key = os.getenv("COMPANY_LLM_API_KEY")
        print("✅ Company LLM Client initialized")

    def invoke(self, messages: list) -> str:
        """
        Main method called by the translator.
        
        Input: messages (list of dicts with 'role' and 'content')
        Output: string response from LLM
        
        Replace the placeholder code below with your actual company LLM API call.
        """
        try:
            # === YOUR COMPANY LLM API CALL GOES HERE ===
            
            # Option 1: If your API accepts list of messages (recommended)
            # response = your_company_llm_call(messages=messages, temperature=0.0, max_tokens=4096)
            
            # Option 2: If your API expects a single prompt string
            prompt = "\n".join([f"{msg['role']}: {msg['content']}" for msg in messages])
            
            # ←←← REPLACE THIS LINE WITH YOUR ACTUAL CALL ←←←
            response_text = your_company_llm_function(prompt)   # <--- Change this line
            
            # Optional: Log the call for debugging
            print(f"[{datetime.now().strftime('%H:%M:%S')}] LLM called | Input chars: {len(prompt)} | Output chars: {len(response_text)}")

            return response_text

        except Exception as e:
            error_msg = f"LLM call failed: {str(e)}"
            print(f"❌ {error_msg}")
            return f"# ERROR: {error_msg}\n# Please check your company LLM API configuration."

# Global instance used by the entire system
llm_client = CompanyLLMClient()