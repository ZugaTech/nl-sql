import yaml
from typing import List, Dict

class PromptBuilder:
    def __init__(self, examples_path: str):
        with open(examples_path, "r") as f:
            self.examples_data = yaml.safe_load(f)
            self.examples = self.examples_data.get("examples", [])

    def build_system_prompt(self, schema_text: str, dialect: str = "sqlite") -> str:
        return f"""
You are a expert Data Analyst. Your job is to translate natural language questions into valid, high-performance {dialect} SQL queries.
The database schema consists of the following tables:

{schema_text}

Follow these rules:
1. Only output the SQL query. No markdown formatting, no explanations.
2. Ensure queries follow standard {dialect} syntax.
3. Be careful with joins. Use aliases where appropriate.
4. For text searches, use LIKE with wildcards if reasonable.
5. If the question is ambiguous, choose the most sensible query.
"""

    def build_few_shot_string(self) -> str:
        lines = ["Here are some examples of natural language to SQL translations:"]
        for ex in self.examples:
            lines.append(f"Q: {ex['question']}")
            lines.append(f"SQL: {ex['sql']}")
            lines.append("")
        return "\n".join(lines)
