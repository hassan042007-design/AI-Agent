import asyncio
from openai import AsyncOpenAI
from dotenv import load_dotenv
load_dotenv(override=True)

# Use the async client
client = AsyncOpenAI()

async def ask(role: str, instruction: str) -> str:
    """Call LLM with a role-specific instruction"""
    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": f"You are a helpful {role}."},
            {"role": "user", "content": instruction}
        ],
        temperature=0.5
    )
    return response.choices[0].message.content

async def parallel_task(user_request: str) -> str:
    # Subtasks to run concurrently
    tasks = [
        ask("Researcher", f"List 5 key beginner topics for: {user_request}"),
        ask("Curator", f"Suggest 3 free online resources for: {user_request}"),
        ask("Planner", f"Make a 3-day study plan for: {user_request}"),
    ]

    # Run all at once
    results = await asyncio.gather(*tasks)

    # Aggregator: combine outputs
    roles = ["Researcher", "Curator", "Planner"]
    final_answer = "\n\n".join([f"--- {r} ---\n{o}" for r, o in zip(roles, results)])
    return final_answer

# Run the workflow
if __name__ == "__main__":
    answer = asyncio.run(parallel_task("learning SQL basics"))
    print(answer)
