def say_Hello(name):
    print(f"{name}")
    return(f"Hello {name}")   

# print(say_Hello("Hassan"))


import gradio as gr

# gr.Interface(fn=say_Hello, inputs="textbox", outputs="textbox",flagging_mode="never").launch(share=True)



import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv(override=True)

client = OpenAI(
    api_key=os.environ.get("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

def reply(user_prompt):
    response = client.chat.completions.create(
        model="nvidia/nemotron-3-ultra-550b-a55b:free",  # auto-router: always resolves to a currently-free model
        messages=[
            {"role": "system", "content": "You are a creative assistant."},
            {"role": "user", "content": f" {user_prompt}."}
        ]
    )
    return response.choices[0].message.content

gr.Interface(fn=reply, inputs="textbox", outputs="textbox",flagging_mode="auto").launch()
