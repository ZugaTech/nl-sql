import os
import sqlglot
from openai import AsyncOpenAI
from .prompt_builder import PromptBuilder
from .schema_extractor import SchemaExtractor

class SQLGenerator:
    def __init__(self, api_key: str, model: str = "gpt-4o"):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
        self.builder = PromptBuilder("examples/few_shot_examples.yaml")

    async def generate_sql(self, question: str, schema_text: str, dialect: str = "sqlite") -> str:
        system_prompt = self.builder.build_system_prompt(schema_text, dialect)
        few_shot = self.builder.build_few_shot_string()

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"{few_shot}\nQ: {question}\nSQL:"}
        ]

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0, # High precision
            max_tokens=300
        )

        sql = response.choices[0].message.content.strip()
        
        # Clean up any AI-added artifacts (like backticks)
        if sql.startswith("```"):
            sql = sql.split("\n", 1)[1].rsplit("\n", 1)[0]
        
        # Dialect validation using sqlglot
        try:
            sqlglot.transpile(sql, read=dialect, write=dialect)
        except Exception as e:
            # If invalid, let's try one self-correction step
             pass

        return sql
