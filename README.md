# 🔗 LinkLens — Smart Link & Message Protection

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-009688.svg)
![Status](https://img.shields.io/badge/Status-Live-brightgreen.svg)

**Protect yourself from suspicious links and phishing messages with LinkLens!**

LinkLens is a web-based security awareness tool that analyzes URLs and messages to identify potential warning signs of phishing and online scams. It provides a risk score, risk level, and actionable safety recommendations.

## 🚀 Try LinkLens Live

### 👉 [OPEN LINKLENS — LIVE DEMO](https://linklens-app-0uu2.onrender.com)

**No installation required!** Open the live website, enter a suspicious URL or message, and click **Analyze Threat** to see the results.

> Note: The application is hosted on Render's free tier. If the service has been inactive, its first request may take some time to load.

---

## ✨ Features

- 🔗 **URL Analysis:** Checks URLs for common suspicious characteristics.
- 💬 **Message Analysis:** Identifies potentially risky wording in messages.
- 📊 **Risk Score:** Assigns a score from 0 to 100.
- 🚦 **Risk Classification:** Categorizes results as Safe, Suspicious, or Dangerous.
- ⚠️ **Warning Details:** Explains the warning signs detected and their score contributions.
- 🛡️ **Prevention Tips:** Provides recommendations based on the analysis.
- 🔍 **Link Extraction:** Analyzes links included in submitted messages.
- 🖥️ **Interactive Interface:** Uses a dark-themed interface with a color-coded risk meter.
- 🤖 **AI Explanations:** Uses Google Gemini to explain each scan in plain language.
- 💭 **AI Security Assistant:** Chat with an assistant about phishing and online safety, with saved conversations.
- 🗂️ **Scan History:** Saves past analyses so they can be reviewed or deleted.
- 📈 **Analytics:** Counts saved scans by risk level.
- ⚡ **REST API:** Provides JSON endpoints for scanning, chat, history, and analytics.

## 🎯 How to Use

1. Open the [LinkLens Live Website](https://linklens-app-0uu2.onrender.com).
2. Enter a URL, a suspicious message, or a message containing a link.
3. Click **Analyze Threat**.
4. Review the risk score, risk level, and detected warning signs.
5. Follow the prevention tips to help protect yourself online.

**That's it!** You don't need to install Python or run terminal commands to try the live demo.

## 🧪 Example

Try analyzing this simulated suspicious URL:

`http://paypal.secure-login.xyz/verify`

LinkLens may flag warning signs such as:
- Use of HTTP instead of HTTPS.
- A potentially risky domain ending.
- Suspicious words such as `secure`, `login`, or `verify`.
- A brand name appearing in a domain that does not belong to that brand.

*This URL is an illustrative example, not a recommendation to visit the website.*

The actual risk score and warnings depend on the detection rules implemented in the application.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Backend | Python |
| Web Framework | FastAPI |
| Server | Uvicorn |
| Detection Engine | Python, Regular Expressions, URL Parsing |
| AI Integration | Google Gemini via `google-genai` |
| Database | SQLite (`linklens.db`, created automatically) |
| Frontend | HTML, CSS, JavaScript |
| Deployment | Render |

## ⚙️ How It Works

LinkLens uses a rule-based detection engine to examine URLs and messages for common warning signs.

### URL Checks
- IP addresses used instead of domain names.
- Suspicious URL structures, including the `@` symbol.
- HTTP links without HTTPS.
- Unusually long URLs.
- Multiple hyphens in domain names.
- Potentially risky domain endings.
- URL shortening services.
- Suspicious keywords in links.
- Brand names appearing in unrelated domains.

### Message Checks
- Urgent or threatening language.
- Requests for sensitive information.
- Suspicious account verification requests.
- Messages that pressure users to act quickly.

The application combines detected warning signs into a risk score capped at 100.

| Risk Score | Risk Level |
|---|---|
| 0–19 | Safe |
| 20–49 | Suspicious |
| 50–100 | Dangerous |

**Important:** These classifications are heuristic estimates, not guarantees of safety or maliciousness.

## 🌐 Live Application & API

**Live Website:**  
https://linklens-36fb.onrender.com

**API Documentation:**  
https://linklens-36fb.onrender.com/docs

The API documentation provides an interactive interface for exploring the available API endpoints.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Checks that the server is running |
| `POST` | `/api/analyze` | Analyzes a URL or message and returns the risk result with an AI explanation |
| `GET` | `/api/history` | Lists saved scan results |
| `DELETE` | `/api/history/{analysis_id}` | Deletes one saved scan result |
| `POST` | `/api/chat` | Sends a message to the AI assistant (creates a conversation if none is given) |
| `GET` | `/api/chat/conversations` | Lists saved chat conversations |
| `GET` | `/api/chat/conversations/{conversation_id}` | Returns the messages in one conversation |
| `DELETE` | `/api/chat/conversations/{conversation_id}` | Deletes one conversation |
| `GET` | `/api/analytics` | Returns summary statistics for saved scans |

### Example: Analyze a link

```bash
curl -X POST https://linklens-36fb.onrender.com/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"user_input": "http://paypal.secure-login.xyz/verify"}'
```

The response includes the risk score, risk level, warning messages, prevention tips, the saved `analysis_id`, and the AI explanation.

Input limits: scan text up to 10,000 characters, and chat messages up to 4,000 characters.

## 💻 Run Locally (Optional)

Judges can use the live demo without running any commands. Developers who want to explore the source code can run the project locally.

### Prerequisites
- Python 3.8 or newer
- pip

### Installation

```bash
git clone https://github.com/Mythili-hub-19/Linklens.git
cd Linklens
pip install -r requirements.txt
```

### Configure the AI features (optional)

The detection engine works without any setup. The AI explanations and chat need a Google Gemini API key:

1. Copy `backend/.env.example` to `backend/.env`.
2. Set `GEMINI_API_KEY` to your key from Google AI Studio.

Never commit `backend/.env` to git. It is already listed in `.gitignore`.

### Start the server

```bash
cd backend
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000` in your browser, or `http://127.0.0.1:8000/docs` for the API documentation.

The first run creates `backend/linklens.db` automatically.

## 📁 Project Structure

```text
Linklens/
├── LICENSE
├── README.md
├── requirements.txt
├── .gitignore
└── backend/
    ├── .env.example
    ├── .gitignore
    ├── requirements.txt
    ├── main.py           # FastAPI routes and app setup
    ├── detection.py      # Rule-based URL and message detection
    ├── ai_analysis.py    # Gemini integration (explanations and chat)
    ├── database.py       # SQLite storage for scans, chats, and analytics
    └── static/
        ├── index.html
        ├── style.css
        └── script.js
```

## 🔮 Future Improvements

- Integration with real-time threat intelligence databases.
- Automated tests for detection rules.
- Improved detection accuracy and reduced false positives.
- Additional URL and message analysis capabilities.

## 👩‍💻 Contributors

- **Yukta** — [@Yukta-devlane-18](https://github.com/Yukta-devlane-18)
- **Kaushiki** — [@kaushi-12](https://github.com/kaushi-12)
- **Mythili** — [@Mythili-hub-19](https://github.com/Mythili-hub-19)

## ⚠️ Disclaimer

LinkLens is an educational hackathon prototype that uses rule-based detection.

It does not currently verify URLs against live threat intelligence databases. False positives and false negatives are possible, and a low risk score does not guarantee that a URL or message is safe.

Always verify suspicious links through official websites or trusted communication channels. Never share passwords, banking details, or OTPs with unverified sources.

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

**Built for safer browsing and phishing awareness. 🔐**

### 🔗 [Try LinkLens Live](https://linklens-app-0uu2.onrender.com)
