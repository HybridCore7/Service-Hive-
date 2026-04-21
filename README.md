# AutoStream – Social-to-Lead AI Agent 🎬

An AI-powered conversational agent built for **AutoStream**, a SaaS product providing automated video editing tools for content creators. The agent understands user intent, answers product questions via RAG, and captures qualified leads through an agentic workflow.

---

## 🚀 How to Run Locally

### Prerequisites
- Python 3.9+
- A [Groq API Key](https://console.groq.com/keys) (for high-speed LLM inference)
- A [Google AI Studio](https://aistudio.google.com/app/apikey) API key (for Gemini Vector Embeddings)

### Setup

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/autostream-agent.git
cd autostream-agent

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate      # Linux/macOS
# venv\Scripts\activate       # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set your API keys
#    Create a .env file from the example
cp .env.example .env
#    Then edit .env and paste your GROQ_API_KEY and GOOGLE_API_KEY
```

```env
# .env Example
GROQ_API_KEY=your_groq_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
```

```bash
# 5. Run the Streamlit app
streamlit run app.py

# 6. (Alternative) Run in CLI mode
python agent.py
```

The app will open automatically at `http://localhost:8501`.

---

## 🎨 UI/UX Design

The web interface is built using **Streamlit** but heavily customized with CSS to break away from the default rigid look. We implemented a **minimalist, charcoal-dark design language** highly inspired by leading LLM interfaces like ChatGPT and Ollama Web UI. 
- Custom sidebar navigation with interactive items.
- Suggestion interaction cards mapped to a clean 2x2 grid.
- Pure textual interface: user prompts appear as modern right-aligned floating dark bubbles, and agent responses are presented as left-aligned clean plaintext. No emojis, no intrusive borders.

---

## 🏗️ Architecture Explanation

This agent is built with **LangGraph**, a library for creating stateful, multi-step agent workflows as directed graphs. LangGraph was chosen over alternatives like AutoGen because it provides:

1. **Explicit control flow** – Each step (intent classification → routing → response generation) is a discrete node in a `StateGraph`, making the decision process transparent and debuggable.
2. **Built-in state management** – LangGraph's `MemorySaver` checkpointer persists conversation state across turns without manual session tracking. The `AgentState` TypedDict carries the full message history and current classified intent through every node.
3. **Deterministic routing** – A conditional edge inspects the classified intent and deterministically routes to the correct handler (greeting, RAG, or lead capture), unlike free-form chain-of-thought agents that can behave unpredictably.

The **RAG pipeline** uses Google's `gemini-embedding-001` model to embed chunks of a local Markdown knowledge base into an `InMemoryVectorStore`. At query time, the top-3 most relevant chunks are retrieved and injected into the system prompt, ensuring the LLM answers from verified product data rather than hallucinating.

For **lead capture**, the agent uses structured output extraction (`LeadInfo` Pydantic model) to parse the conversation for name, email, and platform. Only when all three fields are confirmed does it invoke `mock_lead_capture()`, preventing premature tool execution.

---

## 📁 Project Structure

```
├── agent.py           # LangGraph agent – nodes, edges, routing, tools
├── app.py             # Streamlit chat UI
├── knowledge.md       # AutoStream knowledge base (pricing, features, policies)
├── rag.py             # RAG pipeline – load, chunk, embed, retrieve
├── schemas.py         # Pydantic models and LangGraph state definition
├── requirements.txt   # Python dependencies
├── .env.example       # Environment variable template
└── README.md          # This file
```

---

## 🔄 Conversation Flow

```
User: "Hi, tell me about your pricing."
  → Intent: greeting / product_inquiry
  → Agent retrieves pricing from knowledge base via RAG
  → Agent responds with accurate plan details

User: "That sounds good, I want to try the Pro plan."
  → Intent: high_intent_lead
  → Agent asks for: Name, Email, Platform

User: "I'm Alex, alex@email.com, YouTube"
  → Intent: high_intent_lead (continued)
  → Agent extracts all 3 fields
  → Calls mock_lead_capture("Alex", "alex@email.com", "YouTube")
  → Confirms lead capture to user
```

---

## 📱 WhatsApp Deployment via Webhooks

To deploy this agent on WhatsApp, the following approach would be used:

### 1. WhatsApp Business API Setup
Register with the **WhatsApp Business API** (via Meta's Cloud API or a BSP like Twilio/MessageBird). This provides a webhook URL and an API token for sending/receiving messages.

### 2. Webhook Receiver (Incoming Messages)
Deploy a lightweight web server (e.g., FastAPI or Flask) that exposes a `POST /webhook` endpoint. WhatsApp sends incoming user messages to this endpoint as JSON payloads containing the sender's phone number and message text.

```python
@app.post("/webhook")
async def handle_message(request: Request):
    data = await request.json()
    sender = data["entry"][0]["changes"][0]["value"]["messages"][0]["from"]
    text = data["entry"][0]["changes"][0]["value"]["messages"][0]["text"]["body"]
    
    # Use the sender's phone number as the thread_id for session persistence
    response = chat(text, thread_id=sender)
    
    # Send reply back via WhatsApp API
    send_whatsapp_message(sender, response)
```

### 3. Outgoing Messages
Use the WhatsApp Cloud API's `POST /v17.0/{phone_number_id}/messages` endpoint to send the agent's response back to the user.

### 4. State Persistence
Replace `MemorySaver` (in-memory) with a persistent checkpointer (e.g., Redis or PostgreSQL) so conversation state survives server restarts. The sender's phone number serves as the unique `thread_id`.

### 5. Deployment
Host the webhook server on a cloud platform (AWS, GCP, Railway) with HTTPS. Register the public URL with Meta's webhook configuration page. Use environment variables for all secrets.

---

## 🧪 Tech Stack

| Component         | Technology                    |
|--------------------|-------------------------------|
| Language           | Python 3.9+                   |
| Agent Framework    | LangGraph                     |
| LLM Inference      | Groq (`llama-3.3-70b-versatile`) |
| Embeddings         | Google (`gemini-embedding-001`) |
| RAG Vector Store   | LangChain InMemoryVectorStore |
| UI                 | Streamlit (Custom ChatGPT/Ollama Dark Theme) |
| State Management   | LangGraph MemorySaver         |

---

## 📝 License

This project was built as part of the ServiceHive Inflx ML Intern assignment.
