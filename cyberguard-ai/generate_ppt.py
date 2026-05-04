from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

def create_presentation():
    prs = Presentation()

    # Helper function to add a slide with title and content
    def add_slide(title_text, bullet_points):
        slide_layout = prs.slide_layouts[1] # Title and Content
        slide = prs.slides.add_slide(slide_layout)
        title = slide.shapes.title
        title.text = title_text
        
        tf = slide.placeholders[1].text_frame
        tf.text = bullet_points[0]
        for point in bullet_points[1:]:
            p = tf.add_paragraph()
            p.text = point
            p.level = 0

    # Slide 1: Title Slide
    title_slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(title_slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = "CyberGuard AI"
    subtitle.text = "Intelligent Cybersecurity Advisor Chatbot\nwith Real-Time Threat Awareness & Phishing Detection"

    # Slide 2: Introduction
    add_slide("Project Overview", [
        "CyberGuard AI is a comprehensive cybersecurity educational platform.",
        "Integrates advanced Generative AI (Google Gemini) for domain-specific intelligence.",
        "Combines AI-driven Q&A with a rule-based heuristic phishing scanner.",
        "Designed for students, SOC analysts, and penetration testers."
    ])

    # Slide 3: Problem Statement
    add_slide("The Need for CyberGuard AI", [
        "Cyber threats are evolving faster than traditional educational resources.",
        "Phishing remains the #1 entry point for over 90% of cyberattacks.",
        "Static FAQ pages are insufficient for complex vulnerability research (CVEs).",
        "Students need personalized learning paths based on their current technical level."
    ])

    # Slide 4: Key Feature 1 - Intelligent AI Chatbot
    add_slide("Intelligent Cybersecurity Chatbot", [
        "Powered by Google Gemini 3 Flash for near-instant responses.",
        "Strictly constrained to Cybersecurity domain topics only.",
        "Understands complex vulnerabilities, CVEs, and attack vectors.",
        "Provides structured, actionable threat intelligence responses."
    ])

    # Slide 5: Key Feature 2 - Phishing URL Scanner
    add_slide("Heuristic Phishing Detection", [
        "Fully offline scanner—analyzes URLs without external API calls for privacy.",
        "Uses 12 independent heuristic checks (Suspicious TLDs, IP detection, etc.).",
        "Provides a Risk Score (0-100) and human-readable 'Red Flags'.",
        "Catch brand-new (Zero-Day) phishing domains instantly."
    ])

    # Slide 6: Key Feature 3 - Role-Based Learning
    add_slide("Role-Play & Persona Adaptation", [
        "Student Mode: Focuses on simple analogies and foundational concepts.",
        "SOC Analyst Mode: Uses industry terminology and MITRE ATT&CK mapping.",
        "Pentester Mode: Includes offensive context, tools, and exploit methodologies.",
        "One app, three different learning experiences."
    ])

    # Slide 7: Unique Project Add-ons
    add_slide("Enhanced User Experience", [
        "Threat of the Day: Daily cybersecurity facts and tips to build awareness.",
        "Session Memory: Remembers context for natural follow-up questions.",
        "Real-Time Parameter Control: UI sliders for AI Temperature and Top-p.",
        "Modern Dark-Theme UI: Built for a premium 'Command Center' feel."
    ])

    # Slide 8: Technical Architecture
    add_slide("Tech Stack & Architecture", [
        "Frontend: Streamlit (Rapid Web Interface development).",
        "Backend: Python (Core logic & Heuristic Engine).",
        "AI Engine: Google Gemini SDK (Advanced LLM integration).",
        "Environment: Secure .env management for API keys."
    ])

    # Slide 9: AI Parameter Understanding
    add_slide("Understanding AI Parameters", [
        "Temperature (0.3): Set low to ensure factual and focused responses.",
        "Top-p (0.85): Optimized for vocabulary diversity without losing accuracy.",
        "Max Tokens (1024): Balanced for comprehensive yet concise answers.",
        "System Prompts: Used to enforce strict domain boundaries."
    ])

    # Slide 10: Conclusion
    add_slide("Conclusion & Future Scope", [
        "CyberGuard AI bridges the gap between AI and Cybersecurity education.",
        "Successfully implements complex API integration and heuristic logic.",
        "Future Scope: Integration with real-time threat feeds (PhishTank API).",
        "Future Scope: Automated report generation for SOC investigations."
    ])

    prs.save("CyberGuard_AI_Presentation.pptx")
    print("Presentation created successfully as CyberGuard_AI_Presentation.pptx")

if __name__ == "__main__":
    create_presentation()
