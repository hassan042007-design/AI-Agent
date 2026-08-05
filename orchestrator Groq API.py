import os
import asyncio
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

# Groq Client
client = AsyncOpenAI(
    api_key=os.getenv("Groq_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

# اختر أي موديل متاح في Groq
MODEL = "llama-3.3-70b-versatile"
# أو:
# MODEL = "llama-3.1-8b-instant"


# ----------------------------
# Orchestrator
# ----------------------------
async def orchestrator(task):
    resp = await client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "Break this task into exactly 3 subtasks."
            },
            {
                "role": "user",
                "content": task
            }
        ],
        max_tokens=300,
        temperature=0.3,
    )

    steps = resp.choices[0].message.content.split("\n")

    return [s.strip(" .") for s in steps if s.strip()][:3]


# ----------------------------
# Worker
# ----------------------------
async def worker(subtask):
    resp = await client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": f"Do this subtask in 3-4 sentences:\n{subtask}"
            }
        ],
        max_tokens=300,
        temperature=0.5
    )

    return resp.choices[0].message.content


# ----------------------------
# Synthesizer
# ----------------------------
async def synthesizer(results: list):
    joined = "\n".join(results)

    resp = await client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": f"Combine these into a single short guide:\n\n{joined}"
            }
        ],
        max_tokens=600,
        temperature=0.3
    )

    return resp.choices[0].message.content


# ----------------------------
# Full Pipeline
# ----------------------------
async def orchestrator_worker(task):
    subtasks = await orchestrator(task)

    print("SUBTASKS:")
    for i, step in enumerate(subtasks, 1):
        print(f"{i}. {step}")

    print()

    # Execute workers in parallel
    results = await asyncio.gather(
        *(worker(step) for step in subtasks)
    )

    final = await synthesizer(results)

    return final


# ----------------------------
# Run
# ----------------------------
if __name__ == "__main__":
    answer = asyncio.run(
        orchestrator_worker(
            "Write a short beginner guide to AWS Machine Learning services"
        )
    )

    print("\nFINAL ANSWER:\n")
    print(answer)
    # 3:8:00