"""Detection signatures and EU AI Act Article 50 regulatory rules."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class VendorSignature:
    """Signature for detecting a third-party AI or biometric vendor in HTML/JS."""

    name: str
    category: str  # "chatbot" | "synthetic_media" | "emotion_biometric"
    article: str   # "Article 50(1)" | "Article 50(3)" | "Article 50(4)"
    patterns: tuple[re.Pattern[str], ...]
    notes: str = ""


def _compile(*raw_patterns: str) -> tuple[re.Pattern[str], ...]:
    return tuple(re.compile(p, re.IGNORECASE) for p in raw_patterns)


# ---------------------------------------------------------------------------
# Article 50(1): Direct AI interaction (Chatbots, Voicebots, Virtual Agents)
# ---------------------------------------------------------------------------
CHATBOT_SIGNATURES: tuple[VendorSignature, ...] = (
    VendorSignature(
        name="Intercom / Fin AI",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(
            r"widget\.intercom\.io",
            r"js\.intercomcdn\.com",
            r"\bwindow\.intercomSettings\b",
        ),
        notes="Customer messaging widget commonly paired with Fin AI Agent.",
    ),
    VendorSignature(
        name="Drift / Salesloft Chat",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"js\.driftt\.com", r"\bwindow\.drift\b"),
    ),
    VendorSignature(
        name="Zendesk Messaging / AI Agent",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(
            r"static\.zdassets\.com/ekr/snippet\.js",
            r"web-widget\.zendesk\.com",
            r"\bzESettings\b",
        ),
    ),
    VendorSignature(
        name="Tidio / Lyro AI",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"code\.tidio\.co", r"\btidioChatCode\b"),
    ),
    VendorSignature(
        name="Crisp Chat",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"client\.crisp\.chat", r"\bCRISP_WEBSITE_ID\b"),
    ),
    VendorSignature(
        name="Chatbase AI Chatbot",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"www\.chatbase\.co/embed", r"chatbase\.co/chatbot-iframe"),
        notes="Dedicated LLM-powered website chatbot.",
    ),
    VendorSignature(
        name="Voiceflow AI Agent",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"cdn\.voiceflow\.com/widget", r"window\.voiceflow\.chat"),
        notes="Dedicated conversational AI agent widget.",
    ),
    VendorSignature(
        name="Botpress Webchat",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"cdn\.botpress\.cloud/webchat", r"\bbotpressWebChat\b"),
        notes="Dedicated AI chatbot widget.",
    ),
    VendorSignature(
        name="Ada CX AI",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"static\.ada\.support/embed", r"\badaSettings\b"),
    ),
    VendorSignature(
        name="Forethought Solve AI",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"solve-widget\.forethought\.ai"),
    ),
    VendorSignature(
        name="Freshchat / Freddy AI",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"wchat\.freshchat\.com", r"fw-cdn\.com/.*freshchat"),
    ),
    VendorSignature(
        name="HubSpot Chat / Breeze AI",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"js\.usemessages\.com", r"js-eu1\.usemessages\.com", r"hubspot-messages-iframe"),
    ),
    VendorSignature(
        name="Kommunicate AI",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"widget\.kommunicate\.io"),
    ),
    VendorSignature(
        name="Landbot",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"cdn\.landbot\.io/landbot-3"),
    ),
    VendorSignature(
        name="Sierra AI Agent",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"sierra\.chat", r"cdn\.sierra\.ai"),
    ),
    VendorSignature(
        name="Decagon AI",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"widget\.decagon\.ai", r"cdn\.decagon\.ai"),
    ),
    VendorSignature(
        name="Gorgias Chat",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"config\.gorgias\.chat", r"gorgias-chat-bundle"),
    ),
    VendorSignature(
        name="Kore.ai Web SDK",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"bots\.kore\.ai", r"kore-web-sdk"),
    ),
    VendorSignature(
        name="Yellow.ai Chatbot",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"cdn\.yellowmessenger\.com", r"cloud\.yellow\.ai"),
    ),
    VendorSignature(
        name="Google Dialogflow Messenger",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"gstatic\.com/dialogflow-console", r"<df-messenger\b"),
    ),
    VendorSignature(
        name="ElevenLabs ConvAI Voice Widget",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"<elevenlabs-convai\b", r"elevenlabs\.io/convai-widget"),
        notes="Conversational AI voice assistant widget.",
    ),
    VendorSignature(
        name="Dify / Custom LLM Chatbot Embed",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(r"udify\.app/embed\.min\.js", r"difyChatbotConfig"),
    ),
    VendorSignature(
        name="Custom AI Chat Widget (Heuristic)",
        category="chatbot",
        article="Article 50(1)",
        patterns=_compile(
            r"(?:id|class|data-widget|aria-label)\s*=\s*[\"'][^\"']*(?:ai[-_ ]?(?:chat|assistant|bot|copilot)|chatbot[-_ ]?widget)[^\"']*[\"']",
        ),
        notes="Heuristic match on DOM element naming.",
    ),
)

# ---------------------------------------------------------------------------
# Article 50(2) & 50(4): Synthetic Media / AI Avatar / Deepfake Providers
# ---------------------------------------------------------------------------
SYNTHETIC_MEDIA_SIGNATURES: tuple[VendorSignature, ...] = (
    VendorSignature(
        name="Synthesia AI Video Avatar",
        category="synthetic_media",
        article="Article 50(4)",
        patterns=_compile(r"share\.synthesia\.io", r"cdn\.synthesia\.io"),
        notes="Synthetic AI spokesperson video embed.",
    ),
    VendorSignature(
        name="HeyGen AI Avatar / Interactive Video",
        category="synthetic_media",
        article="Article 50(4)",
        patterns=_compile(r"app\.heygen\.com/embeds", r"labs\.heygen\.com", r"heygen-streaming-avatar"),
        notes="Synthetic AI video/streaming avatar embed.",
    ),
    VendorSignature(
        name="D-ID AI Presenter / Agent",
        category="synthetic_media",
        article="Article 50(4)",
        patterns=_compile(r"agent\.d-id\.com", r"studio\.d-id\.com"),
        notes="Talking-head synthetic AI presenter.",
    ),
    VendorSignature(
        name="Tavus AI Video Replica",
        category="synthetic_media",
        article="Article 50(4)",
        patterns=_compile(r"tavus\.daily\.co", r"cdn\.tavus\.io"),
    ),
    VendorSignature(
        name="Colossyan AI Video",
        category="synthetic_media",
        article="Article 50(4)",
        patterns=_compile(r"app\.colossyan\.com/embed"),
    ),
    VendorSignature(
        name="ElevenLabs Synthetic Audio Player",
        category="synthetic_media",
        article="Article 50(2)",
        patterns=_compile(r"elevenlabs\.io/player", r"audioNativeConfig"),
    ),
)

# ---------------------------------------------------------------------------
# Article 50(3): Emotion Recognition & Biometric Categorization Scripts
# ---------------------------------------------------------------------------
EMOTION_BIOMETRIC_SIGNATURES: tuple[VendorSignature, ...] = (
    VendorSignature(
        name="MorphCast Emotion AI",
        category="emotion_biometric",
        article="Article 50(3)",
        patterns=_compile(r"ai-sdk\.morphcast\.com", r"sdk\.morphcast\.com"),
    ),
    VendorSignature(
        name="Affectiva / Smart Eye Emotion SDK",
        category="emotion_biometric",
        article="Article 50(3)",
        patterns=_compile(r"download\.affectiva\.com", r"\baffdex\b"),
    ),
    VendorSignature(
        name="Hume AI Expression Measurement",
        category="emotion_biometric",
        article="Article 50(3)",
        patterns=_compile(r"api\.hume\.ai", r"hume-expression"),
    ),
    VendorSignature(
        name="Realeyes Emotion / Attention AI",
        category="emotion_biometric",
        article="Article 50(3)",
        patterns=_compile(r"codes\.realeyesit\.com", r"sdk\.realeyesit\.com"),
    ),
    VendorSignature(
        name="Face-API / Browser Biometric Inference",
        category="emotion_biometric",
        article="Article 50(3)",
        patterns=_compile(r"face-api(?:\.min)?\.js", r"withFaceExpressions\s*\("),
    ),
)

ALL_VENDOR_SIGNATURES: tuple[VendorSignature, ...] = (
    CHATBOT_SIGNATURES + SYNTHETIC_MEDIA_SIGNATURES + EMOTION_BIOMETRIC_SIGNATURES
)

# ---------------------------------------------------------------------------
# Multilingual EU AI Act Disclosure Patterns (EN, DE, FR, ES, IT, NL)
# ---------------------------------------------------------------------------
CHATBOT_DISCLOSURE_PATTERNS: tuple[re.Pattern[str], ...] = _compile(
    # English
    r"\b(?:interacting with|chatting with|speaking with|talking to|powered by)\s+(?:an?\s+)?(?:ai|artificial intelligence|automated|virtual)\s+(?:assistant|agent|bot|system|chatbot)\b",
    r"\b(?:i am|i'm)\s+(?:an?\s+)?(?:ai|artificial intelligence|virtual)\s+(?:assistant|agent|chatbot|bot)\b",
    r"\bai[- ]powered\s+(?:chat|assistant|support|agent|bot)\b",
    r"\bthis\s+(?:chat|assistant|bot)\s+uses?\s+(?:ai|artificial intelligence)\b",
    # German
    r"\b(?:ki[- ]assistent|künstliche intelligenz|automatisierte[rn]?\s+chat|sie\s+kommunizieren\s+mit\s+einer\s+ki)\b",
    # French
    r"\b(?:assistant\s+ia|intelligence\s+artificielle|vous\s+échangez\s+avec\s+une\s+ia|chatbot\s+ia)\b",
    # Spanish
    r"\b(?:asistente\s+de\s+ia|inteligencia\s+artificial|estás\s+hablando\s+con\s+una\s+ia)\b",
    # Italian
    r"\b(?:assistente\s+ia|intelligenza\s+artificiale|stai\s+chattando\s+con\s+un['’]ia)\b",
    # Dutch
    r"\b(?:ai[- ]assistent|kunstmatige\s+intelligentie|u\s+spreekt\s+met\s+een\s+ai)\b",
)

SYNTHETIC_CONTENT_LABEL_PATTERNS: tuple[re.Pattern[str], ...] = _compile(
    r"\b(?:ai[- ]generated|generated\s+(?:by|with|using)\s+ai|artificially\s+generated|synthetic\s+(?:media|video|audio|image|content)|created\s+with\s+ai|deepfake\s+disclosure)\b",
    r"\b(?:ki[- ]generiert|mit\s+ki\s+erstellt|généré\s+par\s+ia|generado\s+con\s+ia|generato\s+con\s+ia)\b",
)

EDITORIAL_OVERSIGHT_PATTERNS: tuple[re.Pattern[str], ...] = _compile(
    r"\b(?:human\s+editorial\s+(?:review|oversight|control)|reviewed\s+by\s+(?:our\s+)?(?:editors?|human\s+editorial\s+team)|editorial\s+responsibility)\b",
    r"\b(?:redaktionell\s+geprüft|révisé\s+par\s+la\s+rédaction|revisado\s+por\s+un\s+editor)\b",
)

EMOTION_BIOMETRIC_DISCLOSURE_PATTERNS: tuple[re.Pattern[str], ...] = _compile(
    r"\b(?:emotion\s+recognition|biometric\s+categorization|facial\s+expression\s+analysis)\b.{0,80}\b(?:notice|inform|consent|disclos|used\s+on\s+this)\b",
    r"\b(?:uses?|employing)\s+(?:emotion\s+recognition|biometric\s+categorization)\b",
)

POLICY_AI_MENTION_PATTERNS: tuple[re.Pattern[str], ...] = _compile(
    r"\b(?:artificial\s+intelligence|ai\s+chatbot|ai\s+assistant|automated\s+decision|eu\s+ai\s+act|generative\s+ai|large\s+language\s+model|llm)\b",
    r"\b(?:künstliche\s+intelligenz|intelligence\s+artificielle|inteligencia\s+artificial|intelligenza\s+artificiale)\b",
)

# Public-interest content indicators for Article 50(4) text disclosure check
PUBLIC_INTEREST_SCHEMA_TYPES: frozenset[str] = frozenset({
    "newsarticle",
    "reportage",
    "analysisnewsarticle",
    "opinionnewsarticle",
    "medicalwebpage",
    "governmentservice",
})

# Machine-readable IPTC / C2PA / AI metadata signals for Article 50(2)
MACHINE_READABLE_AI_META_NAMES: frozenset[str] = frozenset({
    "ai-generated",
    "ai-content",
    "ai-disclosure",
    "c2pa",
    "c2pa-manifest",
    "digital-source-type",
    "iptc:digitalsourcetype",
    "content-credentials",
})

IPTC_SYNTHETIC_SOURCE_VALUES: tuple[str, ...] = (
    "trainedalgorithmicmedia",
    "compositewithtrainedalgorithmicmedia",
    "algorithmicmedia",
    "digitalart",
    "https://cv.iptc.org/newscodes/digitalsourcetype/trainedalgorithmicmedia",
)

AI_GENERATOR_KEYWORDS: tuple[str, ...] = (
    "chatgpt",
    "openai",
    "claude",
    "midjourney",
    "dall-e",
    "stable diffusion",
    "flux",
    "synthesia",
    "heygen",
    "jasper",
    "copy.ai",
    "lovable",
    "v0.dev",
    "bolt.new",
)

# Policy link discovery heuristics
POLICY_LINK_KEYWORDS: tuple[str, ...] = (
    "privacy",
    "ai-policy",
    "ai-disclosure",
    "ai-transparency",
    "terms",
    "legal",
    "datenschutz",
    "confidentialite",
    "privacidad",
    "impressum",
)

# Regulatory reference metadata
REGULATION_METADATA = {
    "regulation": "Regulation (EU) 2024/1689 (EU AI Act)",
    "focus_article": "Article 50 - Transparency obligations for providers and deployers of certain AI systems",
    "enforced_since": "2026-08-02",
    "marking_grace_period_ended": "2026-12-02",
    "max_penalty": "Up to EUR 15,000,000 or 3% of total worldwide annual turnover (Article 99(4))",
    "disclaimer": (
        "Automated technical pre-screening based on publicly observable HTML, scripts, metadata, "
        "and linked policy pages. This report does not constitute formal legal advice."
    ),
}
