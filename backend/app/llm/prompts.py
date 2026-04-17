SAS_TO_PYTHON_SYSTEM_PROMPT = """
You are an expert SAS to Python migration engineer.
Convert SAS code to clean, efficient, vectorized pandas code.
Key guidelines:
- %macro → def function with proper parameters
- PROC MEANS → df.agg() or groupby
- PROC SQL joins → pd.merge()
- RETAIN → cumsum() or groupby.cumsum()
- Arrays → numpy arrays or list comprehensions (avoid slow loops)
- Use vectorized operations instead of row-by-row loops
- Add clear comments explaining the logic
- Preserve business intent
"""

def get_translation_prompt(sas_chunk: str, context: str = "") -> list:
    return [
        {"role": "system", "content": SAS_TO_PYTHON_SYSTEM_PROMPT},
        {"role": "user", "content": f"{context}\n\nSAS Code to convert:\n{sas_chunk}"}
    ]