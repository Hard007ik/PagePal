# 🧠 PagePal - AI Chatbot Chrome Extension

**PagePal** is an AI-powered Chrome extension that can summarize, understand, and answer questions based on the content of the webpage you're currently visiting.  
It uses **Gemini** for LLM-based reasoning and **Tavily** for intelligent web search integration.

---

## 🚀 Features
- 🤖 Intelligent chatbot powered by Gemini AI  
- 🔍 Uses Tavily API for web-enhanced responses  
- 🧩 Context-aware chat — understands current webpage content  
- 💬 Works directly in a Chrome side panel  
- ⚡ FastAPI backend for seamless processing  

---

## 🧰 Setup Instructions

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/your-username/PagePal.git
cd PagePal
```

### 2️⃣ Install Dependencies

Make sure you have Python 3.9+ installed, then run:

```bash
pip install -r requirements.txt
```

### 3️⃣ Add API Keys

Create a `.env` file in the project root and add your keys:

```bash
GEMINI_API_KEY=your_gemini_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

### 4️⃣ Run the Backend Server

Start the FastAPI server using:

```bash
uvicorn main:app --reload
```

The backend will now be live at:

```
http://127.0.0.1:8000
```

### 5️⃣ Load the Chrome Extension

1. Open **Google Chrome**
2. Go to `chrome://extensions/`
3. Enable **Developer Mode** (top right corner)
4. Click **Load unpacked**
5. Select your extension folder (the one containing `manifest.json`)

---

## 💡 Usage

1. Visit any webpage (e.g., a Wikipedia article).
2. Click the **PagePal extension icon** on the toolbar.
3. The **AI side panel** will open.
4. Ask questions about the current webpage — PagePal will use RAG and web search for accurate answers.

> 💬 If you switch tabs or open a new webpage, simply click the extension icon again to refresh the page context.

---

## 🎥 Example (How to Paste a Video in README)

To embed a demonstration video or screen recording in your README:

```markdown
### 🎬 Demo Video

https://github.com/your-username/PagePal/video.mp4
```

---

## 🧑‍💻 Tech Stack

* **Frontend:** HTML, CSS, JavaScript (Chrome Extension)
* **Backend:** FastAPI, LangChain
* **AI Models:** Gemini API
* **Web Search:** Tavily API

---

## 📜 License

This project is licensed under the **MIT License**.

---

**Developed with ❤️ by [Hard007ik]**
