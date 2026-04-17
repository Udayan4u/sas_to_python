import re
from datetime import datetime
from ..llm.client import groq_client
from .prompt_builder import prompt_builder

class SASTranslator:
    def __init__(self):
        self.groq_call_count = 0
        self.total_input_tokens = 0
        self.total_output_tokens = 0

#     def translate_file(self, sas_content: str, filename: str) -> dict:
#         """Translate the entire file in one go with strong instructions"""
#         self.groq_call_count += 1

#         header = f'''"""
# Translated from: {filename}
# Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
# Groq calls: {self.groq_call_count}
# Input tokens: {{input_tokens}}
# Output tokens: {{output_tokens}}
# """

# import pandas as pd
# import numpy as np
# '''

#         try:
#             # Strong, specific prompt for the entire file
#             messages = prompt_builder.build_prompt(
#                 sas_content,
#                 context="""This is an entire SAS file containing multiple macros and a complex DATA step.
#                 Rules:
#                 - Convert EVERY %macro to a clean Python def function.
#                 - Do NOT repeat any function.
#                 - For the DATA step with RETAIN and array, use vectorized pandas operations (cumsum, clip, etc.).
#                 - For PROC SQL, use pd.merge().
#                 - Do NOT add example usage code at the end unless explicitly asked.
#                 - Keep the code clean and professional."""
#             )

#             response = groq_client.llm.invoke(messages)
            
#             self.total_input_tokens += len(str(messages))
#             self.total_output_tokens += len(response.content)

#             translated_code = self._clean_llm_output(response.content)

#             final_code = header + "\n" + translated_code

#             # Update token counts in header
#             final_code = final_code.replace("{input_tokens}", str(self.total_input_tokens))
#             final_code = final_code.replace("{output_tokens}", str(self.total_output_tokens))

#             return {
#                 "code": final_code,
#                 "groq_calls": self.groq_call_count,
#                 "input_tokens": self.total_input_tokens,
#                 "output_tokens": self.total_output_tokens
#             }

#         except Exception as e:
#             return {
#                 "code": f"# Translation failed: {str(e)}\n# Original SAS code:\n{sas_content[:1000]}...",
#                 "groq_calls": self.groq_call_count,
#                 "input_tokens": 0,
#                 "output_tokens": 0
#             }

    def translate_file(self, sas_content: str, filename: str) -> dict:
        """Translate file and return structured result"""
        self.groq_call_count += 1

        header = f'''"""
Translated from: {filename}
Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Groq calls: {self.groq_call_count}
"""

import pandas as pd
import numpy as np
'''

        try:
            messages = prompt_builder.build_prompt(
                sas_content,
                context="Convert this SAS file to clean, modular Python code. Create proper functions for macros. Use vectorized pandas where possible. Do not add unnecessary example code."
            )

            response = groq_client.llm.invoke(messages)
            
            self.total_input_tokens += len(str(messages))
            self.total_output_tokens += len(response.content)

            translated_code = self._clean_llm_output(response.content)

            final_code = header + "\n" + translated_code

            return {
                "code": final_code,
                "groq_calls": self.groq_call_count,
                "input_tokens": self.total_input_tokens,
                "output_tokens": self.total_output_tokens
            }

        except Exception as e:
            return {
                "code": f"# Translation error: {str(e)}",
                "groq_calls": self.groq_call_count,
                "input_tokens": 0,
                "output_tokens": 0
            }


    def _clean_llm_output(self, output: str) -> str:
        output = output.strip()
        if "```python" in output:
            output = output.split("```python")[1].split("```")[0]
        elif "```" in output:
            output = output.split("```")[1]
        return output.strip()


translator = SASTranslator()