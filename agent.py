import sqlite3
import os
from dotenv import load_dotenv
from openai import OpenAI
import json
from datetime import date

load_dotenv()
client = OpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key=os.environ["GEMINI_API_KEY"],
)
MODEL = "models/gemini-3.1-flash-lite"
#1	The get_bug function (plain Python, no AI yet)
def get_bug(bug_id):
    conn = sqlite3.connect("bugs.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, title,description,status,severity,component,created_at FROM bugs WHERE id=?",(bug_id,))
    row= cursor.fetchone()
    conn.close()
    if row is None:
        return {"error": f"BUG {bug_id} not found"}
    return {"id": row[0], "title": row[1], "description": row[2], "status": row[3], "severity": row[4], "component":row[5], "created_at": row [6]}
def search_bugs(status=None, severity=None, component=None, keyword=None,created_after=None, created_before=None, limit=10):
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
    conn = sqlite3.connect("bugs.db")
    cursor = conn.cursor()
    cursor.execute(sql, params)
    rows = cursor.fetchall()                 # many rows, so which fetch?
    conn.close()

    # e) Turn the rows into dicts (list comprehension)
    bugs = [{"id": r[0], "title": r[1], "status": r[2], "severity": r[3],"component": r[4], "created_at": r[5]} for r in rows]

    # f) Return the total plus the limited list
    return {"total": len(bugs), "returned": len(bugs[:limit]), "bugs": bugs[:limit]}
#2	Describe the tool for the LLM
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_bug",
            "description": "Get all details of ONE bug by its numeric ID. Use when the user mentions a specific bug number.",
            "parameters": {
                "type": "object",
                "properties": {
                    "bug_id": {
                        "type": "integer",
                        "description": "The bug's numeric ID e.g. 12"
                    }
                },
                "required": ["bug_id"]
            }
        }
    } ,
    {
        "type": "function",
        "function": {
            "name": "search_bugs",
            "description": "Gets summary of bugs (default 10) based on the user's request, such as keyword, status, component, severity and date. Use this tool to retrieve all bugs that match specific criteria, for example all closed bugs from last week. Do not use it for a single known bug ID; use get_bug instead.",
            "parameters": {
                "type": "object",
                "properties": {
                    "status":    {"type": "string", "enum": ["Open", "In Progress", "Resolved", "Closed"]},
                    "severity":  {"type": "string", "enum": ["Low", "Medium", "High", "Critical"]},
                    "component": {"type": "string", "enum": ["UI", "Backend", "Content", "Safety","Infotainment","Comfort","Exterior"]},
                    "keyword":   {"type": "string", "description": "Partial text to search in title and description, e.g. 'bluetooth'"},
                    "created_after":  {"type": "string", "description": "YYYY-MM-DD format, e.g. 2026-12-02"},
                    "created_before": {"type": "string", "description": "YYYY-MM-DD format, e.g. 2026-12-31"},
                    "limit":     {"type": "integer", "description": "Max bugs to return, default 10"}
                },
                "required": []                 # all optional
            }
        }
    }
]
#3	Send the question and tools to the model
messages = [ {"role": "system",
    "content": f"You are a QA assistant for a bug tracker. Today is {date.today()}. "
    "Always use the tools to answer; never invent bug data.",} ]  

MAX_STEPS = 5
available_functions = {
    "get_bug": get_bug,
    "search_bugs": search_bugs,
}
while True:
    user_input = input("You: ")
    if user_input.lower() in ("exit", "quit"):
        break

    messages.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(model=MODEL, messages=messages, tools=tools)
    message = response.choices[0].message

#4	If the model asks for a tool, run it and send the result back

    
    step = 0
    while message.tool_calls and step < MAX_STEPS:
        
        step= step +1
        messages.append(message)
        for tool_call in message.tool_calls:
            args=json.loads(tool_call.function.arguments)
            print (f" [step{step}] calling {tool_call.function.name} with {args}")
            name = tool_call.function.name                                 
            if name in available_functions:                                
                result = available_functions[name](**args)                  
            else:                                                           
                result = {"error": f"Unknown tool: {name}"}                 
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result),
            })
        response = client.chat.completions.create(   
            model=MODEL,
            messages=messages,
            tools=tools,
            )
        message = response.choices[0].message 

   

#  5. Print the final answer
    messages.append(message)
    print("Agent:", message.content)

