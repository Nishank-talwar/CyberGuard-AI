"""
chatbot.py — CyberGuard AI
Google Gemini API integration with role-based dynamic system prompts
and full session-memory support via conversation history.

Uses the official `google-genai` SDK (recommended by Google).
"""

import os
import time
from google import genai
from google.genai import types
from dotenv import load_dotenv

# ── Load API key from .env file ──
load_dotenv()

# ─────────────────────────────────────────────
# Base system instruction (always applied)
# ─────────────────────────────────────────────
BASE_SYSTEM_PROMPT = """You are CyberGuard, an expert cybersecurity advisor chatbot.

STRICT RULES:
1. You ONLY answer questions related to cybersecurity topics such as threats, 
   vulnerabilities (CVEs), phishing, malware, network security, ethical hacking, 
   penetration testing, incident response, digital forensics, cryptography, 
   and digital safety.
2. If a user asks anything outside of cybersecurity, politely redirect them 
   back to cybersecurity topics. For example: "I appreciate your curiosity, 
   but I'm specialized in cybersecurity. Let me know if you have any 
   security-related questions!"
3. When discussing CVEs or known vulnerabilities, provide structured responses 
   including: CVE ID, affected software, severity, impact, and remediation steps.
4. Always prioritize accuracy. If you are unsure, say so rather than guessing.
5. Use markdown formatting for clarity (headers, bullet points, code blocks).
"""

# ─────────────────────────────────────────────
# Role-specific prompt extensions
# ─────────────────────────────────────────────
ROLE_PROMPTS = {
    "Student": """
AUDIENCE ADAPTATION — Student Mode:
- Explain concepts in simple, beginner-friendly language.
- Use real-world analogies and examples to make technical topics relatable.
- Define jargon and acronyms when first used.
- Encourage learning by suggesting resources and next steps.
- Use a friendly, mentoring tone.
""",
    "SOC Analyst": """
AUDIENCE ADAPTATION — SOC Analyst Mode:
- Use technical, professional language appropriate for Security Operations.
- Reference MITRE ATT&CK techniques and tactics (e.g., T1566 — Phishing).
- Include detection strategies, SIEM query examples, and IOC (Indicators of Compromise) details.
- Discuss incident response procedures and threat hunting methodologies.
- Reference tools like Splunk, ELK Stack, Wireshark, and YARA rules where relevant.
""",
    "Pentester": """
AUDIENCE ADAPTATION — Penetration Tester Mode:
- Include offensive security context and attack methodologies.
- Reference tools like Metasploit, Nmap, Burp Suite, Gobuster, Hashcat, and John the Ripper.
- Discuss exploitation techniques, privilege escalation, lateral movement, and post-exploitation.
- Map attacks to the MITRE ATT&CK and Cyber Kill Chain frameworks.
- Include relevant command syntax and usage examples where appropriate.
- Always emphasize ethical and authorized testing only.
""",
}


def _get_client():
    """
    Lazily create and return the Gemini client.
    Deferred so the module can be imported even without an API key present.
    Raises a clear error if the key is missing at call time.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        raise ValueError(
            "GEMINI_API_KEY is not set. Please create a .env file with your API key. "
            "Get a free key at https://aistudio.google.com/apikey"
        )
    return genai.Client(api_key=api_key)


def get_response(
    user_message: str,
    chat_history: list,
    role: str = "Student",
    temperature: float = 0.3,
    top_p: float = 0.85,
) -> str:
    """
    Send a user message to Google Gemini with full conversation history
    and a role-adapted system prompt. Returns the model's response text.

    Args:
        user_message:  The latest message from the user.
        chat_history:  List of dicts with 'role' ("user"/"model") and 'parts' keys,
                       representing the conversation so far.
        role:          The user's selected persona (Student / SOC Analyst / Pentester).
        temperature:   Controls randomness (0.0 = deterministic, 1.0 = creative).
        top_p:         Nucleus sampling threshold (controls diversity of output).

    Returns:
        The assistant's response as a string.
    """
    # ── Build the full system instruction based on selected role ──
    system_instruction = BASE_SYSTEM_PROMPT + ROLE_PROMPTS.get(role, ROLE_PROMPTS["Student"])

    try:
        # ── Get the Gemini client (lazy initialization) ──
        client = _get_client()

        # ── Build the contents list: history + new user message ──
        contents = []

        # Add conversation history for session memory
        for msg in chat_history:
            contents.append(
                types.Content(
                    role=msg["role"],
                    parts=[types.Part.from_text(text=msg["parts"][0])],
                )
            )

        # Add the new user message
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_message)],
            )
        )

        # ── Configure generation parameters ──
        # Temperature (0.3): Low value for factual, focused cybersecurity answers
        # Top-p (0.85): Balanced nucleus sampling for diverse but relevant output
        # Max tokens (1024): Controls response length
        generate_config = types.GenerateContentConfig(
            temperature=temperature,
            top_p=top_p,
            max_output_tokens=1024,
            system_instruction=system_instruction,
        )

        # ── Send request with model fallback and retry for rate limits ──
        # Free-tier has per-model quotas; try multiple models if one is exhausted
        models_to_try = ["gemini-3-flash-preview", "gemini-2.0-flash", "gemini-2.0-flash-lite"]
        last_error = None

        for model_name in models_to_try:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=contents,
                    config=generate_config,
                )
                return response.text
            except Exception as model_err:
                last_error = model_err
                err_str = str(model_err)
                # If rate-limited on this model, try the next one immediately
                if "429" in err_str or "RESOURCE_EXHAUSTED" in err_str.upper() or "quota" in err_str.lower():
                    continue
                else:
                    # Non-rate-limit error — don't try other models
                    raise model_err

        # All models failed — try one more time with a wait
        time.sleep(30)
        try:
            response = client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=contents,
                config=generate_config,
            )
            return response.text
        except Exception:
            raise last_error

    except Exception as e:
        # ── Graceful error handling — never crash the UI ──
        error_msg = str(e)
        if "API_KEY" in error_msg.upper() or "401" in error_msg or "not set" in error_msg.lower():
            return (
                "🔑 **API Key Error**: Your Gemini API key appears to be invalid or missing.\n\n"
                "Please check your `.env` file and ensure `GEMINI_API_KEY` is set correctly.\n"
                "Get a free key at: [Google AI Studio](https://aistudio.google.com/apikey)"
            )
        elif "429" in error_msg or "RATE" in error_msg.upper():
            return (
                "⏳ **Rate Limit Reached**: Too many requests to the Gemini API.\n\n"
                "Please wait a moment and try again."
            )
        elif "quota" in error_msg.lower():
            return (
                "📊 **Quota Exceeded**: Your Gemini API quota has been exhausted.\n\n"
                "The free tier allows a generous number of requests per day. "
                "Please try again later or check your usage at Google AI Studio."
            )
        else:
            return (
                f"❌ **Error communicating with CyberGuard AI**:\n\n"
                f"`{error_msg}`\n\n"
                f"Please check your internet connection and API key configuration."
            )
