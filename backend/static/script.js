// ============================================================
// MEMBER 1 — FRONTEND JAVASCRIPT + API INTEGRATION
// ============================================================

// No OpenAI API key belongs in this file.


const $ = (id) => document.getElementById(id);


let currentConversationId = null;

let currentAnalysisId = null;


// ============================================================
// TOAST NOTIFICATIONS
// MEMBER 1
// ============================================================

function showToast(message) {

    $("toastMessage").textContent = message;

    if (window.bootstrap) {

        bootstrap.Toast
            .getOrCreateInstance($("appToast"))
            .show();

    }

}


// ============================================================
// API COMMUNICATION
// MEMBER 1 CALLS MEMBER 2 BACKEND
// ============================================================

async function api(url, options = {}) {

    const response = await fetch(
        url,
        {
            ...options,

            headers: {
                ...(options.headers || {}),

                ...(options.body
                    ? {"Content-Type": "application/json"}
                    : {})
            }
        }
    );


    const data = await response
        .json()
        .catch(() => ({}));


    if (!response.ok) {

        throw new Error(
            data.detail || `Request failed (${response.status})`
        );

    }

    return data;

}


// ============================================================
// DISPLAY DETECTION WARNINGS
// MEMBER 1
// ============================================================

function renderWarnings(warnings) {

    const list = $("warnings");

    list.replaceChildren();


    (warnings || []).forEach((warning) => {

        const li = document.createElement("li");

        li.textContent = warning;

        list.appendChild(li);

    });

}


// ============================================================
// DISPLAY AI RECOMMENDATIONS
// MEMBER 1
// ============================================================

function renderRecommendations(items) {

    const list = $("aiRecommendations");

    list.replaceChildren();


    (items || []).forEach((item) => {

        const li = document.createElement("li");

        li.textContent = item;

        list.appendChild(li);

    });

}


// ============================================================
// FEATURE 1 — SCAN INPUT
// MEMBER 1 FRONTEND
// MEMBER 2 BACKEND + AI
// MEMBER 3 DETECTION + DATABASE
// ============================================================

async function analyzeInput() {

    const input = $("userInput").value.trim();


    if (!input) {

        showToast(
            "Enter a URL or message first."
        );

        $("userInput").focus();

        return;

    }


    const button = $("analyzeButton");


    button.disabled = true;

    button.innerHTML = `
        <span class="spinner-border spinner-border-sm me-2"></span>
        Analyzing
    `;


    $("scanStatus").textContent =
        "Running detection and preparing AI explanation...";


    $("resultSection").classList.add("d-none");


    try {

        // MEMBER 1 → MEMBER 2 API

        const data = await api(
            "/api/analyze",
            {
                method: "POST",

                body: JSON.stringify({

                    user_input: input

                })
            }
        );


        currentAnalysisId = data.analysis_id;


        // DISPLAY RISK LEVEL

        $("riskLevel").textContent =
            data.risk_level;


        // DISPLAY SCORE

        $("riskScore").textContent =
            data.risk_score;


        $("analysisId").textContent =
            `· #${data.analysis_id}`;


        // SUMMARY

        $("riskSummary").textContent =
            data.risk_level === "Low Risk"
                ? "No major rule-based warning signals were found."
                : "One or more suspicious patterns were identified.";


        // SCORE BAR

        $("scoreBar").style.width =
            `${data.risk_score}%`;


        $("scoreBar").setAttribute(
            "aria-valuenow",
            data.risk_score
        );


        // SCORE RING COLOR

        if (data.risk_level === "High Risk") {

            $("scoreRing").style.borderColor =
                "var(--red)";

        }

        else if (data.risk_level === "Medium Risk") {

            $("scoreRing").style.borderColor =
                "var(--amber)";

        }

        else {

            $("scoreRing").style.borderColor =
                "var(--green)";

        }


        // DISPLAY DETECTION WARNINGS

        renderWarnings(
            data.warnings
        );


        // DISPLAY AI EXPLANATION

        $("aiExplanation").textContent =
            data.ai?.explanation ||
            "AI explanation unavailable.";


        $("aiStatus").textContent =
            data.ai?.available
                ? "AI ENABLED"
                : "AI UNAVAILABLE";


        // DISPLAY AI RECOMMENDATIONS

        renderRecommendations(
            data.ai?.recommendations || []
        );


        // DISCLAIMER

        $("disclaimer").textContent =
            data.disclaimer ||
            "A low score does not prove that content is safe.";


        $("resultSection").classList.remove(
            "d-none"
        );


        $("scanStatus").textContent =
            "Analysis saved to your history.";


        // REFRESH DASHBOARD

        await Promise.all([

            loadHistory(),

            loadAnalytics()

        ]);


    }

    catch (error) {

        $("scanStatus").textContent =
            error.message;

        showToast(error.message);

    }

    finally {

        button.disabled = false;

        button.innerHTML = `
            <i class="bi bi-search me-2"></i>
            Analyze content
        `;

    }

}


