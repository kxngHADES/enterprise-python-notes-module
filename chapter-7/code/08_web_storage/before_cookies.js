/*
BEFORE: Storing data with cookies — the old way.

Problems:
- 4 KB max storage
- Sent with EVERY HTTP request (adds bandwidth)
- String-only API (no structured data)
- Manual serialization/deserialization
*/

// ===== SETTING COOKIES =====
function setCookie(name, value, days) {
    var expires = "";
    if (days) {
        var date = new Date();
        date.setTime(date.getTime() + (days * 24 * 60 * 60 * 1000));
        expires = "; expires=" + date.toUTCString();
    }
    document.cookie = name + "=" + (value || "") + expires + "; path=/";
}

// ===== GETTING COOKIES =====
function getCookie(name) {
    var nameEQ = name + "=";
    var cookies = document.cookie.split(';');
    for (var i = 0; i < cookies.length; i++) {
        var cookie = cookies[i].trim();
        if (cookie.indexOf(nameEQ) === 0) {
            return cookie.substring(nameEQ.length);
        }
    }
    return null;
}

// ===== DELETING COOKIES =====
function eraseCookie(name) {
    document.cookie = name + '=; Max-Age=-99999999;';
}

// ===== USAGE =====
// Save draft
var draft = {
    title: "Login button not working",
    description: "Clicking login does nothing",
    severity: "high"
};
setCookie("bug_draft", JSON.stringify(draft), 7);  // Expires in 7 days

// Read draft
var saved = getCookie("bug_draft");
if (saved) {
    var restored = JSON.parse(saved);
    console.log("Restored draft:", restored.title);
}

// Problem: cookie is 247 bytes for this small draft
// With 4 KB limit, complex data quickly exceeds capacity
// AND this cookie is sent with EVERY request to the server!

console.log("All cookies:", document.cookie);
