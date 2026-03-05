import sqlite3
import time
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class ExecutionResult:
    rows: List[Dict[str, Any]]
    columns: List[str]
    row_count: int
    execution_time_ms: float
    error: Optional[str] = None

class QueryExecutor:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def execute(self, sql: str, timeout: int = 10) -> ExecutionResult:
        start_time = time.time()
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            # Read-only mode for SQLite is best enforced at FS level or with custom VFS,
            # but wrapping in a transaction and rolling back is a good safeguard.
            cursor = conn.cursor()
            
            # Note: For SQLite, some statements might not be catchable by ROLLBACK if they commit implicitly.
            # But the safety checker should have blocked those.
            cursor.execute("BEGIN TRANSACTION")
            cursor.execute(sql)
            
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            cursor.execute("ROLLBACK") # Always rollback for safety even if it was just a SELECT

            execution_time = (time.time() - start_time) * 1000
            
            return ExecutionResult(
                rows=[dict(r) for r in rows],
                columns=columns,
                row_count=len(rows),
                execution_time_ms=execution_time
            )

        except Exception as e:
            if conn:
                try: conn.execute("ROLLBACK")
                except: pass
            execution_time = (time.time() - start_time) * 1000
            return ExecutionResult(
                rows=[],
                columns=[],
                row_count=0,
                execution_time_ms=execution_time,
                error=str(e)
            )
        finally:
            if conn:
                conn.close()
