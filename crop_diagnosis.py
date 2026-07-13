import json
import os
import base64
import re
from groq import Groq
from deep_translator import GoogleTranslator

ALLOWED_MEDIA_TYPES = {"image/jpeg", "image/png", "image/webp"}

# I added a super strict command at the very end of your prompt!
PROMPT = (
    "You are an expert agricultural assistant in India. Look at this crop photo. Identify the disease or issue.\n\n"
    "Respond ONLY with a JSON object in exactly this shape:\n"
    '{"crop": "string", "condition": "string", "confidence": "high|medium|low", '
    '"symptoms": "string", "recommendation": "string", "is_healthy": true|false}\n\n'
    "CRITICAL RULES FOR THE 'recommendation' FIELD:\n"
    "1. CAUSE: Start by briefly explaining the cause of the issue in simple terms (e.g., 'This fungus spreads due to extreme humidity and damp soil').\n"
    "2. BRAND NAMES: Give the actual COMMERCIAL BRAND NAMES of medicines commonly available in Indian agriculture shops (e.g., 'Buy Bavistin', 'Dithane M-45', or 'Confidor'). DO NOT just give the chemical names.\n"
    "3. DOSAGE: Provide the exact dosage per acre (e.g., 'Mix 250ml or 500 grams in 150 liters of water per acre').\n"
    "4. LENGTH: Make the recommendation a detailed, helpful paragraph of at least 3 to 4 sentences.\n\n"
    "OUTPUT ABSOLUTELY NOTHING EXCEPT THE JSON. NO CONVERSATIONAL TEXT."
)

def _demo_result(language: str) -> dict:
    if language == "mr":
        return {
            "crop": "टोमॅटो", "condition": "डेमो मोड", "confidence": "low",
            "symptoms": "backend/.env मध्ये खरी key टाकल्यावर खरे निदान दिसेल.",
            "recommendation": "backend/.env फाईलमध्ये GROQ_API_KEY भरा.", "is_healthy": True,
        }
    return {
        "crop": "Tomato", "condition": "Demo mode", "confidence": "low",
        "symptoms": "Add a real key to backend/.env.",
        "recommendation": "Add GROQ_API_KEY to backend/.env.", "is_healthy": True,
    }

async def diagnose(image_bytes: bytes, content_type: str, language: str = "en") -> dict:
    lang = "mr" if language.startswith("mr") else "en"
    api_key = os.getenv("GROQ_API_KEY")
    
    if not api_key:
        return _demo_result(lang)

    client = Groq(api_key=api_key)
    media_type = content_type if content_type in ALLOWED_MEDIA_TYPES else "image/jpeg"
    base64_image = base64.b64encode(image_bytes).decode('utf-8')

    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": PROMPT},
                        {"type": "image_url", "image_url": {"url": f"data:{media_type};base64,{base64_image}"}},
                    ],
                }
            ],
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            temperature=0.1, 
        )
        
        raw_text = chat_completion.choices[0].message.content.strip()
        
        # 🛡️ THE FIX: Forcefully extract ONLY the JSON part, ignoring any extra chatty text!
        match = re.search(r'\{.*\}', raw_text, re.DOTALL)
        if match:
            raw_text = match.group(0)

        data = json.loads(raw_text)

        if lang == "mr":
            translator = GoogleTranslator(source='en', target='mr')
            data["crop"] = translator.translate(data.get("crop", ""))
            data["condition"] = translator.translate(data.get("condition", ""))
            data["symptoms"] = translator.translate(data.get("symptoms", ""))
            data["recommendation"] = translator.translate(data.get("recommendation", ""))

        return data

    except Exception as exc:
        print(f"Groq API Error: {exc}")
        return {
            "crop": "Unknown",
            "condition": "फोटो स्पष्ट दिसला नाही" if lang == "mr" else "Could not read the image clearly",
            "confidence": "low",
            "symptoms": "त्रुटी आली." if lang == "mr" else "Error communicating with AI.",
            "recommendation": "पुन्हा प्रयत्न करा." if lang == "mr" else "Please try again.",
            "is_healthy": False,
        }