from flask import Flask, Response, jsonify, render_template, request, stream_with_context
from openai import OpenAI
import json
import os

app = Flask(__name__)

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("GROQ_API_KEY is not set. Add your Groq API key before running Lyra.")

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=api_key,
)


def build_chat_settings(messages, mode):
    last_message = messages[-1]["content"] if messages else ""
    lowered_message = last_message.lower()

    creative_keywords = [
        "story",
        "poem",
        "essay",
        "write",
        "lyrics",
        "script",
        "novel",
        "scene",
        "tale",
        "fiction",
        "paragraph",
    ]
    is_creative_request = any(keyword in lowered_message for keyword in creative_keywords)
    is_coder_mode = mode == "coder"

    if is_coder_mode:
        return {
            "system_prompt": (
                "You are a senior software engineer. Provide concise, optimized code solutions. "
                "Always format code using markdown code blocks. Avoid filler."
            ),
            "max_tokens": 2500,
            "temperature": 0.2,
        }

    return {
        "system_prompt": (
            "You are a creative and helpful AI assistant. For stories and other creative writing, "
            "write 4 to 6 paragraphs with detail unless the user asks for something shorter."
            if is_creative_request
            else "You are a helpful AI assistant. Reply clearly and naturally."
        ),
        "max_tokens": 700 if is_creative_request else 180,
        "temperature": 0.7 if is_creative_request else 0.4,
    }


def normalize_messages(payload):
    user_message = payload.get("message", "")
    messages = payload.get("messages", [])
    if not messages and user_message:
        messages = [{"role": "user", "content": user_message}]
    return messages


def build_api_messages(messages, system_prompt):
    api_messages = [{"role": "system", "content": system_prompt}]
    for msg in messages[-16:]:
        role = msg.get("role")
        content = msg.get("content", "")
        if role in {"user", "assistant"} and content:
            api_messages.append({"role": role, "content": content})
    return api_messages


def normalize_error_text(error):
    error_text = str(error)
    if "rate limit" in error_text.lower() or "429" in error_text:
        return "Too many requests right now. Please wait a moment and try again."
    return error_text

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chess")
def chess():
    return render_template("chess.html")

@app.route("/studio")
def studio():
    return render_template("studio.html")

@app.route("/coder")
def coder():
    return render_template("coder.html")

@app.route("/api/generate_image")
def generate_image_proxy():
    import urllib.request
    import urllib.parse
    import random
    
    prompt = request.args.get('prompt', '')
    if not prompt:
        return jsonify({"error": "No prompt provided"}), 400
        
    seed = random.randint(1, 9999999)
    url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?seed={seed}&width=768&height=768&nologo=true"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
    
    try:
        with urllib.request.urlopen(req) as response:
            return Response(response.read(), mimetype="image/jpeg", headers={
                "Cache-Control": "no-cache"
            })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/chat", methods=["POST"])
def chat():
    payload = request.json or {}
    messages = normalize_messages(payload)
    mode = payload.get("mode", "")
    settings = build_chat_settings(messages, mode)
    api_messages = build_api_messages(messages, settings["system_prompt"])

    def generate():
        try:
            stream = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=api_messages,
                temperature=settings["temperature"],
                max_tokens=settings["max_tokens"],
                stream=True,
            )

            for chunk in stream:
                delta = chunk.choices[0].delta.content or ""
                if delta:
                    yield f"data: {json.dumps({'token': delta})}\n\n"

            yield f"data: {json.dumps({'done': True})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': normalize_error_text(e)})}\n\n"

    return Response(stream_with_context(generate()), mimetype="text/event-stream")


@app.route("/chat_sync", methods=["POST"])
def chat_sync():
    payload = request.json or {}
    messages = normalize_messages(payload)
    mode = payload.get("mode", "")
    settings = build_chat_settings(messages, mode)
    api_messages = build_api_messages(messages, settings["system_prompt"])

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=api_messages,
            temperature=settings["temperature"],
            max_tokens=settings["max_tokens"],
            stream=False,
        )
        reply = response.choices[0].message.content or ""
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"error": normalize_error_text(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
