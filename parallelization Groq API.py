import asyncio
import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

# Groq client
client = AsyncOpenAI(
    api_key=os.getenv("Groq_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)


async def ask(role, instruction) -> str:
    """Call Groq LLM with a role-specific instruction"""

    response = await client.chat.completions.create(
        model="llama-3.3-70b-versatile",   # أو أي موديل متاح في Groq
        messages=[
            {
                "role": "system",
                "content": f"You are a helpful {role}."
            },
            {
                "role": "user",
                "content": instruction
            }
        ],
        temperature=0.5,
        max_tokens=1024
    )

    return response.choices[0].message.content


async def parallel_task(user_request: str) -> str:
    tasks = [
        ask("Researcher", f"List 5 key beginner topics for: {user_request}"),
        ask("Curator", f"Suggest 3 free online resources for: {user_request}"),
        ask("Planner", f"Make a 3-day study plan for: {user_request}")
    ]

    results = await asyncio.gather(*tasks)

    roles = ["Researcher", "Curator", "Planner"]

    final_answer = "\n\n".join(
        f"--- {role} ---\n{result}"
        for role, result in zip(roles, results)
    )

    return final_answer


if __name__ == "__main__":
    answer = asyncio.run(parallel_task("learning SQL basics"))
    print(answer)