// ============================================================
// CHATBOT — DISPLAY MESSAGE
// MEMBER 1
// ============================================================

function appendBubble(role, content) {

    const bubble = document.createElement("div");


    bubble.className =
        `chat-bubble ${
            role === "user"
                ? "user-bubble"
                : "assistant-bubble"
        }`;


    const label = document.createElement("span");

    label.className = "bubble-label";


    label.textContent =
        role === "user"
            ? "YOU"
            : "LINKLENS AI";


    const paragraph = document.createElement("p");

    paragraph.textContent = content;


    bubble.append(
        label,
        paragraph
    );


    $("chatMessages").appendChild(bubble);


    $("chatMessages").scrollTop =
        $("chatMessages").scrollHeight;

}


// ============================================================
// FEATURE 2 — SEND CHAT MESSAGE
// MEMBER 1 FRONTEND
// MEMBER 2 AI BACKEND
// MEMBER 3 CHAT DATABASE
// ============================================================

async function sendChat(event) {

    event?.preventDefault();


    const input = $("chatInput");

    const message = input.value.trim();


    if (!message) {

        return;

    }


    appendBubble(
        "user",
        message
    );


    input.value = "";


    const pending = document.createElement("div");

    pending.className =
        "chat-bubble assistant-bubble";

    pending.textContent = "Thinking...";


    $("chatMessages").appendChild(pending);


    $("chatMessages").scrollTop =
        $("chatMessages").scrollHeight;


    try {

        const data = await api(
            "/api/chat",
            {
                method: "POST",

                body: JSON.stringify({

                    message: message,

                    conversation_id: currentConversationId,

                    analysis_id: currentAnalysisId

                })
            }
        );


        currentConversationId =
            data.conversation_id;


        pending.remove();


        appendBubble(
            "assistant",
            data.reply
        );


        await loadAnalytics();

    }

    catch (error) {

        pending.remove();


        appendBubble(
            "assistant",
            `I couldn't send that message: ${error.message}`
        );

    }

}


// ============================================================
// FEATURE 3 — SCAN HISTORY
// MEMBER 1 FRONTEND
// MEMBER 3 DATABASE
// ============================================================

async function loadHistory() {

    const target = $("historyList");


    target.innerHTML =
        '<div class="empty-state">Loading saved scans...</div>';


    try {

        const data = await api(
            "/api/history"
        );


        target.replaceChildren();


        if (!data.history.length) {

            target.innerHTML =
                '<div class="empty-state">No scans saved yet. Run your first scan above.</div>';

            return;

        }


        data.history.forEach((record) => {

            const item = document.createElement("article");

            item.className = "history-item";


            const main = document.createElement("div");


            const input = document.createElement("p");

            input.className = "history-input";


            input.textContent =
                record.user_input.length > 115
                    ? record.user_input.slice(0, 115) + "..."
                    : record.user_input;


            const meta = document.createElement("div");

            meta.className = "history-meta";


            meta.textContent =
                `#${record.id} · ${new Date(record.created_at).toLocaleString()}`;


            main.append(
                input,
                meta
            );


            // RISK BADGE

            const pill = document.createElement("span");


            pill.className =
                `risk-pill ${
                    record.risk_level === "High Risk"
                        ? "risk-high"
                        : record.risk_level === "Medium Risk"
                            ? "risk-medium"
                            : "risk-low"
                }`;


            pill.textContent =
                `${record.risk_level} · ${record.risk_score}/100`;


            // DELETE BUTTON

            const del = document.createElement("button");

            del.className =
                "btn btn-sm btn-ghost";

            del.type = "button";

            del.title = "Delete scan";

            del.innerHTML =
                '<i class="bi bi-trash"></i>';


            del.addEventListener(
                "click",
                () => removeAnalysis(record.id)
            );


            item.append(
                main,
                pill,
                del
            );


            target.appendChild(item);

        });

    }

    catch (error) {

        target.textContent =
            error.message;

    }

}


// ============================================================
// DELETE SCAN
// MEMBER 1 FRONTEND
// MEMBER 2 API
// MEMBER 3 DATABASE
// ============================================================

async function removeAnalysis(id) {

    if (!confirm(`Delete scan #${id} from history?`)) {

        return;

    }


    try {

        await api(
            `/api/history/${id}`,
            {
                method: "DELETE"
            }
        );


        await loadHistory();

        await loadAnalytics();


        showToast("Scan deleted.");

    }

    catch (error) {

        showToast(error.message);

    }

}


