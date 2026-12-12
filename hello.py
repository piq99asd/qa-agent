import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    api_key=os.environ["GEMINI_API_KEY"],
)

resp = client.chat.completions.create(
    model="models/gemini-3.1-flash-lite",
    messages=[{"role": "user", "content": "Say hello to a QA engineer."}],
)
print(resp.choices[0].message.content)