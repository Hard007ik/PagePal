// A variable to store the last page context
// We use an object to map windowId to context
let lastPageContext = {};

chrome.action.onClicked.addListener(async (tab) => {
  // Open the side panel (must be first for user gesture)
  try {
    await chrome.sidePanel.open({ windowId: tab.windowId });
  } catch (e) {
    console.warn("Side panel already open or error:", e.message);
  }

  // Get the page text using executeScript (this is the robust fix)
  let newText = "";
  try {
    console.log("Injecting script to get page text...");
    const results = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      function: () => document.body.innerText,
    });

    if (results && results[0] && results[0].result) {
      newText = results[0].result;
      lastPageContext[tab.windowId] = newText;
      console.log(`Context for window ${tab.windowId} updated.`);
    }
  } catch (e) {
    console.error("Error getting context:", e.message);
    newText = "Error: Could not access this page.";
    if (tab.windowId) {
      lastPageContext[tab.windowId] = newText;
    }
  }

  // PUSH the new context to the sidebar
  // This is for when the user clicks the icon on a *new* tab
  // while the sidebar is *already open*.
  try {
    await chrome.runtime.sendMessage({
      action: "contextReady",
      text: newText,
    });
    console.log("Pushed new context to sidebar.");
  } catch (e) {
    if (e.message.includes("Receiving end does not exist")) {
      console.log("Sidebar is not listening yet (first load), PUSH failed silently.");
    } else {
      console.warn(
        "Could not push context:",
        e.message
      );
    }
  }
});

// "PULL" listener for when sidebar first loads
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === "getSidebarContext") {
    // Get the windowId from the sidebar's request
    const windowId = request.windowId;
    if (!windowId) {
      console.error("Sidebar did not send a windowId.");
      sendResponse({ status: "error", text: "No windowId provided." });
      return true;
    }

    const context = lastPageContext[windowId];
    console.log(`Sidebar PULL for window ${windowId}. Context found: ${!!context}`);
    if (context) {
      sendResponse({ status: "ok", text: context });
    } else {
      sendResponse({
        status: "error",
        text: "Context not found. Click icon again.",
      });
    }
  }
  return true; // for async
});

