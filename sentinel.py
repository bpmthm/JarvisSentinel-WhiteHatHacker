from ctypes import *
import os
import sys

# --- LEVEL 1 SILENCER (OS LEVEL) ---
# Kita buang error ALSA ke tong sampah (/dev/null)
try:
    ERROR_HANDLER_FUNC = CFUNCTYPE(None, c_char_p, c_int, c_char_p, c_int, c_char_p)
    def py_error_handler(filename, line, function, err, fmt):
        return 
    c_error_handler = ERROR_HANDLER_FUNC(py_error_handler)
    asound = cdll.LoadLibrary('libasound.so.2')
    asound.snd_lib_error_set_handler(c_error_handler)
except:
    pass

# --- IMPORTS SETELAH SILENCER ---
import speech_recognition as sr
import subprocess
import time

# --- KONFIGURASI ---
WAKE_WORD = "jarvis"
LAUNCH_CMD = [
    "konsole", "--fullscreen", 
    "-e", "/bin/bash", "-c", 
    # HAPUS "; exec bash" DI AKHIR BARIS INI:
    "cd ~/Jarvis; source venv/bin/activate; python action_jarvis.py --voice" 
]

def listen_for_wake_word():
    r = sr.Recognizer()
    mic = sr.Microphone(device_index=8)
    
    with mic as source:
        # Hapus noise awal
        print("\033[1;33m[!] Calibrating background noise...\033[0m")
        r.adjust_for_ambient_noise(source, duration=1)
        
        print("\033[1;32m[✓] SENTINEL ACTIVE. Waiting for 'JARVIS'...\033[0m")
        
        while True:
            try:
                # Dengerin (Maksimal 3 detik biar gak ngelag)
                audio = r.listen(source, timeout=None, phrase_time_limit=3)
                
                # Kasih tau user kalo lagi kirim data (biar gak dikira hang)
                print("\033[1;30m... Analyzing ...\033[0m", end="\r")
                
                text = r.recognize_google(audio).lower()
                
                # Kalau denger suara tapi bukan Jarvis, print aja (buat debug)
                if text:
                    print(f"\033[1;30mHeard: {text}\033[0m")

                if WAKE_WORD in text:
                    print("\n\033[1;36m🚀 WAKE WORD DETECTED! Launching Interface...\033[0m")
                    subprocess.Popen(LAUNCH_CMD)
                    
                    # Tidur 10 detik biar Sentinel gak bentrok sama Jarvis utama
                    time.sleep(10)
                    print("\033[1;32m[✓] Sentinel Resuming Watch...\033[0m")
                    # Reset noise lagi dikit
                    r.adjust_for_ambient_noise(source, duration=0.5)

            except sr.UnknownValueError:
                pass # Gak jelas suaranya
            except sr.RequestError:
                print("\033[1;31m[!] Offline / Connection Error\033[0m")
            except Exception as e:
                print(f"\nError: {e}")

if __name__ == "__main__":
    try:
        listen_for_wake_word()
    except KeyboardInterrupt:
        print("\n[!] Sentinel Stopped.")
