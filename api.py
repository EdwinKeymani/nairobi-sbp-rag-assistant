from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from app import index_folder, answer_question

app = FastAPI(title="Nairobi County SBP RAG Assistant")


class QueryRequest(BaseModel):
    question: str
    top_k: int = 3


@app.on_event("startup")
def startup_event():
    index_folder()


@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>Nairobi SBP Assistant</title>
        <style>
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body {
                background-color: #141414;
                color: #ececec;
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                min-height: 100vh;
                display: flex;
                flex-direction: column;
            }
            /* Top Navbar */
            header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 16px 32px;
                font-size: 14px;
            }
            .brand {
                display: flex;
                align-items: center;
                gap: 8px;
                font-weight: 600;
                font-size: 16px;
                color: #fff;
            }
            .nav-links {
                display: flex;
                gap: 24px;
                color: #9e9e9e;
            }
            .nav-links a {
                color: inherit;
                text-decoration: none;
                cursor: pointer;
            }
            .nav-links a:hover { color: #fff; }
            .nav-actions {
                display: flex;
                gap: 10px;
            }
            .btn-outline {
                background: transparent;
                border: 1px solid #383838;
                color: #ececec;
                padding: 7px 14px;
                border-radius: 999px;
                font-size: 13px;
                cursor: pointer;
                text-decoration: none;
            }
            .btn-white {
                background: #fff;
                color: #141414;
                border: none;
                padding: 7px 16px;
                border-radius: 999px;
                font-size: 13px;
                font-weight: 600;
                cursor: pointer;
                text-decoration: none;
            }
            /* Main Center Stage */
            main {
                flex: 1;
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                width: 100%;
                max-width: 780px;
                margin: 0 auto;
                padding: 20px;
            }
            #hero h1 {
                font-size: 36px;
                font-weight: 600;
                text-align: center;
                margin-bottom: 24px;
                letter-spacing: -0.5px;
            }
            .pills {
                display: flex;
                flex-wrap: wrap;
                justify-content: center;
                gap: 10px;
                margin-bottom: 32px;
            }
            .pill {
                background: #232323;
                border: 1px solid #303030;
                color: #d4d4d4;
                padding: 8px 14px;
                border-radius: 999px;
                font-size: 13px;
                cursor: pointer;
                transition: background 0.15s;
            }
            .pill:hover { background: #2f2f2f; color: #fff; }
            /* Chat History */
            #chat {
                width: 100%;
                display: none;
                flex-direction: column;
                gap: 18px;
                margin-bottom: 24px;
                max-height: 55vh;
                overflow-y: auto;
                padding-right: 6px;
            }
            .msg {
                line-height: 1.55;
                font-size: 14px;
                white-space: pre-wrap;
            }
            .msg.user {
                align-self: flex-end;
                background: #2a2a2a;
                padding: 10px 16px;
                border-radius: 16px;
                max-width: 80%;
            }
            .msg.bot {
                align-self: flex-start;
                background: #1c1c1c;
                border: 1px solid #2b2b2b;
                padding: 14px 18px;
                border-radius: 16px;
                max-width: 95%;
                color: #dcdcdc;
            }
            /* Input Box */
            .input-box {
                width: 100%;
                background: #222222;
                border: 1px solid #333333;
                border-radius: 18px;
                padding: 14px 16px 12px;
                display: flex;
                flex-direction: column;
                gap: 14px;
            }
            .input-box textarea {
                width: 100%;
                background: transparent;
                border: none;
                outline: none;
                color: #fff;
                font-size: 15px;
                resize: none;
                font-family: inherit;
                min-height: 44px;
            }
            .input-box textarea::placeholder { color: #7a7a7a; }
            .input-toolbar {
                display: flex;
                align-items: center;
                justify-content: space-between;
            }
            .toolbar-left {
                display: flex;
                gap: 8px;
                align-items: center;
            }
            .chip {
                background: #2c2c2c;
                border: 1px solid #3a3a3a;
                color: #b8b8b8;
                padding: 5px 11px;
                border-radius: 999px;
                font-size: 12px;
                display: inline-flex;
                align-items: center;
                gap: 5px;
            }
            .send-btn {
                background: #333333;
                color: #fff;
                border: none;
                padding: 6px 14px;
                border-radius: 999px;
                font-size: 13px;
                font-weight: 500;
                cursor: pointer;
            }
            .send-btn:hover { background: #4a4a4a; }
            footer {
                text-align: center;
                padding: 14px;
                font-size: 12px;
                color: #6b6b6b;
            }
            footer a { color: #8c8c8c; text-decoration: underline; }
        </style>
    </head>
    <body>
        <header>
            <div class="brand">SBP Assistant</div>
            <div class="nav-links">
                <a onclick="resetChat()">New Chat</a>
                <a href="/docs" target="_blank">API Docs</a>
                <a href="https://github.com/EdwinKeymani/nairobi-sbp-rag-assistant" target="_blank">Sources</a>
            </div>
            <div class="nav-actions">
                <a class="btn-outline" href="https://github.com/EdwinKeymani/nairobi-sbp-rag-assistant" target="_blank">GitHub Repo</a>
                <a class="btn-white" href="/docs" target="_blank">Swagger UI</a>
            </div>
        </header>

        <main>
            <div id="hero">
                <h1>What can I help with?</h1>
                <div class="pills">
                    <button class="pill" onclick="quickAsk('Where do I start my Single Business Permit application in Nairobi?')">Where to Start</button>
                    <button class="pill" onclick="quickAsk('What are the 4 steps to obtain a Single Business Permit in the physical procedure?')">4 Application Steps</button>
                    <button class="pill" onclick="quickAsk('What is the application fee separate from the main permit fee?')">Permit Fees</button>
                    <button class="pill" onclick="quickAsk('What information goes into the BR-1 registration form?')">BR-1 Form Details</button>
                    <button class="pill" onclick="quickAsk('Which areas of the BR-1 form should an applicant leave blank?')">Blank Form Areas</button>
                    <button class="pill" onclick="quickAsk('What documents do I need to bring or upload?')">Required Documents</button>
                    <button class="pill" onclick="quickAsk('What is the exact 2026 waiver procedure for a newly registered youth startup in Westlands?')">Test Refusal Gate</button>
                </div>
            </div>

            <div id="chat"></div>

            <form class="input-box" onsubmit="handleSubmit(event)">
                <textarea id="questionInput" placeholder="Ask about Nairobi Single Business Permit..." onkeydown="handleKey(event)"></textarea>
                <div class="input-toolbar">
                    <div class="toolbar-left">
                        <span class="chip">+ Grounded PDFs</span>
                        <span class="chip">eProcedures Kenya</span>
                        <span class="chip">BR-1 Form</span>
                    </div>
                    <button type="submit" class="send-btn">Ask</button>
                </div>
            </form>
        </main>

        <footer>
            Answers are grounded strictly in official Nairobi City County SBP PDFs with source &amp; page citations.
        </footer>

        <script>
            const hero = document.getElementById('hero');
            const chat = document.getElementById('chat');
            const input = document.getElementById('questionInput');

            function resetChat() {
                chat.innerHTML = '';
                chat.style.display = 'none';
                hero.style.display = 'block';
                input.value = '';
            }

            function handleKey(e) {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSubmit(e);
                }
            }

            function quickAsk(q) {
                input.value = q;
                handleSubmit(new Event('submit'));
            }

            async function handleSubmit(e) {
                e.preventDefault();
                const q = input.value.trim();
                if (!q) return;

                hero.style.display = 'none';
                chat.style.display = 'flex';
                input.value = '';

                const userMsg = document.createElement('div');
                userMsg.className = 'msg user';
                userMsg.textContent = q;
                chat.appendChild(userMsg);

                const botMsg = document.createElement('div');
                botMsg.className = 'msg bot';
                botMsg.textContent = 'Searching official sources...';
                chat.appendChild(botMsg);
                chat.scrollTop = chat.scrollHeight;

                try {
                    const res = await fetch('/ask', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ question: q })
                    });
                    const data = await res.json();
                    botMsg.textContent = data.answer;
                } catch (err) {
                    botMsg.textContent = 'Error connecting to the assistant API.';
                }
                chat.scrollTop = chat.scrollHeight;
            }
        </script>
    </body>
    </html>
    """


@app.post("/ask")
def ask_sbp(req: QueryRequest):
    return {
        "question": req.question,
        "answer": answer_question(req.question, top_k=req.top_k),
    }
