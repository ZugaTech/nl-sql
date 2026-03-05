import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

from ..core.schema_extractor import SchemaExtractor
from ..core.sql_generator import SQLGenerator
from ..core.safety_checker import SafetyChecker
from ..core.query_executor import QueryExecutor

app = FastAPI(title="nl-sql API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    prompt: str

class QueryResponse(BaseModel):
    sql: str
    rows: List[Dict[str, Any]]
    columns: List[str]
    execution_time_ms: float
    error: Optional[str] = None

# Service singletons
db_path = os.getenv("DATABASE_URL", "sqlite:///./sample.db").replace("sqlite:///", "")
extractor = SchemaExtractor(db_path)
generator = SQLGenerator(os.getenv("OPENAI_API_KEY", ""))
executor = QueryExecutor(db_path)

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.post("/api/query", response_model=QueryResponse)
async def execute_query(request: QueryRequest):
    schemas = extractor.extract_schema()
    schema_text = extractor.format_for_prompt(schemas)
    
    try:
        sql = await generator.generate_sql(request.prompt, schema_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {e}")

    # Safety Check
    is_safe, reason, severity = SafetyChecker.check_sql(sql)
    if not is_safe:
        return QueryResponse(
            sql=sql,
            rows=[],
            columns=[],
            execution_time_ms=0,
            error=f"Safety Block: {reason}"
        )

    result = executor.execute(sql)
    return QueryResponse(
        sql=sql,
        rows=result.rows,
        columns=result.columns,
        execution_time_ms=result.execution_time_ms,
        error=result.error
    )