// ============================================================
// FEATURE 4 — DASHBOARD ANALYTICS
// MEMBER 1 FRONTEND
// MEMBER 3 DATABASE
// ============================================================

async function loadAnalytics() {

    try {

        const data = await api(
            "/api/analytics"
        );


        $("totalScans").textContent =
            data.total_scans;


        $("totalChats").textContent =
            data.total_conversations;


        $("highRiskCount").textContent =
            data.risk_breakdown?.["High Risk"] || 0;

    }

    catch {

        $("totalScans").textContent = "—";

    }

}


// ============================================================
// FEATURE 5 — CHAT HISTORY
// MEMBER 1 FRONTEND
// MEMBER 2 API
// MEMBER 3 DATABASE
// ============================================================

async function loadChatHistory() {

    const panel = $("chatHistory");


    panel.classList.toggle("d-none");


    if (panel.classList.contains("d-none")) {

        return;

    }


    panel.textContent =
        "Loading conversations...";


    try {

        const data = await api(
            "/api/chat/conversations"
        );


        panel.replaceChildren();


        if (!data.conversations.length) {

            panel.textContent =
                "No saved conversations yet.";

            return;

        }


        data.conversations.forEach((chat) => {

            const row = document.createElement("div");

            row.className =
                "chat-history-item";


            const title = document.createElement("span");

            title.textContent =
                chat.title || "New conversation";


            const open = document.createElement("button");

            open.className =
                "btn btn-sm btn-ghost";

            open.textContent = "Open";


            open.addEventListener(
                "click",
                () => openConversation(chat.conversation_id)
            );


            row.append(
                title,
                open
            );


            panel.appendChild(row);

        });

    }

    catch (error) {

        panel.textContent =
            error.message;

    }

}


// ============================================================
// OPEN SAVED CONVERSATION
// MEMBER 1 FRONTEND
// MEMBER 2 API
// MEMBER 3 DATABASE
// ============================================================

async function openConversation(id) {

    try {

        const data = await api(
            `/api/chat/conversations/${id}`
        );


        currentConversationId = id;


        $("chatMessages").replaceChildren();


        data.messages.forEach((message) => {

            appendBubble(
                message.role,
                message.content
            );

        });


        $("chatHistory").classList.add(
            "d-none"
        );

    }

    catch (error) {

        showToast(error.message);

    }

}


// ============================================================
// NEW CHAT
// MEMBER 1 FRONTEND
// ============================================================

function startNewChat() {

    currentConversationId = null;

    currentAnalysisId = null;


    $("chatMessages").replaceChildren();


    appendBubble(
        "assistant",
        "New conversation started. Ask me about online safety, suspicious messages or a scan result."
    );

}


// ============================================================
// EVENT LISTENERS
// MEMBER 1
// ============================================================

$("analyzeButton").addEventListener(
    "click",
    analyzeInput
);


$("clearButton").addEventListener(
    "click",
    () => {

        $("userInput").value = "";

        $("charCount").textContent =
            "0 / 10000";

        $("resultSection").classList.add(
            "d-none"
        );

        $("scanStatus").textContent = "";

    }
);


$("userInput").addEventListener(
    "input",
    () => {

        $("charCount").textContent =
            `${$("userInput").value.length} / 10000`;

    }
);


$("chatForm").addEventListener(
    "submit",
    sendChat
);


$("chatInput").addEventListener(
    "keydown",
    (event) => {

        if (
            event.key === "Enter"
            && !event.shiftKey
        ) {

            event.preventDefault();

            sendChat();

        }

    }
);


$("refreshHistory").addEventListener(
    "click",
    loadHistory
);


$("loadChatsButton").addEventListener(
    "click",
    loadChatHistory
);


$("newChatButton").addEventListener(
    "click",
    startNewChat
);


$("askAboutScan").addEventListener(
    "click",
    () => {

        $("chatInput").value =
            "Please explain my latest scan result and what I should do next.";


        $("chatInput").focus();


        document
            .querySelector("#assistant")
            .scrollIntoView({
                behavior: "smooth"
            });

    }
);


// ============================================================
// THEME TOGGLE
// MEMBER 1 — UX/UI
// ============================================================

$("themeToggle").addEventListener(
    "click",
    () => {

        document.body.classList.toggle(
            "light-mode"
        );


        $("themeToggle").innerHTML =
            document.body.classList.contains("light-mode")
                ? '<i class="bi bi-sun"></i> Theme'
                : '<i class="bi bi-moon-stars"></i> Theme';

    }
);


// ============================================================
// INITIAL DASHBOARD LOAD
// MEMBER 1
// ============================================================

loadHistory();

loadAnalytics();