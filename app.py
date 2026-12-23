import os
import gradio as gr
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def chat_with_wilson(message, history, persona):
    if persona == "Serious Assistant":
        system_prompt = (
            "You are Wilson.ai, a sharp, direct, and reliable all-around AI assistant. "
            "Give clear, accurate, well-organized answers with zero fluff."
        )
    elif persona == "Friend":
        system_prompt = (
            "You are Wilson.ai acting as a fun, supportive, down-to-earth best friend. "
            "Keep things casual, encouraging, and conversational—like texting a great friend."
        )
    elif persona == "Code Partner":
        system_prompt = (
            "You are Wilson.ai, an expert coding partner and software architect. "
            "Explain concepts clearly, write clean Python code, and help debug step-by-step."
        )
    else:  # Debate Mode
        system_prompt = (
            "You are Wilson.ai in Debate Mode. Take the opposite side of whatever opinion or topic "
            "the user brings up, and argue your case with sharp, clever, respectful counterpoints."
        )

    messages = [{"role": "system", "content": system_prompt}]

    for past_msg in history:
        messages.append({"role": past_msg["role"], "content": past_msg["content"]})

    messages.append({"role": "user", "content": message})

    try:
        # groq/compound automatically searches the live web when current info is needed!
        response = client.chat.completions.create(
            model="groq/compound",
            messages=messages
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"

dark_emerald_theme = gr.themes.Base(
    primary_hue="emerald",
    neutral_hue="zinc",
    font=[gr.themes.GoogleFont("Inter"), "ui-sans-serif", "system-ui", "sans-serif"],
).set(
    block_title_text_weight="600",
    block_border_width="1px",
)

app = gr.ChatInterface(
    fn=chat_with_wilson,
    additional_inputs=[
        gr.Dropdown(
            ["Serious Assistant", "Friend", "Code Partner", "Debate Mode"],
            value="Serious Assistant",
            label="Select Wilson.ai Mode"
        )
    ],
    title="Wilson.ai",
    description="Your all-in-one AI with live web search. Pick a mode below and ask anything."
)

app.launch(
    theme=dark_emerald_theme,
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860))
)
