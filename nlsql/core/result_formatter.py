from rich.table import Table
from rich.console import Console
from typing import List, Dict, Any

console = Console()

class ResultFormatter:
    @staticmethod
    def format_table(rows: List[Dict[str, Any]], columns: List[str], title: str = "Query Results") -> Table:
        table = Table(title=title, show_lines=True, header_style="bold magenta")
        
        for col in columns:
            table.add_column(col, style="cyan")
            
        for row in rows:
            table.add_row(*[str(row[col]) for col in columns])
            
        return table

    @staticmethod
    def print_error(msg: str):
        console.print(f"[bold red]ERROR:[/bold red] {msg}")

    @staticmethod
    def print_sql(sql: str):
        from rich.syntax import Syntax
        syntax = Syntax(sql, "sql", theme="monokai", line_numbers=False)
        console.print("\n[bold green]GENERATED SQL:[/bold green]")
        console.print(syntax)
        console.print("")
