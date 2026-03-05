# nl-sql 📊

Natural Language SQL Query Builder. Translate plain English questions into valid SQL queries and execute them against a schema-aware database.

## Features

- **Schema-Aware Generation**: Automatically extracts table metadata, types, and sample rows to guide GPT-4o.
- **Few-Shot Prompting**: Uses curated examples to handle complex joins, aggregations, and date formatting.
- **Robust Safety Engine**: Blocks destructive commands (`DROP`, `DELETE` w/o WHERE) and multi-statement queries.
- **Interactive REPL**: Ask questions and see results in a styled terminal interface.
- **FastAPI + Web UI**: Modern, dark-themed web interface for easier query exploration.
- **Safe Execution**: Uses read-only transaction patterns and rollbacks to prevent accidental mutations.

## Quick Start

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/nl-sql.git
   cd nl-sql
   ```

2. **Configure Environment**:
   Create a `.env` file with your OpenAI API key:
   ```env
   OPENAI_API_KEY=your-sk-...
   DATABASE_URL=sqlite:///./sample.db
   ```

3. **Initialize Database**:
   ```bash
   nlsql seed
   ```

4. **Run a Query**:
   ```bash
   nlsql query "Who are the top 5 users by total order amount?"
   ```

5. **Start the REPL**:
   ```bash
   nlsql repl
   ```

6. **Start the API & Web UI**:
   ```bash
   uvicorn nlsql.api.main:app --reload
   # Then open frontend/index.html in your browser
   ```

## Tech Stack

- **AI Engine**: OpenAI GPT-4o, Few-Shot Learning, Schema Injection.
- **Core**: Python 3.11, SQLGlot (Validation), SQLite3.
- **CLI**: Typer, Rich.
- **API**: FastAPI, Pydantic.
- **Frontend**: Vanilla JavaScript, CSS Grid, 'Inter' Typography.

## Safety & Limitations

- Destructive SQL is blocked at the application level.
- Multi-line/Multi-statement queries are forbidden.
- Currently optimized for SQLite dialect.

## License

MIT
