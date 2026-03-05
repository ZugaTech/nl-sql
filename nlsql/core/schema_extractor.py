import sqlite3
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class ColumnInfo:
    name: str
    type: str
    nullable: bool
    default: Optional[Any]
    is_primary: bool
    is_foreign_key: bool
    references: Optional[str]

@dataclass
class TableSchema:
    name: str
    columns: List[ColumnInfo]
    primary_keys: List[str]
    foreign_keys: List[Dict[str, str]]
    row_count: int
    sample_rows: List[Dict[str, Any]]

class SchemaExtractor:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._cache: Dict[str, TableSchema] = {}

    def extract_schema(self) -> List[TableSchema]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        tables = [row["name"] for row in cursor.fetchall()]

        schema_list = []
        for table in tables:
            # Columns and Types
            cursor.execute(f"PRAGMA table_info({table})")
            columns = []
            pks = []
            for row in cursor.fetchall():
                col = ColumnInfo(
                    name=row["name"],
                    type=row["type"],
                    nullable=not row["notnull"],
                    default=row["dflt_value"],
                    is_primary=bool(row["pk"]),
                    is_foreign_key=False, # Set below
                    references=None
                )
                columns.append(col)
                if col.is_primary:
                    pks.append(col.name)

            # Foreign Keys
            cursor.execute(f"PRAGMA foreign_key_list({table})")
            fks = []
            for row in cursor.fetchall():
                fk_info = {"from": row["from"], "table": row["table"], "to": row["to"]}
                fks.append(fk_info)
                for col in columns:
                    if col.name == row["from"]:
                        col.is_foreign_key = True
                        col.references = f"{row['table']}({row['to']})"

            # Row Count
            cursor.execute(f"SELECT COUNT(*) as count FROM {table}")
            row_count = cursor.fetchone()["count"]

            # Sample Rows
            cursor.execute(f"SELECT * FROM {table} LIMIT 3")
            sample_rows = [dict(row) for row in cursor.fetchall()]

            schema = TableSchema(
                name=table,
                columns=columns,
                primary_keys=pks,
                foreign_keys=fks,
                row_count=row_count,
                sample_rows=sample_rows
            )
            schema_list.append(schema)

        conn.close()
        return schema_list

    def format_for_prompt(self, schemas: List[TableSchema]) -> str:
        prompt_lines = []
        for s in schemas:
            col_strs = []
            for c in s.columns:
                col_str = f"{c.name} {c.type}"
                if c.is_primary: col_str += " PK"
                if c.is_foreign_key: col_str += f" FK -> {c.references}"
                if not c.nullable: col_str += " NOT NULL"
                col_strs.append(col_str)
            
            table_def = f"{s.name}({', '.join(col_strs)})"
            prompt_lines.append(table_def)
            
            # Sample rows as text
            if s.sample_rows:
                sample_str = "  -- Sample rows:\n"
                for row in s.sample_rows:
                    sample_str += f"  -- {row}\n"
                prompt_lines.append(sample_str)
        
        return "\n".join(prompt_lines)
