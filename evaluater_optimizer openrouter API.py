import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv(override=True)

# Same OpenAI SDK/framework — just pointed at OpenRouter's OpenAI-compatible
# endpoint with an OpenRouter API key instead of an OpenAI one.
client = OpenAI(
    api_key=os.environ.get("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

def generator(user_prompt):
    response = client.chat.completions.create(
        model="nvidia/nemotron-3-ultra-550b-a55b:free",  # auto-router: always resolves to a currently-free model
        messages=[
            {"role": "system", "content": "You are a creative assistant."},
            {"role": "user", "content": f" in 4 sentences achieve {user_prompt}."}
        ]
    )
    return response.choices[0].message.content
def evaluator(generator_output):
    resp = client.chat.completions.create(
        model="nvidia/nemotron-3-ultra-550b-a55b:free",  # auto-router: always resolves to a currently-free model
        messages=[
            {"role": "system", "content": "You are a strict reviewer. You work for a marketing company so every output should be attractive and funny."},
            {"role": "user", "content": f"Review this text. Reply only in JSON with fields ok (true/false) and feedback.\n\n{generator_output}"}

        ]
    )
    result = resp.choices[0].message.content.strip()

    ok = "true" in result.lower()
 
    return {"ok": ok, "feedback": result}


def optimizer(generator_output, evaluator_feedback):
    resp = client.chat.completions.create(
        model="nvidia/nemotron-3-ultra-550b-a55b:free",  # auto-router: always resolves to a currently-free model
        messages=[
            {"role": "system", "content": f"Revise the text using this feedback: {evaluator_feedback}"},
            {"role": "user", "content": generator_output}
        ]
    )
    return resp.choices[0].message.content.strip()

def evaluator_optimizer(user_prompt, max_loops=3):
    generator_output = generator(user_prompt)

    for i in range(max_loops):
        print(f"\n--- Attempt {i+1} ---\n{generator_output}\n")
        evaluation = evaluator(generator_output)
        print("Evaluator says:", evaluation)

        if evaluation["ok"]:
            print("\n✅ Approved by reviewer")
            return generator_output
        else:
            generator_output = optimizer(generator_output, evaluation["feedback"])

    print("\n⚠️ Max loops reached, returning last draft")
    return generator_output  # fixed: original referenced an undefined `draft`

final_output = evaluator_optimizer("I want Digital Marketing strategy")
# final_output = evaluator_optimizer(input("Enter your prompt: "))
# final_output = evaluator_optimizer("I want make Marketing strategy to my skills in AI agent and make chat bot for systems ")
print("\n=== FINAL OUTPUT ===\n", final_output)