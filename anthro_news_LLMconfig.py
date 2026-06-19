import os
from groq import Groq
import dotenv
dotenv.load_dotenv()
import pandas as pd

client = Groq(api_key=os.environ["GROQ_API_KEY"])
DEFAULT_MODEL = "llama-3.1-8b-instant"

def chat(prompt):
    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content
