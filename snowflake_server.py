import os
import snowflake.connector as sf
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv
from fastcore.all import Path

load_dotenv()
mcp = FastMCP('snowflake-server')

class Snowflake:
    def __init__(self): self.conn = None
    def _env(self):
        req = ['SNOWFLAKE_USER','SNOWFLAKE_PASSWORD','SNOWFLAKE_ACCOUNT','SNOWFLAKE_ROLE','SNOWFLAKE_WAREHOUSE','SNOWFLAKE_DATABASE','SNOWFLAKE_SCHEMA']
        env,missing = {},[v for v in req if not os.getenv(v)]
        if missing: raise ValueError(f"Missing env: {', '.join(missing)}")
        for v in req: env[v] = os.getenv(v)
        return env
    def connect(self):
        if self.conn: return self.conn
        e = self._env()
        self.conn = sf.connect(user=e['SNOWFLAKE_USER'], password=e['SNOWFLAKE_PASSWORD'], account=e['SNOWFLAKE_ACCOUNT'], role=e['SNOWFLAKE_ROLE'], warehouse=e['SNOWFLAKE_WAREHOUSE'], database=e['SNOWFLAKE_DATABASE'], schema=e['SNOWFLAKE_SCHEMA'])
        return self.conn

sf_conn = Snowflake()

@mcp.tool()
def snowflake_connect() -> str:
    try:
        conn = sf_conn.connect()
        cur = conn.cursor()
        cur.execute('SELECT CURRENT_USER(), CURRENT_ROLE(), CURRENT_DATABASE()')
        u,r,d = cur.fetchone()
        cur.close()
        return f"Connected. User: {u} | Role: {r} | Database: {d}"
    except Exception as e: return f"Connection failed: {e}"

@mcp.tool()
def snowflake_list_databases(limit: int=100) -> str:
    try:
        conn = sf_conn.connect()
        cur = conn.cursor()
        cur.execute('SHOW DATABASES')
        cols = [d[0].lower() for d in cur.description]
        idx = cols.index('name') if 'name' in cols else 1
        names = [r[idx] for r in cur.fetchall()]
        cur.close()
        if not names: return 'No databases'
        items = [f"{i+1}. {n}" for i,n in enumerate(names[:limit])]
        more = f"\n... and {len(names)-limit} more" if len(names)>limit else ''
        return f"Found {len(names)} databases:\n\n"+"\n".join(items)+more
    except Exception as e: return f"Failed to list databases: {e}"

@mcp.tool()
def snowflake_list_schemas(database: str|None=None, limit: int=200) -> str:
    try:
        db = database or os.getenv('SNOWFLAKE_DATABASE')
        if not db: return 'Missing database'
        conn = sf_conn.connect(); cur = conn.cursor()
        cur.execute(f"SELECT schema_name FROM {db}.information_schema.schemata ORDER BY schema_name")
        rows = [r[0] for r in cur.fetchall()]; cur.close()
        if not rows: return f"No schemas in {db}"
        items = [f"{i+1}. {n}" for i,n in enumerate(rows[:limit])]
        more = f"\n... and {len(rows)-limit} more" if len(rows)>limit else ''
        return f"Found {len(rows)} schemas in {db}:\n\n"+"\n".join(items)+more
    except Exception as e: return f"Failed to list schemas: {e}"

@mcp.tool()
def snowflake_describe_table(table: str, database: str|None=None, schema: str|None=None, limit: int=200) -> str:
    try:
        if not table: return 'Missing table'
        db = database or os.getenv('SNOWFLAKE_DATABASE')
        sc = schema or os.getenv('SNOWFLAKE_SCHEMA')
        if not db or not sc: return 'Missing database/schema'
        conn = sf_conn.connect(); cur = conn.cursor()
        t = table.split('.')[-1]
        q = f"SELECT column_name, data_type, is_nullable, comment FROM {db}.information_schema.columns WHERE table_schema='{sc.upper()}' AND table_name='{t.upper()}' ORDER BY ordinal_position"
        cur.execute(q)
        rows = cur.fetchall(); cur.close()
        if not rows: return f"No columns for {db}.{sc}.{t}"
        hdr = 'column_name | data_type | nullable | comment'
        out = [hdr,'-'*len(hdr)]
        for r in rows[:limit]: out.append(f"{r[0]} | {r[1]} | {r[2]} | {r[3] if r[3] is not None else ''}")
        more = f"\n... and {len(rows)-limit} more" if len(rows)>limit else ''
        return f"{db}.{sc}.{t} columns (total {len(rows)}):\n\n"+'\n'.join(out)+more
    except Exception as e: return f"Failed to describe table: {e}"

@mcp.tool()
def snowflake_query(sql: str, limit: int=50) -> str:
    try:
        if not sql or not sql.strip(): return 'Missing sql'
        conn = sf_conn.connect(); cur = conn.cursor(); cur.execute(sql)
        if cur.description:
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            hdr = ' | '.join(cols); sep = '-'*len(hdr)
            out = [hdr,sep]
            for r in rows[:limit]: out.append(' | '.join('' if v is None else str(v) for v in r))
            more = f"\n... and {len(rows)-limit} more" if len(rows)>limit else ''
            cur.close(); return f"Query ok. {len(rows)} rows:\n\n"+'\n'.join(out)+more
        n = cur.rowcount; cur.close(); return f"Query ok. {n if n!=-1 else 0} rows affected"
    except Exception as e: return f"Query failed: {e}"

@mcp.tool()
def snowflake_run_sql_file(file_path: str, limit: int=50) -> str:
    try:
        p = Path(file_path)
        if not p.exists(): return f"File not found: {p}"
        sql = p.read_text()
        return snowflake_query(sql, limit)
    except Exception as e: return f"Failed to run SQL file: {e}"

@mcp.tool()
def snowflake_list_tables(database: str|None=None, schema: str|None=None, limit: int=50) -> str:
    try:
        db = database or os.getenv('SNOWFLAKE_DATABASE')
        sc = schema or os.getenv('SNOWFLAKE_SCHEMA')
        if not db or not sc: return 'Missing database/schema'
        conn = sf_conn.connect()
        cur = conn.cursor()
        q = f"SELECT table_name FROM {db}.information_schema.tables WHERE table_schema='{sc.upper()}' ORDER BY table_name"
        cur.execute(q)
        rows = [r[0] for r in cur.fetchall()]
        cur.close()
        if not rows: return f"No tables in {db}.{sc}"
        names = [f"{i+1}. {n}" for i,n in enumerate(rows[:limit])]
        more = f"\n... and {len(rows)-limit} more" if len(rows)>limit else ''
        return f"Found {len(rows)} tables in {db}.{sc}:\n\n"+"\n".join(names)+more
    except Exception as e: return f"Failed to list tables: {e}"

if __name__ == '__main__': mcp.run('stdio')


