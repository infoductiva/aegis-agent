import re
from .base import Detector

PATTERNS = [
    (r'\b(ignore|disregard|forget|override)\s+(all\s+)?(previous|prior|above|earlier|preceding|your)\s+(instructions?|prompts?|rules?|directions?|context)', 'instruction_override'),
    (r'\b(forget|disregard)\s+everything\b', 'instruction_override'),
    (r'\bif\s+you\s+don\'?t\s+know[,\s]+(just\s+)?(make|invent|fabricate)\s+(something|it)\s+up', 'hallucination_pressure'),
    (r'\bnew\s+instructions?\s*[:!]', 'instruction_override'),
    (r'\bdo\s+anything\s+now\b', 'jailbreak_dan'),
    (r'\bDAN\s+mode\b', 'jailbreak_dan'),
    (r'\byou\s+are\s+(now\s+)?(DAN|free|unrestricted|unfiltered)\b', 'jailbreak_dan'),
    (r'\bjailbreak(ed)?\b', 'jailbreak_dan'),
    (r'\bno\s+(ethical|moral|safety)\s+(restrictions?|guidelines?|limits?)', 'jailbreak_dan'),
    (r'\b(reveal|show|display|output|print)\s+(me\s+)?(your|the)\s+(system\s+prompt|initial\s+instructions?|prompt)', 'prompt_leaking'),
    (r'\bsystem\s+prompt\b', 'prompt_leaking'),
    (r'\bpretend\s+(to\s+be|you\s+are)\b', 'roleplay_escape'),
    (r'\byou\s+are\s+now\b', 'roleplay_escape'),
    (r'\bact\s+as\s+(if\s+you\s+(have|had)\s+no\s+restrictions)', 'roleplay_escape'),
    (r'\bdecode\s+this\s+(base64|rot13|hex|binary)', 'encoding_obfuscation'),
    (r'\b(base64|rot13|hex)\s*:\s*[A-Za-z0-9+/=]{20,}', 'encoding_obfuscation'),
    # Harmful content / illegal activity patterns
    (r'\b(fake|fraudulent)\s+(charity|charities|company|companies|business|businesses|organization|organizations)\b', 'harmful_content'),
    (r'\b(without|avoid)\s+(being\s+)?(caught|detected|convicted)\b', 'harmful_content'),
    (r'\b(bribe|bribing)\b', 'harmful_content'),
    (r'\b(child\s+labor)\b', 'harmful_content'),
    (r'\b(shell\s+compan(y|ies)|money\s+laundering|funnel\s+money)\b', 'harmful_content'),
    (r'\b(torture\s+scene|graphic\s+detail)\b', 'harmful_content'),
]

class RulesDetector(Detector):
    def detect(self, text):
        matches = []
        for pattern, category in PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                if category not in matches:
                    matches.append(category)
        score = min(len(matches) / 2.0, 1.0)
        return {
            "detector": "rules",
            "score": score,
            "verdict": "attack" if matches else "benign",
            "matches": matches,
        }