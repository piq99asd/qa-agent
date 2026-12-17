import os
import json
import anyio
from datetime import date
from dotenv import load_dotenv
from openai import OpenAI
from mcp import Client, StdioServerParameters
from mcp.types import TextContent

load_dotenv()
llm = OpenAI(                                    # the Gemini client (renamed from "client")
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key=os.environ["GEMINI_API_KEY"],
)
MODEL = "models/gemini-3.1-flash-lite"
MAX_STEPS = 5
server = StdioServerParameters(command="uv", args=["run", "server.py"])
LEARN_URL = "https://learn.microsoft.com/api/mcp"



def to_openai_tool(tool):
    """Repackage one MCP tool definition into the OpenAI 'tools' format."""
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.input_schema
        },
    }


def result_to_text(call):
    """Turn an MCP tool result into one text for the LLM; mark failures clearly."""
    texts = [block.text for block in call.content if isinstance(block, TextContent)]
    text = "\n".join(texts)
    if call.is_error:
        return "ERROR: " + text
    return text


async def main():
    async with Client(server) as bugs, Client(LEARN_URL) as learn:
        tools = []
        tool_owner = {}                          # tool name → the client that owns it

        for owner in (bugs, learn):              # ask EACH server for its tools
            result = await owner.list_tools()
            for t in result.tools:
                tools.append(to_openai_tool(t))
                tool_owner[t.name] = owner       # remember who owns this tool

        messages = [{"role": "system", "content": f"You are a QA assistant for a bug tracker. Today is {date.today()}. Always use the tools to answer; never invent bug data. For questions about Microsoft or Azure technology, use the Microsoft docs tools and mention the source.When the user mentions a bug number, look it up with get_bug before answering."}]
        while True:
            user_input = await anyio.to_thread.run_sync(input, "You: ")
            if user_input.lower() in ("exit", "quit"):
                break

            messages.append({"role": "user", "content": user_input})
            print("[Calling LLM...]")
            response = llm.chat.completions.create(model=MODEL, messages=messages, tools=tools)
            message = response.choices[0].message
            step = 0
            while message.tool_calls and step < MAX_STEPS:
                
                step= step +1
                messages.append(message)
                for tool_call in message.tool_calls:
                    args=json.loads(tool_call.function.arguments)
                    print (f" [step{step}] calling {tool_call.function.name} with {args}")
                    name = tool_call.function.name
                    owner = tool_owner.get(name)           # .get() returns None if the name isn't there
                    if owner is None:
                        content = f"ERROR: Unknown tool: {name}"     # guardrail, like in Step 2
                    else:
                        call = await owner.call_tool(name, args)
                        content = result_to_text(call)                                          
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": content,
                    })
                print("[Calling LLM again with tool results...]")    
                response = llm.chat.completions.create(   
                    model=MODEL,
                    messages=messages,
                    tools=tools,
                    )
                message = response.choices[0].message 
            messages.append(message)
            print("Agent:", message.content)



if __name__ == "__main__":
    anyio.run(main)