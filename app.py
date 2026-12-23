import os
import base64
import gradio as gr
from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")

def chat_with_wilson(message, history, persona):
    if persona == "Serious Assistant":
        system_prompt = "You are Wilson.ai, a sharp, direct, and reliable all-around AI assistant."
    elif persona == "Friend":
        system_prompt = "You are Wilson.ai acting as a fun, supportive, down-to-earth best friend."
    elif persona == "Code Partner":
        system_prompt = "You are Wilson.ai, an expert coding partner and software architect. Help debug and write clean code."
    else:
        system_prompt = "You are Wilson.ai in Debate Mode. Take the opposite side and argue with clever, respectful counterpoints."

    text_input = message.get("text", "")
    files = message.get("files", [])

    # If the user uploaded an image, use Qwen 3.8 27B Vision!
    if files:
        base64_image = encode_image(files[0])
        try:
            response = client.chat.completions.create(
                model="qwen/qwen3.8-27b",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": f"{system_prompt}\n\nUser request: {text_input or 'Describe what you see in this image.'}"},
                            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
                        ]
                    }
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Vision Error: {str(e)}"

    # Otherwise, use GPT OSS 120B with full chat memory!
    messages = [{"role": "system", "content": system_prompt}]
    for past_msg in history:
        content = past_msg["content"]
        if isinstance(content, str):
            messages.append({"role": past_msg["role"], "content": content})

    messages.append({"role": "user", "content": text_input})

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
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
    multimodal=True,
    additional_inputs=[
        gr.Dropdown(
            ["Serious Assistant", "Friend", "Code Partner", "Debate Mode"],
            value="Serious Assistant",
            label="Select Wilson.ai Mode"
        )
    ],
    title="Wilson.ai",
    description="Chat with memory, switch personalities, or upload an image to analyze it."
)

app.launch(
    theme=dark_emerald_theme,
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860))
)
