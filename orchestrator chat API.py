import asyncio
from openai import AsyncOpenAI
from dotenv import load_dotenv
load_dotenv(override=True)

client = AsyncOpenAI()

# Orchestrator: break the task into 3 subtasks
async def orchestrator(task: str):
    resp = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role":"system","content":"Break this task into exactly 3 subtasks."},
            {"role":"user","content":task}
        ],
        temperature=0.3
    )
    steps = resp.choices[0].message.content.split("\n")
    # keep only non-empty lines
    return [s.strip(" .") for s in steps if s.strip()][:3]

# Worker: execute one subtask
async def worker(subtask: str):
    resp = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":f"Do this subtask in 3–4 sentences: {subtask}"}],
        temperature=0.5
    )
    return resp.choices[0].message.content

# Synthesizer: combine results
async def synthesizer(results: list):
    joined = "\n".join(results)
    resp = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role":"user","content":f"Combine these into a single short guide:\n{joined}"}],
        temperature=0.4
    )
    return resp.choices[0].message.content

# Full pipeline
async def orchestrator_worker(task: str):
    subtasks = await orchestrator(task)
    print("SUBTASKS:", subtasks, "\n")

    # Run workers in parallel
    results = await asyncio.gather(*(worker(s) for s in subtasks))

    # Synthesize into final output
    final = await synthesizer(results)
    return final

# --- Run in Jupyter/Colab ---
answer = asyncio.run(orchestrator_worker("Write a short beginner guide to SQL"))
print("\nFINAL ANSWER:\n", answer)
