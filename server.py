import sqlite3
from pathlib import Path
from mcp.server.mcpserver import MCPServer

# Always find bugs.db next to this file, no matter where the server is started from
DB_PATH = Path(__file__).parent / "bugs.db"

mcp = MCPServer("qa-assistant", description="A QA assistant that can answer questions about bugs in a bug tracker.")

@mcp.tool()
def get_bug(bug_id: int) -> dict:
    """    Get all details of ONE bug by its numeric ID. Use when the user mentions a specific bug number."""      # your Step 1 description: what it does and when to use it
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title,description,status,severity,component,created_at FROM bugs WHERE id=?",(bug_id,))
    row= cursor.fetchone()
    conn.close()
    if row is None:
        return {"error": f"BUG {bug_id} not found"}
    return {"id": row[0], "title": row[1], "description": row[2], "status": row[3], "severity": row[4], "component":row[5], "created_at": row [6]}
if __name__ == "__main__":
    mcp.run(transport="stdio")