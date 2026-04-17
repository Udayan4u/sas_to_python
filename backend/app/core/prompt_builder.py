import yaml
import re
from pathlib import Path
from ..llm.prompts import SAS_TO_PYTHON_SYSTEM_PROMPT

class PromptBuilder:
    def __init__(self):
        self.mapping = self._load_mapping()

    def _load_mapping(self):
        mapping_path = Path("app/config/sas_to_python_mapping.yaml")
        if mapping_path.exists():
            with open(mapping_path, encoding="utf-8") as f:
                return yaml.safe_load(f)
        return {"patterns": {}, "few_shot_examples": []}

    def build_prompt(self, sas_code: str, context: str = "") -> list:
        relevant_patterns = self._find_relevant_patterns(sas_code)
        
        enhanced_context = f"""
{context}

Relevant SAS Patterns Detected:
{relevant_patterns}

Few-shot Examples (use similar style):
{self._get_few_shot_examples()}
"""

        return [
            {"role": "system", "content": SAS_TO_PYTHON_SYSTEM_PROMPT},
            {"role": "user", "content": f"{enhanced_context}\n\nSAS Code:\n{sas_code}\n\nPlease convert this to clean, efficient pandas Python code."}
        ]

    def _find_relevant_patterns(self, sas_code: str) -> str:
        relevant = []
        for name, pattern in self.mapping.get("patterns", {}).items():
            if "sas_pattern" in pattern and re.search(pattern["sas_pattern"], sas_code, re.IGNORECASE):
                relevant.append(f"- {name}: {pattern.get('description', '')}")
        return "\n".join(relevant) if relevant else "No specific patterns matched from mapping."

    def _get_few_shot_examples(self) -> str:
        examples = self.mapping.get("few_shot_examples", [])
        if not examples:
            return "No few-shot examples available."
        return "\n\n".join([f"SAS:\n{ex.get('sas', '')}\n\nPython:\n{ex.get('python', '')}" for ex in examples[:2]])

prompt_builder = PromptBuilder()