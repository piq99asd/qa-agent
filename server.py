import sqlite3
from pathlib import Path
from mcp.server.mcpserver import MCPServer
from typing import Literal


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
@mcp.tool()
def search_bugs(
    status: Literal["Open", "Closed", "In Progress", "Resolved"] | None = None,
    severity: Literal["Low", "Medium", "High", "Critical"] | None = None,
    component: Literal["Backend", "Safety","Exterior","Comfort","Infotainment","UI","Content"] | None = None,
    keyword: str | None = None,
    created_after: str | None = None,
    created_before: str | None = None,
    limit: int = 10
) -> dict:
    """Gets summary of bugs (default 10) based on the user's request, such as keyword, status, component, severity and date. Use this tool to retrieve all bugs that match specific criteria, for example all closed bugs from last week. Do not use it for a single known bug ID; use get_bug instead."""
    # a) Base query: only the short fields, and WHERE 1=1 so every filter can start with AND
    sql = "SELECT id, title, status, severity, component, created_at FROM bugs WHERE 1=1"
    params = []

    # b) Add each filter ONLY if it was given
    if status:
        sql += " AND status = ?"
        params.append(status)

    if severity:
        sql += " AND severity = ?"
        params.append(severity)

    if component:
        # your turn: same pattern, 2 lines
        sql += " AND component = ?"
        params.append(component)

    if keyword:
        sql += " AND (title LIKE ? OR description LIKE ?)"
        params.append(f"%{keyword}%")
        params.append(f"%{keyword}%")      # the same value again, for the second ?

    if created_after:
        sql += " AND created_at >= ?"         # which comparison? "after or on"
        params.append(created_after)

    if created_before:
        # your turn: 2 lines, the opposite comparison
        sql += " AND created_at <= ?"         # which comparison? "before or on"
        params.append(created_before)

    # c) Sort, newest first (always AFTER the filters)
    sql += " ORDER BY created_at DESC"

    # d) Run the query
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(sql, params)
    rows = cursor.fetchall()                 # many rows, so which fetch?
    conn.close()

    # e) Turn the rows into dicts (list comprehension)
    bugs = [{"id": r[0], "title": r[1], "status": r[2], "severity": r[3],"component": r[4], "created_at": r[5]} for r in rows]

    # f) Return the total plus the limited list
    return {"total": len(bugs), "returned": len(bugs[:limit]), "bugs": bugs[:limit]}
if __name__ == "__main__":
    mcp.run(transport="stdio")