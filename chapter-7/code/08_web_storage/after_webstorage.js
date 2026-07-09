/*
AFTER: Storing data with Web Storage (localStorage) — the modern way.

Advantages:
- 10 MB storage (2500x more than cookies)
- NOT sent with HTTP requests (no bandwidth waste)
- Simple key-value API
- Structured data via JSON.stringify/parse
*/

// ===== LOCAL STORAGE =====

// Save draft (persists across browser restarts)
var draft = {
    title: "Login button not working",
    description: "Clicking login does nothing",
    severity: "high",
    project: "BugZot Web App",
    savedAt: new Date().toISOString()
};
localStorage.setItem("bug_draft", JSON.stringify(draft));

// Read draft
var saved = localStorage.getItem("bug_draft");
if (saved) {
    var restored = JSON.parse(saved);
    console.log("Restored draft from:", restored.savedAt);
    console.log("Title:", restored.title);
}

// Remove draft
localStorage.removeItem("bug_draft");

// Check storage size
var totalSize = 0;
for (var i = 0; i < localStorage.length; i++) {
    var key = localStorage.key(i);
    var value = localStorage.getItem(key);
    totalSize += key.length + value.length;
}
console.log("Total localStorage usage:", (totalSize / 1024).toFixed(2), "KB");


// ===== SESSION STORAGE =====

// Save temporary wizard data (cleared when tab closes)
sessionStorage.setItem("wizard_step", "3");
sessionStorage.setItem("wizard_temp", JSON.stringify({field1: "value1"}));

// Read
var step = sessionStorage.getItem("wizard_step");
console.log("Current wizard step:", step);

// Clear when done
// sessionStorage.clear();


// ===== COMPARISON =====
function compareStorage() {
    console.log("\n=== Cookie vs Web Storage ===");
    console.log("Cookie limit:       4 KB");
    console.log("localStorage limit: 10 MB (10,240 KB)");
    console.log("Ratio:              " + (10240 / 4).toFixed(0) + "x more storage");

    // Bandwidth comparison
    var dataSize = JSON.stringify(draft).length;
    var requests = 100;  // Page loads per session
    console.log("\nBandwidth for " + requests + " page loads:");
    console.log("  Cookies:     " + (dataSize * requests / 1024).toFixed(2) + " KB sent to server");
    console.log("  Web Storage: " + (dataSize / 1024).toFixed(2) + " KB (sent ONCE, then cached)");
}

compareStorage();
