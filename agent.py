import sqlite3
import os
from dotenv import load_dotenv
from openai import OpenAI
import json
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
    }
]
#3	Send the question and tools to the model
messages = [{"role": "user", "content": "Hello!"}]

response = client.chat.completions.create(
    model=MODEL,
    messages=messages,
    tools=tools,
)
message = response.choices[0].message

#4	If the model asks for a tool, run it and send the result back
MAX_STEPS = 5
step = 0 
while message.tool_calls and step < MAX_STEPS:
    step= step +1
    messages.append(message)
    for tool_call in message.tool_calls:
        args=json.loads(tool_call.function.arguments)
        print (f" [step{step}] calling {tool_call.function.name} with {args}")
        result = get_bug(args["bug_id"])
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

   

# 5. Print the final answer
print(message.content)
#5	Print the final answer
