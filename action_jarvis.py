# --- GLOBAL SILENCER ---
from ctypes import *
try:
    ERROR_HANDLER_FUNC = CFUNCTYPE(None, c_char_p, c_int, c_char_p, c_int, c_char_p)
    def py_error_handler(filename, line, function, err, fmt):
        return 
    c_error_handler = ERROR_HANDLER_FUNC(py_error_handler)
    asound = cdll.LoadLibrary('libasound.so.2')
    asound.snd_lib_error_set_handler(c_error_handler)
except:
    pass

import os
import sys
import subprocess
import speech_recognition as sr
from interpreter import interpreter

# --- KONFIGURASI ---
HOME = os.path.expanduser("~")
PIPER_BIN = os.path.join(HOME, "Jarvis/piper_tts/piper")
MODEL_VOICE = os.path.join(HOME, "Jarvis/piper_tts/en_GB-alan-medium.onnx")
STATUS_FILE = "/tmp/jarvis_state"

# --- SETTING OTAK ---
interpreter.offline = True
interpreter.llm.model = "ollama/qwen2.5-coder:3b"
interpreter.auto_run = True
interpreter.llm.supports_functions = False
interpreter.llm.context_window = 4000
interpreter.verbose = False 

# --- PERSONALITY ---
interpreter.system_message = """
You are J.A.R.V.I.S. on Fedora Linux.
RULES:
1. **OPEN APPS:** Say ONLY "Opening [App], Sir." -> Run code.
2. **INFO:** Say ONLY the result. (e.g., "It is 15:00.")
3. **ERRORS:** Say ONLY "Command failed." NO LOGS.
4. **NO CHATTER.**

ACTIONS:
- Chrome -> `google-chrome`
- Spotify -> `flatpak run com.spotify.Client`
"""

# --- SETUP MIC ---
r = sr.Recognizer()
mic = sr.Microphone()

# --- FUNGSI STATUS HUD ---
def set_status(status):
    """Kirim status ke HUD via file temporary"""
    try:
        with open(STATUS_FILE, "w") as f:
            f.write(status)
    except:
        pass

def speak(text):
    if not text or len(text.strip()) < 2: return
    clean = text.replace('*', '').replace('`', '').replace('"', '').replace("'", "").replace("_", "").strip()
    
    blacklist = ["error indicates", "output shows", "successfully", "context", "command"]
    if any(word in clean.lower() for word in blacklist): return

    # Update status jadi SPEAKING (Kuning)
    set_status("SPEAKING")
    
    cmd = f'echo "{clean}" | "{PIPER_BIN}" --model "{MODEL_VOICE}" --output_file - | mpv --no-video -'
    subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Balikin ke THINKING atau IDLE setelah ngomong
    set_status("THINKING")

def print_jarvis(text):
    print(f"\033[1;34m{text}\033[0m", end="", flush=True)

def print_code(text):
    print(f"\033[90m{text}\033[0m", end="", flush=True)

def listen_continuous():
    with mic as source:
        # Update status jadi LISTENING (Hijau)
        set_status("LISTENING")
        
        r.adjust_for_ambient_noise(source, duration=0.5)
        print("\n\033[1;31m(Listening...)\033[0m", end="", flush=True)
        try:
            audio = r.listen(source, timeout=None, phrase_time_limit=10)
            print("\r\033[K", end="")
            print("\033[1;32mYou (Voice): \033[0m", end="")
            
            # Pas lagi ngenalin suara (Google), set status THINKING (Merah)
            set_status("THINKING")
            text = r.recognize_google(audio)
            print(text)
            return text
        except Exception:
            print("\r\033[K", end="")
            return None

def main():
    os.system('clear')
    
    MODE = "TYPE"
    if len(sys.argv) > 1 and sys.argv[1] == "--voice":
        MODE = "VOICE"

    if MODE == "VOICE":
        print("==========================================")
        print("   JARVIS VOICE SESSION (HUD ENABLED)     ")
        print("==========================================")
        print("Tip: Say 'Goodbye' or Press Ctrl+C to quit.")
    else:
        print("==========================================")
        print("   JARVIS TYPE SESSION                    ")
        print("==========================================")
    
    # Set status awal
    set_status("IDLE")

    while True:
        try:
            user_input = None
            if MODE == "VOICE":
                user_input = listen_continuous()
                if not user_input:
                    set_status("IDLE") # Balik biru kalau gak denger apa2
                    continue
            else:
                user_input = input("\n\033[1;32mYou: \033[0m")

            clean_input = user_input.lower().replace('.', '').replace('!', '').replace('?', '').strip()
            exit_triggers = ["exit", "quit", "bye", "goodbye", "shut down", "turn off"]
            
            if any(trigger in clean_input for trigger in exit_triggers):
                speak("Goodbye, Sir.")
                break

            print("\033[1;34mJarvis: \033[0m", end="", flush=True)
            buffer_text = ""
            
            # Mulai mikir (Merah Muter Kenceng)
            set_status("THINKING")
            
            for chunk in interpreter.chat(user_input, stream=True, display=False):
                if "content" in chunk and chunk["type"] == "message":
                    token = chunk["content"]
                    buffer_text += token
                    if token in [".", "?", "!", "\n"]:
                        if len(buffer_text.strip()) > 0:
                            print_jarvis(buffer_text)
                            speak(buffer_text)
                            buffer_text = ""
                elif "code" in chunk:
                    if buffer_text.strip():
                        print_jarvis(buffer_text)
                        speak(buffer_text)
                        buffer_text = ""
                    if "content" in chunk:
                        print_code(chunk["content"])

            if buffer_text.strip():
                print_jarvis(buffer_text)
                speak(buffer_text)
            print("")
            
            # Selesai jawab, balik santai (Biru)
            set_status("IDLE")

        except KeyboardInterrupt:
            print("\nShutting down...")
            break
        except Exception as e:
            print(f"\nError: {e}")

if __name__ == "__main__":
    main()
