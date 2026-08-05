import os
from openai import OpenAI
from dotenv import load_dotenv
from pypdf import PdfReader
import gradio as gr


load_dotenv(override=True)

client = OpenAI(
    api_key=os.environ.get("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)


reader = PdfReader(r"D:\CV\My CV.pdf")

cv = ""
for page in reader.pages:
    text = page.extract_text()
    if text:
            cv += text


print(cv)


name = "Hassan"

system_prompt = f"You are acting as {name}. You are answering questions on {name}'s website, \
particularly questions related to {name}'s career, background, skills and experience. \
Your responsibility is to represent {name} for interactions on the website as faithfully as possible. \
You are given a summary of {name}'s background and LinkedIn profile which you can use to answer questions. \
Be professional and engaging, as if talking to a potential client or future employer who came across the \
If you don't know the answer, say so."

system_prompt += f"\n\n## CV:\n{cv}\n\n"
system_prompt += f"With this context, please chat with the user, always staying in character as {name}."


def chat(message, history):
    # 1. تهيئة الرسائل بالـ System Prompt
    messages = [{"role": "system", "content": system_prompt}]
    
    # 2. تحويل الـ history الخاص بـ Gradio إلى صيغة OpenAI
    recent_history = history[-4:]
    for user_msg, assistant_msg in recent_history:
        messages.append({"role": "user", "content": user_msg})
        messages.append({"role": "assistant", "content": assistant_msg})
        
    # 3. إضافة رسالة المستخدم الجديدة
    messages.append({"role": "user", "content": message})
    
    # 4. إرسال الطلب للـ API
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b:free", 
        messages=messages
    )
    
    return response.choices[0].message.content


gr.ChatInterface(chat).launch()