from groq import Groq
from dotenv import load_dotenv
load_dotenv(override=True)
import os


groq = os.getenv("Groq_API_KEY")
client = Groq(api_key=groq)

def router(user_input: str) -> str:
    # Step 1: classify the input (simple rules here, could also use an LLM)
    if user_input.lower().startswith("math"):
        route = "math"

    elif user_input.lower().startswith("translate"):
        route = "translate"

    else:
        route = "general"

    # Step 2: send to the right LLM "persona"
    if route == "math":
        prompt = f"You are a math teacher. Solve clearly: {user_input}"
    elif route == "translate":
        text = user_input.split("translate:",1)[1].strip()
        prompt = f"You are a translator. Translate this to Arabic: {text}"
    else:
        prompt = f"You are a creative writer. Answer: {user_input}"

    # Call groqAI for the chosen route
    resp = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role":"user","content":prompt}]
    )
    return resp.choices[0].message.content

# Test each route
print(router("math: What is 12 * 7?"))
print("\n\n")
print(router("translate: Good evening, how are you?"))
print("\n\n")
print(router("write me a short motivational quote about learning"))
print("\n\n")
# 2:38:42