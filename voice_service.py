import io
import os
import base64
import re
import speech_recognition as sr
from deep_translator import GoogleTranslator
from pydub import AudioSegment
from groq import Groq
from gtts import gTTS
import static_ffmpeg

static_ffmpeg.add_paths()

async def process_audio(audio_bytes: bytes, language: str = "en") -> tuple[str, str, str]:
    try:
        print(f"🎙️ Processing audio for language: {language}")
        
        audio_stream = io.BytesIO(audio_bytes)
        audio_segment = AudioSegment.from_file(audio_stream)
        wav_io = io.BytesIO()
        audio_segment.export(wav_io, format="wav")
        wav_io.seek(0)
        
        recognizer = sr.Recognizer()
        with sr.AudioFile(wav_io) as source:
            audio_data = recognizer.record(source)
            
        stt_lang = "mr-IN" if language == "mr" else "en-US"
        user_spoken_text = recognizer.recognize_google(audio_data, language=stt_lang)
        print(f"🗣️ Farmer said: {user_spoken_text}")
        
        if language == "mr":
            english_prompt = GoogleTranslator(source='mr', target='en').translate(user_spoken_text)
        else:
            english_prompt = user_spoken_text
            
        api_key = os.getenv("GROQ_API_KEY")
        client = Groq(api_key=api_key)
        
        # 🎯 THE FIX: Force the AI to write out words, NOT numbers or symbols!
        prompt = (
            f"You are a helpful agricultural assistant. The user says: '{english_prompt}'. "
            f"CRITICAL RULES: "
            f"1. YOU MUST RESPOND ENTIRELY IN PURE ENGLISH. "
            f"2. DO NOT use digits, numbers, abbreviations, or symbols (like -, %, ml, kg). "
            f"3. SPELL EVERYTHING OUT AS WORDS. For example, write 'five hundred milliliters' instead of '500ml', and 'M forty five' instead of 'M-45'. "
            f"4. Give the CAUSE, COMMERCIAL BRAND NAME, and DOSAGE in a smooth, natural paragraph. "
            f"5. Do not use bullet points or newlines. Write exactly one continuous paragraph."
        )
        
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant", 
        )
        english_ai_answer = chat_completion.choices[0].message.content.strip()
        
        # Clean up any accidental line breaks the AI added
        english_ai_answer = re.sub(r'\s+', ' ', english_ai_answer)
        
        if language == "mr":
            final_answer = GoogleTranslator(source='en', target='mr').translate(english_ai_answer)
        else:
            final_answer = english_ai_answer
            
        print(f"🤖 Final Answer: {final_answer}")
        
        # 🎵 THE FIX: Sanitize the text to stop the audio chunking bug!
        safe_audio_text = final_answer.replace('\n', ' ').replace('-', ' ').replace('*', '')
        
        tts = gTTS(text=safe_audio_text, lang='mr' if language == 'mr' else 'en')
        audio_fp = io.BytesIO()
        tts.write_to_fp(audio_fp)
        audio_fp.seek(0)
        audio_base64 = base64.b64encode(audio_fp.read()).decode('utf-8')
        
        return final_answer, user_spoken_text, audio_base64
        
    except sr.UnknownValueError:
        err_msg = "मला आपला आवाज स्पष्ट ऐकू आला नाही. कृपया पुन्हा बोला." if language == "mr" else "I couldn't hear clearly. Please try again."
        return (err_msg, "...", "")
    except Exception as e:
        print(f"❌ Error: {e}")
        err_msg = "सध्या सर्व्हरमध्ये काही तांत्रिक अडचण आहे." if language == "mr" else "Server error."
        return (err_msg, "...", "")