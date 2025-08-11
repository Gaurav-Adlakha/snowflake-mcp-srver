## Snowflake MCP Server

Minimal MCP server for Snowflake built with `FastMCP` and the Snowflake Python connector. Loads credentials from `.env` via `python-dotenv`. File I/O uses `fastcore.Path`.

### Features (tools)
- **snowflake_connect**: verifies connection; returns current user, role, database
- **snowflake_list_databases(limit?)**: shows databases
- **snowflake_list_schemas(database, limit?)**: shows schemas in a database
- **snowflake_list_tables(database?, schema?, limit?)**: shows tables for a database/schema (defaults from env)
- **snowflake_describe_table(table, database?, schema?, limit?)**: column details for a table
- **snowflake_query(sql, limit?)**: run SQL; SELECT returns tabular result, DML returns affected rows
- **snowflake_run_sql_file(file_path, limit?)**: run SQL from a file path

### Requirements
- Python 3.12+
- Snowflake credentials
- `uv` for dependency management (`pip install uv`), or use your venv

### Setup
1) Create `.env` in this directory:
```
SNOWFLAKE_USER=...
SNOWFLAKE_PASSWORD=...
SNOWFLAKE_ACCOUNT=...
SNOWFLAKE_ROLE=...
SNOWFLAKE_WAREHOUSE=...
SNOWFLAKE_DATABASE=...
SNOWFLAKE_SCHEMA=...
```
2) Install deps:
```
uv sync
```

### Quick smoke test
```
uv run python -c "from snowflake_server import snowflake_connect; print(snowflake_connect())"
```

### Run as an MCP server (Inspector)
```
uv run mcp dev ./snowflake_server.py
```

### Run as an MCP server (plain)
```
uv run mcp run ./snowflake_server.py
```
or
```
uv run python ./snowflake_server.py
```

### Claude Desktop configuration
Add an entry in `~/Library/Application Support/Claude/claude_desktop_config.json` (use your absolute path):
```
{
  "mcpServers": {
    "snowflake": {
      "command": "uv",
      "args": ["run","python","/absolute/path/to/your/repo/snowflake_server.py"]
    }
  }
}
```
Restart Claude Desktop, toggle the server on, and use the tools from the MCP Inspector.

### Usage examples
- Connection
```
Tool: snowflake_connect
```
- List databases
```
Tool: snowflake_list_databases
Args: { "limit": 50 }
```
- List schemas
```
Tool: snowflake_list_schemas
Args: { "database": "MY_DATABASE" }
```
- List tables
```
Tool: snowflake_list_tables
Args: { "database": "MY_DATABASE", "schema": "MY_SCHEMA", "limit": 50 }
```
- Describe table
```
Tool: snowflake_describe_table
Args: { "table": "MY_TABLE", "database": "MY_DATABASE", "schema": "MY_SCHEMA" }
```
- Query
```
Tool: snowflake_query
Args: { "sql": "SELECT CURRENT_USER(), CURRENT_ROLE(), CURRENT_DATABASE()" }
```
- Run SQL file
```
Tool: snowflake_run_sql_file
Args: { "file_path": "/absolute/path/to/query.sql" }
```

### Notes
- Do not name your module `snowflake.py`; it will shadow the Snowflake connector. This project uses `snowflake_server.py`.
- Keep `.env` out of version control.

