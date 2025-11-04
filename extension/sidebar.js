// What: Client-side logic for the chat UI.
// 1. "Pulls" context on load
// 2. "Listens" for new "push" context from background
// 3. Sends context to /ingest endpoint.
// 4. Sends user questions + a conversation_id to /ask endpoint.
// 5. Renders the conversation in the chat window.

document.addEventListener("DOMContentLoaded", () => {
  const askForm = document.getElementById("ask-form");
  const questionInput = document.getElementById("question-input");
  const chatHistoryWindow = document.getElementById("chat-history-window");
  const contextDisplay = document.getElementById("context-display");

  let isIngested = false; // Tracks if the server is ready to answer
  let currentIngestContext = ""; // Track what context we've ingested

  let conversationId = crypto.randomUUID();
  console.log("New Conversation ID:", conversationId);

  async function pullContext() {
    console.log("Sidebar loaded. Pulling context...");
    try {
      // Get our own window ID to send to the background
      const window = await chrome.windows.getCurrent();

      chrome.runtime.sendMessage(
        { action: "getSidebarContext", windowId: window.id },
        (response) => {
          if (chrome.runtime.lastError) {
            console.error(
              "Could not get context from background:",
              chrome.runtime.lastError.message
            );
            contextDisplay.textContent =
              "Error getting context. Click extension icon again.";
            return;
          }

          console.log("Sidebar received context (PULL):", response);
          if (response && response.status === "ok" && response.text) {
            // Only ingest if it's different from what we already have
            if (response.text !== currentIngestContext) {
              ingestContext(response.text);
            } else {
              contextDisplay.textContent = "Page context loaded. Ask me anything!";
              isIngested = true;
            }
          } else {
            contextDisplay.textContent =
              "No text context. Click the extension icon on a webpage to load it.";
          }
        }
      );
    } catch (e) {
      console.error("Could not get window ID:", e);
    }
  }

  pullContext(); // Run the PULL logic when the sidebar loads

  chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === "contextReady") {
      console.log("Received new context (PUSH) from background.");
      const newText = request.text;
      if (newText && newText !== currentIngestContext) {
        ingestContext(newText);
      } else {
        console.log("Context is the same, no need to re-ingest.");
      }
    }
  });

  async function ingestContext(context) {
    currentIngestContext = context; // Mark this context as being processed
    isIngested = false; // Not ready to ask questions
    contextDisplay.textContent = `Ingesting page context (${Math.round(
      context.length / 1024
    )} KB)...`;

    // We must reset the chat and generate a new ID
    chatHistoryWindow.innerHTML = ""; // Clear the chat window
    conversationId = crypto.randomUUID();
    console.log("New page ingested. New Conversation ID:", conversationId);

    try {
      const response = await fetch("http://127.0.0.1:8000/ingest", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ context: context }),
      });

      if (!response.ok) {
        throw new Error(`Server ingestion error: ${response.statusText}`);
      }
      const data = await response.json();

      if (data.status === "ok") {
        console.log("Server confirmed ingestion.");
        contextDisplay.textContent = "Page context loaded. Ask me anything!";
        isIngested = true; // We are ready!
        appendMessage("ai", "I've processed the page. What would you like to know?");
      } else {
        throw new Error("Server returned non-ok status from /ingest");
      }
    } catch (error) {
      console.error("Ingest error:", error);
      contextDisplay.textContent = "Error saving context to server.";
    }
  }

  askForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const query = questionInput.value.trim();
    if (!query) return;

    if (!isIngested) {
      appendMessage("ai", "Please wait, the page context is still loading.");
      return;
    }

    // Add user's message to chat
    appendMessage("user", query);
    questionInput.value = ""; // Clear input

    // Show a thinking indicator
    const thinkingMessage = appendMessage("ai", "Thinking...");

    // call the fastapi backend
    try {
      const response = await fetch("http://127.0.0.1:8000/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: query,
          conversation_id: conversationId,
        }),
      });

      if (!response.ok) {
        throw new Error(`Server error: ${response.statusText}`);
      }

      const data = await response.json();
      // Update the "Thinking..." message with the real answer
      thinkingMessage.textContent = data.answer;
    } catch (error) {
      console.error("Fetch error:", error);
      thinkingMessage.textContent =
        "Error: Could not connect to the local server. Is it running?";
    }
  });

  // Helper to Render Chat Messages
  function appendMessage(sender, text) {
    const messageDiv = document.createElement("div");
    messageDiv.classList.add("message", sender); // "message user" or "message ai"
    messageDiv.textContent = text;
    chatHistoryWindow.appendChild(messageDiv);

    // Auto-scroll to the bottom
    chatHistoryWindow.scrollTop = chatHistoryWindow.scrollHeight;
    return messageDiv; // Return the element in case we want to update it
  }
});

