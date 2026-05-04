# 🛡️ CyberGuard AI — Intelligent Cybersecurity Advisor Chatbot

> An AI-powered cybersecurity advisor with real-time threat awareness, phishing URL detection, and role-based response adaptation — built with Google Gemini and Streamlit.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **AI Cybersecurity Advisor** | Ask anything about threats, vulnerabilities, malware, network security, and more |
| 🔍 **Phishing URL Scanner** | Paste any URL to analyze it for phishing indicators with a risk score (0–100) |
| 🎭 **Role-Based Responses** | Select Student, SOC Analyst, or Pentester — the AI adapts its depth accordingly |
| 🧠 **Session Memory** | Full conversation context maintained — follow-up questions work naturally |
| 🔔 **Threat of the Day** | Random cybersecurity tip displayed on each session load |
| 🎛️ **Configurable Parameters** | Adjust Temperature and Top-p via UI sliders |

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.9+ |
| UI Framework | Streamlit |
| AI Model | Google Gemini 1.5 Flash (Free Tier) |
| API Client | `google-generativeai` |
| Configuration | `python-dotenv` |

---

## ⚙️ Model Parameters

| Parameter | Value | Purpose |
|---|---|---|
| Model | `gemini-1.5-flash` | Fast, free-tier generative model |
| Temperature | 0.3 (default, adjustable) | Low for factual cybersecurity answers |
| Top-p | 0.85 (default, adjustable) | Balanced nucleus sampling |
| Max Output Tokens | 1024 | Controls response length |
| System Role | CyberGuard Expert Advisor | Constrains responses to cybersecurity only |

---

## 🚀 Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd cyberguard-ai
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Get a Free Gemini API Key

1. Visit [Google AI Studio](https://aistudio.google.com/apikey)
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the generated key

### 4. Configure the API Key

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env
```

Then edit `.env` and paste your key:

```
GEMINI_API_KEY=your_actual_api_key_here
```

### 5. Run the Application

```bash
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`

---

## 📁 Project Structure

```
cyberguard-ai/
├── app.py                  # Main Streamlit UI application
├── chatbot.py              # Gemini API integration + system prompts
├── phishing_detector.py    # Offline heuristic phishing URL scanner
├── threat_tips.py          # 35 cybersecurity tips/facts
├── requirements.txt        # Python dependencies
├── .env.example            # API key configuration template
└── README.md               # This file
```

---

## 📸 Screenshots

> *Add screenshots of the running application here.*

| Screen | Description |
|---|---|
| Main Chat | Chat interface with CyberGuard AI |
| Phishing Scanner | URL scanning results with risk score |
| Role Selection | Sidebar with role selector and parameters |

---

## 🔍 Phishing Scanner — How It Works

The phishing URL scanner uses **12 heuristic checks** to analyze URLs entirely offline:

1. ✅ HTTPS presence check
2. 🚨 IP address instead of domain detection
3. ⚠️ Suspicious TLD identification (.xyz, .tk, .ml, etc.)
4. 📏 Excessive URL length analysis
5. 🪤 `@` symbol detection (browser trick)
6. 🌐 Excessive subdomain counting
7. 🎭 Brand impersonation / lookalike detection
8. 🔎 Suspicious path keyword scanning
9. ➖ Hyphen abuse in domain names
10. 🔗 URL shortener detection
11. 💀 Data URI / JavaScript injection check
12. 🔢 Heavy URL encoding / obfuscation detection

**No external APIs are called** — all analysis is performed locally.

---

## 🎭 Role-Based Response Modes

### 📚 Student Mode
Simple explanations with real-world analogies, defined jargon, and learning resources.

### 🔍 SOC Analyst Mode
Technical depth with MITRE ATT&CK references, detection strategies, SIEM queries, and IOC details.

### ⚔️ Pentester Mode
Offensive context with tool references (Metasploit, Nmap, Burp Suite), exploitation techniques, and Cyber Kill Chain mapping.

---

## ⚠️ Disclaimer

CyberGuard AI is an educational tool designed for learning about cybersecurity concepts. It should not be used as a substitute for professional security assessments. Always follow ethical guidelines and applicable laws when applying security knowledge.

---

## 📄 License

This project is for educational purposes. Built as a college project demonstrating Generative AI applications in the cybersecurity domain.
