chrome.runtime.onMessage.addListener(
  (request, sender, sendResponse) => {
    console.log("content_script.js received request:", request);

    if (request && request.action === "getText") {
      const pageText = document.body ? document.body.innerText : "No body found";
      console.log("Sending text back:", pageText.substring(0, 100) + "...");
      sendResponse({ text: pageText });
    } else {
      console.warn("Unknown action received:", request.action);
      sendResponse({ text: "unknown action" });
    }

    // Return true to indicate that you will send a response asynchronously.
    // You MUST do this to use sendResponse.
    return true; 
  }
);

