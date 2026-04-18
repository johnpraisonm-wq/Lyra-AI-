Lyra AI

What this is:
Lyra AI is a Flask web app with:
- a main chat page with multi-chat memory
- a chess page with a built-in chess AI
- a studio page for image generation and image adjustments
- a coder page for code-focused conversations

Main files:
- app.py
- templates/index.html
- templates/chess.html
- templates/studio.html
- templates/coder.html

What you need:
- Python installed
- Internet connection
- A Groq API key for chat and coder features

Install packages:
py -m pip install flask openai

Set your Groq API key in PowerShell:
$env:GROQ_API_KEY="your_groq_api_key_here"

Run the app:
cd "C:\Users\Admin\.gemini\antigravity\scratch\LyraAI\Lyra AI"
py app.py

Open in browser:
- Chat: http://127.0.0.1:5000
- Chess: http://127.0.0.1:5000/chess
- Studio: http://127.0.0.1:5000/studio
- Coder: http://127.0.0.1:5000/coder

Notes:
- Do not share your real API key
- Chess and Studio do not require the Groq key for their basic local UI
- Mobile chat uses a simpler sync route for better compatibility
