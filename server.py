import sqlite3
from pathlib import Path
from mcp.server.mcpserver import MCPServer
from typing import Literal,Annotated, get_args
from pydantic import Field
from mcp.server.mcpserver.exceptions import ToolError
import json





# Always find bugs.db next to this file, no matter where the server is started from
DB_PATH = Path(__file__).parent / "bugs.db"
Status = Literal["Open", "In Progress", "Resolved", "Closed"]
Severity = Literal["Low", "Medium", "High", "Critical"]
Component = Literal["UI", "Backend", "Content", "Safety", "Infotainment", "Comfort", "Exterior"]
mcp = MCPServer("qa-assistant", description="A QA assistant that can answer questions about bugs in a bug tracker.")

@mcp.tool()
def get_bug(bug_id: Annotated[int, Field(description="The bug's numeric ID, e.g. 12")]) -> dict:
    """    Get all details of ONE bug by its numeric ID. Use when the user mentions a specific bug number."""      # your Step 1 description: what it does and when to use it
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title,description,status,severity,component,created_at FROM bugs WHERE id=?",(bug_id,))
    row= cursor.fetchone()
    conn.close()
    if row is None:
        raise ToolError(f"BUG {bug_id} not found")
    
    return {"id": row[0], "title": row[1], "description": row[2], "status": row[3], "severity": row[4], "component":row[5], "created_at": row [6]}
@mcp.tool()
def search_bugs(
    status: Status | None = None,
    severity: Severity | None = None,
    component: Component | None = None,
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
@mcp.tool()
def add_comment(
    bug_id: int,
    comment: Annotated[str, Field(min_length=1, max_length=1000, description="The comment text")],
) -> dict:
    """Enables the user to add a comment on the bug specified. WARNING: ID of the bug that the user wants to leave a comment on must be existent and the ticket must not be Closed. No Closed bugs can be updated. Only call this when the user explicitly asked for a comment; first show the bug ID and the exact comment text to the user and get a "yes" as an answer"""     # your Step 1 description: it CHANGES data, only when the user explicitly asks, confirm first, not for Closed bugs

    if not comment.strip():                      # only spaces? min_length doesn't catch "   "
        raise ToolError("Comment can't be empty.")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")

    # Rule 1: the bug must exist
    cursor.execute("SELECT status FROM bugs WHERE id = ?", (bug_id,))
    row = cursor.fetchone()
    if row is None:
        conn.close()
        raise ToolError(f"Bug {bug_id} not found.")

    # Rule 2: no comments on Closed bugs
    if row[0] == "Closed":
        conn.close()
        raise ToolError(f"Bug {bug_id} is Closed; comments are not allowed.")

    # Write it. The author is fixed for now; in Step 5 it will come from the user's login.
    cursor.execute(
        "INSERT INTO comments (bug_id, text, author) VALUES (?, ?, ?)",
        (bug_id, comment.strip(), "qa-agent"),
    )
    comment_id = cursor.lastrowid               # the id SQLite just gave the new comment
    conn.commit()                                # save! (remember the commit lesson)
    conn.close()
    return {"comment_id": comment_id, "bug_id": bug_id}
ALLOWED_VALUES = {
    "status": list(get_args(Status)),
    "severity": list(get_args(Severity)),
    "component": list(get_args(Component)),
}

@mcp.resource("bugs://allowed-values")
def allowed_values() -> str:
    """The allowed status, severity and component values in the bug tracker."""
    return json.dumps(ALLOWED_VALUES)
if __name__ == "__main__":
    mcp.run(transport="stdio")