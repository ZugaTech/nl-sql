import os
import typer
import asyncio
from dotenv import load_dotenv
from typing import Optional
from rich.console import Console

from .core.schema_extractor import SchemaExtractor
from .core.sql_generator import SQLGenerator
from .core.safety_checker import SafetyChecker
from .core.query_executor import QueryExecutor
from .core.result_formatter import ResultFormatter
from .db.sample_db import seed_db

load_dotenv()

app = typer.Typer(help="Natural Language SQL Query Builder")
console = Console()

def get_services():
    db_path = os.getenv("DATABASE_URL", "sqlite:///./sample.db").replace("sqlite:///", "")
    extractor = SchemaExtractor(db_path)
    generator = SQLGenerator(os.getenv("OPENAI_API_KEY", ""))
    executor = QueryExecutor(db_path)
    formatter = ResultFormatter()
    return extractor, generator, executor, formatter

@app.command()
def seed():
    """Initializes and seeds the sample database."""
    db_path = os.getenv("DATABASE_URL", "sqlite:///./sample.db").replace("sqlite:///", "")
    seed_db(db_path)

@app.command()
def query(prompt: str):
    """Answers a natural language question with SQL and results."""
    asyncio.run(_async_query(prompt))

async def _async_query(prompt: str):
    extractor, generator, executor, formatter = get_services()
    
    with console.status("[bold green]Analyzing schema and generating SQL..."):
        schemas = extractor.extract_schema()
        schema_text = extractor.format_for_prompt(schemas)
        sql = await generator.generate_sql(prompt, schema_text)
        
    formatter.print_sql(sql)
    
    # Safety Check
    is_safe, reason, severity = SafetyChecker.check_sql(sql)
    if not is_safe:
        formatter.print_error(f"Safety Block: {reason}")
        return

    with console.status("[bold blue]Executing query..."):
        result = executor.execute(sql)
        
    if result.error:
        formatter.print_error(result.error)
    else:
        table = formatter.format_table(result.rows, result.columns)
        console.print(table)
        console.print(f"\n[dim]Returned {result.row_count} rows in {result.execution_time_ms:.2f}ms[/dim]")

@app.command()
def repl():
    """Starts an interactive SQL REPL."""
    console.print("[bold green]Welcome to nl-sql REPL![/bold green]")
    console.print("Ask questions in plain English. Type 'exit' to quit.\n")
    
    while True:
        try:
            prompt = console.input("[bold cyan]nl-sql>[/bold cyan] ")
            if prompt.lower() in ["exit", "quit"]:
                break
            if not prompt.strip():
                continue
            asyncio.run(_async_query(prompt))
        except KeyboardInterrupt:
            break
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {e}")

if __name__ == "__main__":
    app()
