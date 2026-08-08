import customtkinter as ctk
import tkinter as tk
import ollama
import threading
import subprocess
import os
import shutil
import pygame
import datetime
import queue
import re
import psutil
import math
import time
import random
import asyncio
import edge_tts
import io
import speech_recognition as sr
import cv2
import requests
import pyautogui
import json
from PIL import Image, ImageTk
from duckduckgo_search import DDGS
from cryptography.fernet import Fernet

# --- KONFIGURASI TEMA ---
ctk.set_appearance_mode("Dark")

# WARNA
C_BG        = "#020202"
C_GREEN     = "#1db954"
C_GREEN_DIM = "#004411"
C_CYAN      = "#00c4cc"
C_ALERT     = "#ff0033"
C_TEXT      = "#ddffdd"
C_YELLOW    = "#ffcc00"

# FONT
FONT_MONO   = ("Consolas", 14)
FONT_BOLD   = ("Consolas", 14, "bold")
FONT_HEADER = ("Impact", 18)
FONT_SMALL  = ("Consolas", 11)
FONT_TICKER = ("Consolas", 12, "bold")

# --- LAUNCHPAD SYSTEM (FIXED) ---
class LaunchpadSystem(ctk.CTkToplevel):
    def __init__(self, master, audio_engine):
        super().__init__(master)
        self.title("MISSION CONTROL // LAUNCHPAD")
        self.geometry("600x400")
        self.configure(fg_color="#050505")
        self.audio = audio_engine
        self.attributes("-topmost", True)

        ctk.CTkLabel(self, text="/// QUICK ACCESS PROTOCOLS", font=FONT_HEADER, text_color=C_CYAN).pack(pady=20)

        self.grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.apps = [
            ("VS CODE", "code", "Deploying Visual Studio Code."),
            ("TERMINAL", "gnome-terminal", "Accessing command line interface."),
            ("BROWSER", "google-chrome", "Opening secure browser."),
            ("FILES", "nautilus", "Accessing file system."),
            ("SPOTIFY", "spotify", "Launching audio subsystem."),
            ("SYSTEM MON", "gnome-system-monitor", "Scanning system vitals."),
            ("GITHUB", "github-desktop", "Connecting to repository."),
            ("DISCORD", "discord", "Opening encrypted comms channel.")
        ]

        for i, (label, cmd, speech) in enumerate(self.apps):
            btn = ctk.CTkButton(
                self.grid_frame,
                text=f"[ {label} ]",
                font=FONT_BOLD,
                fg_color="#111",
                border_width=1,
                border_color=C_GREEN,
                hover_color=C_GREEN_DIM,
                height=60,
                command=lambda c=cmd, s=speech: self.launch_app(c, s)
            )
            btn.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="nsew")

        self.grid_frame.grid_columnconfigure(0, weight=1)
        self.grid_frame.grid_columnconfigure(1, weight=1)

    def launch_app(self, command, speech):
        self.audio.speak(speech)
        try:
            subprocess.Popen(command.split(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except FileNotFoundError:
            self.audio.speak("Target executable not found.")
        self.destroy()

# --- ENIGMA SYSTEM ---
class EnigmaSystem:
    def __init__(self):
        self.key_file = "enigma.key"
        self.load_key()
        self.cipher = Fernet(self.key)
    def load_key(self):
        if os.path.exists(self.key_file):
            with open(self.key_file, "rb") as f: self.key = f.read()
        else:
            self.key = Fernet.generate_key()
            with open(self.key_file, "wb") as f: f.write(self.key)
    def encrypt(self, text): return self.cipher.encrypt(text.encode()).decode()
    def decrypt(self, token):
        try: return self.cipher.decrypt(token.encode()).decode()
        except: return "[INVALID TOKEN]"

# --- UTILS & CLASSES ---
class MediaController:
    def __init__(self): self.current_song = ""; self.is_playing = False
    def get_status(self):
        try:
            status = subprocess.check_output(["playerctl", "status"], text=True, stderr=subprocess.DEVNULL, timeout=0.5).strip()
            self.is_playing = (status == "Playing")
            artist = subprocess.check_output(["playerctl", "metadata", "artist"], text=True, stderr=subprocess.DEVNULL, timeout=0.5).strip()
            title = subprocess.check_output(["playerctl", "metadata", "title"], text=True, stderr=subprocess.DEVNULL, timeout=0.5).strip()
            return f"{artist} - {title}"
        except: return "NO_MEDIA"
    def control(self, command):
        try:
            if command == "next":
                subprocess.Popen(["playerctl", "next"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            elif command == "prev":
                subprocess.Popen(["playerctl", "previous"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            elif command == "playpause":
                subprocess.Popen(["playerctl", "play-pause"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except:
            pass

class NetScanner:
    def get_connected_devices(self):
        try:
            output = subprocess.check_output(["ip", "neigh"], text=True)
            devices = []
            for line in output.splitlines():
                if "REACHABLE" in line or "STALE" in line:
                    parts = line.split();
                    if len(parts) >= 5: devices.append({"ip": parts[0], "mac": parts[4]})
            return devices
        except: return []

class IntelFeed:
    def get_updates(self):
        headlines = ["SYSTEM: OPTIMAL", "LAUNCHPAD: READY", "CAM: STANDBY"]
        try:
            r = requests.get("https://hacker-news.firebaseio.com/v0/topstories.json", timeout=2)
            ids = r.json()[:3]
            for i in ids:
                news = requests.get(f"https://hacker-news.firebaseio.com/v0/item/{i}.json", timeout=2).json()
                headlines.append(f"NEWS: {news['title']}")
        except: headlines.append("OFFLINE MODE")
        return "  ///  ".join(headlines)
class MemorySystem:
    def __init__(self, filename="jarvis_memory.json"):
        self.default_prompt = {"role": "system", "content": "SYSTEM OVERRIDE: You are JARVIS. User: 'Ghost'. Personality: Tactical. Language: English."}

    # Bikin load memory cuma balikin prompt bawaan, ga usah baca file
    def load_memory(self):
        return [self.default_prompt]

    # Bikin fungsi save jadi kosong (ga ngelakuin apa-apa)
    def save_memory(self, history):
        pass

    def wipe_memory(self):
        return [self.default_prompt]

class WeatherService:
    def __init__(self): self.city = "Unknown"; self.country = "ID"; self.temp = 0; self.condition = "Unknown"; self.update_data()
    def update_data(self):
        try:
            loc = requests.get("http://ip-api.com/json/", timeout=2).json()
            self.city = loc.get("city", "Unknown"); lat = loc.get("lat", 0); lon = loc.get("lon", 0)
            if lat != 0:
                w = requests.get(f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true", timeout=2).json().get("current_weather", {})
                self.temp = w.get("temperature", 0); self.condition = "Clear" if w.get("weathercode", 0) <= 3 else "Cloudy"
        except: pass
    def get_briefing(self): return f"Location: {self.city}. Weather: {self.condition}, {self.temp}C."

class AudioEngine:
    def __init__(self, visualizer_callback=None, weather_svc=None):
        pygame.mixer.init()
        self.gen_queue = queue.Queue(); self.play_queue = queue.Queue()
        self.visualizer_callback = visualizer_callback; self.weather_svc = weather_svc
        self.voice = "en-US-BrianNeural"
        self.rate = "0%"


        threading.Thread(target=self.generator_worker, daemon=True).start()
        threading.Thread(target=self.player_worker, daemon=True).start()

    # Pastiin di dalam kurungnya ada parameter rate
    def set_voice(self, voice_name, rate="0%"):
        self.voice = voice_name
        self.rate = rate

    def speak(self, text):
        if text.strip(): self.gen_queue.put(text)

    async def generate_audio_stream(self, text):
        # --- GANTI PARAMETER VOICE JADI DINAMIS ---
        communicate = edge_tts.Communicate(text, self.voice, rate="+10%")
        audio_data = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio": audio_data.write(chunk["data"])
        audio_data.seek(0); return audio_data
    def generator_worker(self):
        loop = asyncio.new_event_loop(); asyncio.set_event_loop(loop)

        # Langsung generate suara greeting ke RAM tanpa bikin file mp3 fisik
        w_rep = self.weather_svc.get_briefing() if self.weather_svc else ""
        startup_text = f"Ghost Protocol V34. Launchpad systems online. {w_rep}"
        try:
            # Langsung panggil fungsi stream yang udah ada
            mp3_fp = loop.run_until_complete(self.generate_audio_stream(startup_text))
            self.play_queue.put(mp3_fp)
        except Exception as e:
            print(f"[STARTUP AUDIO ERR]: {e}")

        # Looping utama chatting
        while True:
            text = self.gen_queue.get()
            if text is None: break
            try:
                mp3_fp = loop.run_until_complete(self.generate_audio_stream(text))
                self.play_queue.put(mp3_fp)
            except Exception as e: print(f"[AUDIO ERR]: {e}")
            self.gen_queue.task_done()
    def player_worker(self):
        while True:
            audio_source = self.play_queue.get()
            if audio_source is None: break
            try:
                if self.visualizer_callback: self.visualizer_callback(True)
                pygame.mixer.music.load(audio_source); pygame.mixer.music.play()
                while pygame.mixer.music.get_busy(): pygame.time.Clock().tick(50)
                if self.visualizer_callback: self.visualizer_callback(False)
                pygame.mixer.music.unload();
                if isinstance(audio_source, io.BytesIO): audio_source.close()
            except: pass
            self.play_queue.task_done()


# --- GRAFIS UI ---
class HUDCanvas(tk.Canvas):
    def __init__(self, master, bg_color=C_BG, **kwargs):
        self.active_model = "qwen2.5-coder:3b"
        super().__init__(master, bg=bg_color, highlightthickness=0, **kwargs)
    def draw_grid_and_corners(self, color=C_GREEN):
        w = self.winfo_width(); h = self.winfo_height()
        for i in range(0, w, 40): self.create_line(i, 0, i, h, fill=C_GREEN_DIM, width=1, dash=(1, 4))
        for i in range(0, h, 40): self.create_line(0, i, w, i, fill=C_GREEN_DIM, width=1, dash=(1, 4))
        cl, cw = 20, 3
        self.create_line(0, 0, cl, 0, fill=color, width=cw); self.create_line(0, 0, 0, cl, fill=color, width=cw)
        self.create_line(w, 0, w-cl, 0, fill=color, width=cw); self.create_line(w, 0, w, cl, fill=color, width=cw)
        self.create_line(0, h, cl, h, fill=color, width=cw); self.create_line(0, h, 0, h-cl, fill=color, width=cw)
        self.create_line(w, h, w-cl, h, fill=color, width=cw); self.create_line(w, h, w, h-cl, fill=color, width=cw)
    def draw_scanline(self, y_pos):
        w = self.winfo_width()
        self.create_line(0, y_pos, w, y_pos, fill=C_GREEN, width=1, stipple="gray50")
class SentinelVisualizer(HUDCanvas):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.is_active = False
        self.song_info = ""
        self.color = C_CYAN # Default JARVIS (Biru/Cyan)
        self.ai_name = "JARVIS"

        # Variabel untuk animasi
        self.inner_radius = 50
        self.target_radius = 50
        self.outer_angle = 0

        self.animate()

    def set_active(self, active):
        self.is_active = active

    def set_color(self, new_color):
        self.color = new_color

    def set_name(self, name):
        self.ai_name = name

    def update_song_info(self, info):
        self.song_info = info

    def animate(self):
        # LOGIKA STANDBY: Tidur pas ga ada lagu & ga ngomong
        if not self.is_active and (not self.song_info or self.song_info == "NO_MEDIA"):
            self.delete("all")
            self.draw_grid_and_corners(self.color)
            w = self.winfo_width(); h = self.winfo_height()
            self.create_text(w/2, h/2, text="[ SYSTEM STANDBY ]", fill=self.color, font=FONT_SMALL)
            self.after(1000, self.animate)
            return

        self.delete("all")

        # Gambar grid latar belakang persis kayak di video
        self.draw_grid_and_corners(self.color)

        w = self.winfo_width(); h = self.winfo_height()
        cx, cy = w / 2, h / 2

        # LOGIKA AUDIO REACTIVE (Getaran Mulus)
        base_rad = min(w, h) * 0.15
        if self.is_active:
            # Loncat-loncat acak ngikutin suara
            if random.random() > 0.4:
                self.target_radius = random.uniform(base_rad * 1.1, base_rad * 1.6)
            else:
                self.target_radius = base_rad
        else:
            self.target_radius = base_rad

        # Linear Interpolation (Lerp) biar getarannya ga patah-patah
        self.inner_radius += (self.target_radius - self.inner_radius) * 0.2

        # 1. GAMBAR CINCIN LUAR YANG MUTER (Garis putus-putus)
        self.outer_angle -= 3 # Kecepatan muter
        outer_rad = base_rad * 2.2
        for i in range(0, 360, 30):
            start_ang = i + self.outer_angle
            self.create_arc(cx - outer_rad, cy - outer_rad, cx + outer_rad, cy + outer_rad,
                            start=start_ang, extent=15, outline=self.color, style="arc", width=2)

        # 2. GAMBAR EFEK GLOWING (Lingkaran bayangan)
        glow_rad = self.inner_radius + 15
        self.create_oval(cx - glow_rad, cy - glow_rad, cx + glow_rad, cy + glow_rad,
                         outline=self.color, width=1, stipple="gray25")

        # 3. GAMBAR INTI LINGKARAN BERDENYUT
        self.create_oval(cx - self.inner_radius, cy - self.inner_radius, cx + self.inner_radius, cy + self.inner_radius,
                         outline=self.color, width=4, fill="#050505")

        # 4. TEKS NAMA AI DI TENGAH
        self.create_text(cx, cy, text=self.ai_name, fill=self.color, font=("Consolas", 16, "bold"))

        # INFO LAGU (Kalo ada)
        if self.song_info and self.song_info != "NO_MEDIA":
            self.create_text(20, 20, text="▶ NOW PLAYING:", fill=self.color, font=("Consolas", 10), anchor="w")
            self.create_text(20, 40, text=self.song_info[:35], fill=C_TEXT, font=("Consolas", 12, "bold"), anchor="w")

        self.after(40, self.animate) # 25 FPS, super mulus dan enteng!

class SentinelFaceLock(ctk.CTkLabel):
    def __init__(self, master, on_unlock_callback=None):
        super().__init__(master, text="INITIALIZING ASCII PROTOCOL...", font=("Courier", 10), text_color=C_GREEN, justify="left")
        self.on_unlock = on_unlock_callback
        self.cap = None
        self.is_locked = True
        self.scan_counter = 0
        self.frame_skip = 0

        self.ascii_chars = " @%#*+=-:. "

        self.start_camera()
        self.update_feed()

    def start_camera(self):
        if self.cap is None: self.cap = cv2.VideoCapture(0)

    def stop_camera(self):
        if self.cap is not None: self.cap.release(); self.cap = None; print(">> CAMERA KILLED")

    def frame_to_ascii(self, frame, new_width=60):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        height, width = gray.shape
        aspect_ratio = height / width / 1.6
        new_height = int(new_width * aspect_ratio)
        resized_gray = cv2.resize(gray, (new_width, new_height))

        ascii_str = ""
        for pixel_val in resized_gray.flatten():
            ascii_str += self.ascii_chars[pixel_val // 28]

        ascii_img = ""
        for i in range(0, len(ascii_str), new_width):
            ascii_img += ascii_str[i:i+new_width] + "\n"

        return ascii_img

    def update_feed(self):
        if not self.is_locked: self.stop_camera(); return

        if self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                self.frame_skip += 1
                if self.frame_skip % 2 != 0: self.after(30, self.update_feed); return

                frame_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                faces = face_cascade.detectMultiScale(frame_gray, 1.1, 4)

                frame_display = cv2.flip(frame, 1)

                if len(faces) > 0:
                    self.scan_counter += 1
                    status_text = f"TARGET ACQUIRED... MATCHING ({self.scan_counter*10}%)"
                else:
                    self.scan_counter = 0
                    status_text = "SCANNING SECTOR..."

                ascii_art = self.frame_to_ascii(frame_display)
                final_display = f"{ascii_art}\n>> {status_text}"
                self.configure(text=final_display, image=None)

                if self.scan_counter > 8: self.unlock_system()

        self.after(50, self.update_feed)

    def unlock_system(self):
        self.is_locked = False; self.stop_camera()
        self.configure(text="\n\n\n[ IDENTITY CONFIRMED ]\n\nACCESS GRANTED\n\nUSER: GHOST", font=FONT_BOLD, fg_color="#050505", text_color=C_GREEN)
        if self.on_unlock: self.on_unlock()

class SentinelGraph(HUDCanvas):
    def __init__(self, master, color=C_GREEN, **kwargs):
        super().__init__(master, **kwargs)
        self.data = [0] * 60; self.color = color; self.extra = ""; self.scan_y = 0
    def add_value(self, val, extra=""):
        self.data.pop(0); self.data.append(val); self.extra = extra; self.draw()
    def draw(self):
        self.delete("all"); self.draw_grid_and_corners(self.color)
        self.scan_y += 2;
        if self.scan_y > self.winfo_height(): self.scan_y = 0
        self.draw_scanline(self.scan_y)
        w = self.winfo_width(); h = self.winfo_height(); max_val = max(self.data) if max(self.data) > 0 else 100
        points = []
        for i, val in enumerate(self.data):
            x = i * (w / len(self.data)); y = h - ((val / max_val) * (h * 0.8)) if max_val > 0 else h
            points.extend([x, y])
        if len(points) > 4:
            self.create_polygon(points + [w, h, 0, h], fill=self.color, outline="", stipple="gray12")
            self.create_line(points, fill=self.color, width=2)
            self.create_text(w-10, 20, text=f"{int(self.data[-1])}", fill=self.color, font=FONT_BOLD, anchor="e")
            if self.extra: self.create_text(20, 20, text=self.extra, fill=self.color, font=("Consolas", 10, "bold"), anchor="w")

class CyberTicker(tk.Canvas):
    def __init__(self, master, **kwargs):
        if 'bg' not in kwargs: kwargs['bg'] = "#050505"
        if 'highlightthickness' not in kwargs: kwargs['highlightthickness'] = 0
        if 'height' not in kwargs: kwargs['height'] = 30
        super().__init__(master, **kwargs)
        self.text = "INITIALIZING..."; self.offset = 0; self.feed = IntelFeed()
        self.update_content(); self.animate()
    def update_content(self): threading.Thread(target=self._fetch).start(); self.after(60000, self.update_content)
    def _fetch(self): self.text = f"  +++  {self.feed.get_updates()}  +++  "
    def animate(self):
        self.delete("all"); w = self.winfo_width()
        self.create_text(w - self.offset, 15, text=self.text, fill=C_YELLOW, font=FONT_TICKER, anchor="w")
        self.offset += 2;
        if self.offset > w + len(self.text)*8: self.offset = 0
        self.create_rectangle(0, 0, 100, 30, fill="#111", outline="")
        self.create_text(50, 15, text="LIVE FEED", fill=C_ALERT, font=FONT_BOLD)
        self.after(70, self.animate)

# --- MAIN APP ---
class JarvisUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("JARVIS // V34.1 LAUNCHPAD FIXED")
        self.geometry("1600x900")
        self.configure(fg_color=C_BG)

        self.grid_columnconfigure(0, weight=1); self.grid_columnconfigure(1, weight=2); self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(0, weight=1); self.grid_rowconfigure(1, weight=1); self.grid_rowconfigure(2, weight=0)

        self.media_ctrl = MediaController(); self.net_scanner = NetScanner(); self.weather_svc = WeatherService()
        self.memory = MemorySystem(); self.enigma = EnigmaSystem()
        self.chat_history = self.memory.load_memory()

        # --- SISTEM AGENDA BARU ---
        self.agenda_file = "jarvis_agenda.json"
        if not os.path.exists(self.agenda_file):
            with open(self.agenda_file, "w") as f:
                json.dump(["Selesain modul evaluasi supplier Chitose", "Latihan bass buat gig UNEAS"], f)

        self.is_listening = False; self.connected_devices_count = 0; self.info_cycle = 0; self.last_net_io = psutil.net_io_counters()


        # JANGAN DIHAPUS: Ini yang nggambar UI-nya!
        self.setup_ui()
        self.start_monitoring()

        self.audio_engine = AudioEngine(visualizer_callback=self.update_visuals, weather_svc=self.weather_svc)
        self.recognizer = sr.Recognizer(); self.microphone = sr.Microphone()

    # --- FUNGSI AGENDA ---
    def load_agenda(self):
        try:
            with open(self.agenda_file, "r") as f: return json.load(f)
        except: return []

    def save_agenda(self, tasks):
        with open(self.agenda_file, "w") as f: json.dump(tasks, f)

    def run_proactive_briefing(self):
        self.update_chat("\n> INITIATING PROACTIVE BRIEFING...\n")
        threading.Thread(target=self._briefing_worker, daemon=True).start()

    def _briefing_worker(self):
        tasks = self.load_agenda()
        task_text = ", ".join(tasks) if tasks else "No pending tasks."
        weather = self.weather_svc.get_briefing()
        time_now = datetime.datetime.now().strftime("%H:%M")

        # Prompt dibikin lebih galak biar dia nggak bikin format email
        prompt = f"System data: Time is {time_now}. {weather}. Agenda: {task_text}. You are a voice assistant talking directly to your boss, Mr Ghost. Give a concise, spoken daily briefing. STRICTLY NO emails, NO 'Best regards', and NO asterisks (*) or markdown."

        try:
            res = ollama.chat(model='qwen2.5-coder:3b', messages=[{'role': 'user', 'content': prompt}])

            # Babat habis tanda bintang biar nggak dibacain
            briefing_text = res['message']['content'].replace('*', '').strip()

            # Pake nama AI yang lagi aktif
            ai_name = getattr(self, 'active_ai', 'JARVIS')
            self.update_chat(f"> {ai_name}: {briefing_text}\n")
            self.audio_engine.speak(briefing_text)
        except Exception as e:
            self.audio_engine.speak("Identity confirmed. Welcome back, Ghost. Systems optimal.")

    def setup_ui(self):
        self.pnl_wave = self.create_hud_frame(self, "AUDIO_PHASE", 0, 0)
        self.visualizer = SentinelVisualizer(self.pnl_wave); self.visualizer.pack(fill="both", expand=True, padx=2, pady=2)

        self.pnl_hw = self.create_hud_frame(self, "HARDWARE_STATUS", 0, 2)
        f_cpu = ctk.CTkFrame(self.pnl_hw, fg_color="transparent"); f_cpu.pack(fill="both", expand=True, padx=5, pady=5)
        ctk.CTkLabel(f_cpu, text="CPU_CORE", font=FONT_SMALL, text_color=C_GREEN).pack(anchor="w")
        self.cpu_graph = SentinelGraph(f_cpu, color=C_GREEN); self.cpu_graph.pack(fill="both", expand=True)
        f_ram = ctk.CTkFrame(self.pnl_hw, fg_color="transparent"); f_ram.pack(fill="both", expand=True, padx=5, pady=5)
        ctk.CTkLabel(f_ram, text="MEM_MODULE", font=FONT_SMALL, text_color=C_CYAN).pack(anchor="w")
        self.ram_graph = SentinelGraph(f_ram, color=C_CYAN); self.ram_graph.pack(fill="both", expand=True)

        self.pnl_cam = self.create_hud_frame(self, "BIOMETRIC_AUTH", 1, 0)
        try: self.cam_feed = SentinelFaceLock(self.pnl_cam, on_unlock_callback=self.on_face_unlocked); self.cam_feed.pack(fill="both", expand=True, padx=2, pady=2)
        except: ctk.CTkLabel(self.pnl_cam, text="CAM ERR", text_color=C_ALERT).pack()

        self.pnl_main = self.create_hud_frame(self, "COMMAND_CENTER", 0, 1, rowspan=2)
        self.info_lbl = ctk.CTkLabel(self.pnl_main, text="LOCKED // AWAITING ID", font=FONT_HEADER, text_color=C_ALERT, anchor="w")
        self.info_lbl.pack(fill="x", padx=20, pady=(20, 10))
        self.chat_display = ctk.CTkTextbox(self.pnl_main, font=FONT_MONO, fg_color="#080808", text_color=C_GREEN, wrap="word", border_width=0)
        self.chat_display.pack(fill="both", expand=True, padx=15, pady=10)

        self.input_frame = ctk.CTkFrame(self.pnl_main, fg_color="#111", border_width=1, border_color=C_GREEN, corner_radius=0)
        self.input_frame.pack(fill="x", padx=25, pady=(15, 25))
        ctk.CTkLabel(self.input_frame, text="Ghost@Jarvis:~#", font=FONT_BOLD, text_color=C_GREEN).pack(side="left", padx=10)
        self.entry = ctk.CTkEntry(self.input_frame, placeholder_text="Command...", font=FONT_MONO, fg_color="#111", border_width=0, text_color=C_TEXT, height=40)
        self.entry.pack(side="left", fill="both", expand=True)
        self.entry.bind("<Return>", self.send_message)

        cmds = [
            ("[ VOX ]", self.toggle_voice_input, C_GREEN),
            ("[ JARVIS ]", self.toggle_ai_persona, C_CYAN),
            ("[ EYE ]", self.analyze_vision, C_CYAN),
            ("[ NET ]", self.scan_lan, C_CYAN),
            ("[ LNCH ]", self.open_launchpad, C_CYAN),
            ("[ ENC ]", self.encrypt_input, C_YELLOW),
            ("[ DEC ]", self.decrypt_input, C_YELLOW)
        ]

        for txt, cmd, col in cmds:
            btn = ctk.CTkButton(self.input_frame, text=txt, width=40, font=FONT_BOLD, fg_color="#222", hover_color=col, text_color=col, command=cmd)
            btn.pack(side="right", padx=2)
            if txt == "[ VOX ]": self.btn_vox = btn
            if txt == "[ JARVIS ]": self.btn_ai = btn

        self.pnl_net = self.create_hud_frame(self, "NETWORK_UPLINK", 1, 2)
        self.net_lbl = ctk.CTkLabel(self.pnl_net, text="-- KB/s", font=FONT_BOLD, text_color=C_CYAN, anchor="e")
        self.net_lbl.pack(fill="x", padx=10, pady=5)
        self.net_graph = SentinelGraph(self.pnl_net, color=C_CYAN); self.net_graph.pack(fill="both", expand=True, padx=5, pady=5)
        self.ticker = CyberTicker(self, height=35); self.ticker.grid(row=2, column=0, columnspan=3, sticky="ew", padx=2, pady=2)

    def create_hud_frame(self, parent, title, row, col, rowspan=1, colspan=1):
        f = ctk.CTkFrame(parent, fg_color=C_BG, corner_radius=0, border_width=0)
        f.grid(row=row, column=col, rowspan=rowspan, columnspan=colspan, sticky="nsew", padx=2, pady=2)
        ctk.CTkFrame(f, fg_color="#111", height=30, corner_radius=0).pack(fill="x", side="top")
        ctk.CTkLabel(f, text=f"/// {title}", font=FONT_HEADER, text_color=C_GREEN, bg_color="#111").place(x=5, y=2)
        return f

    def open_launchpad(self): LaunchpadSystem(self, self.audio_engine)
    def encrypt_input(self):
        text = self.entry.get();
        if not text: return
        enc = self.enigma.encrypt(text); self.entry.delete(0, "end"); self.entry.insert(0, enc)
        self.update_chat(f"\n> ENIGMA: SECURED.\n> TOKEN: {enc[:20]}...\n"); self.audio_engine.speak("Encrypted.")
    def decrypt_input(self):
        text = self.entry.get();
        if not text: return
        dec = self.enigma.decrypt(text); self.update_chat(f"\n> ENIGMA: DECRYPTED.\n> MESSAGE: {dec}\n"); self.audio_engine.speak("Decrypted.")

    def on_face_unlocked(self):
        self.info_lbl.configure(text="ACCESS GRANTED | USER: GHOST", text_color=C_GREEN)
        self.update_chat("\n> BIOMETRIC SCAN COMPLETE.\n> SYSTEM UNLOCKED.\n")
        self.run_proactive_briefing()

    def update_visuals(self, is_active):
        if hasattr(self, 'visualizer'): self.visualizer.set_active(is_active)

    def start_monitoring(self):
        cpu = psutil.cpu_percent(); ram = psutil.virtual_memory().percent
        self.cpu_graph.add_value(cpu); self.ram_graph.add_value(ram)
        if "ACCESS GRANTED" in self.info_lbl.cget("text"):
            self.info_cycle += 1
            if self.info_cycle % 15 < 5: self.info_lbl.configure(text=f"USER: GHOST | STATUS: ONLINE | TIME: {datetime.datetime.now().strftime('%H:%M:%S')}")
            elif self.info_cycle % 15 < 10: self.info_lbl.configure(text=f"SECTOR: {self.weather_svc.city.upper()} | REGION: {self.weather_svc.country.upper()}")
            else: self.info_lbl.configure(text=f"ATMOS: {self.weather_svc.condition.upper()} | TEMP: {self.weather_svc.temp}C")
        curr_net = psutil.net_io_counters()
        recv = (curr_net.bytes_recv - self.last_net_io.bytes_recv) / 1024; self.last_net_io = curr_net
        self.net_lbl.configure(text=f"RX: {int(recv)} KB/s")
        display_val = recv + (random.randint(5, 10) if recv < 5 else 0)
        dev_text = f"DEVICES: {self.connected_devices_count}" if self.connected_devices_count > 0 else "SCANNING..."
        self.net_graph.add_value(display_val, extra=dev_text)
        self.visualizer.update_song_info(self.media_ctrl.get_status())
        if int(time.time()) % 10 == 0:
            self.connected_devices_count = len(self.net_scanner.get_connected_devices())
            if int(time.time()) % 300 == 0: self.weather_svc.update_data()
        self.after(1000, self.start_monitoring)

    def analyze_vision(self):
        self.audio_engine.speak("Visual analysis initiated."); self.update_chat("> VISION: WAKING CAMERA...\n"); threading.Thread(target=self._vision_thread).start()
    def _vision_thread(self):
        cap = cv2.VideoCapture(0); time.sleep(1); ret, frame = cap.read(); cap.release()
        if ret:
            self.update_chat("> VISION: CAPTURED. ANALYZING...\n"); path = "temp_vision.jpg"; cv2.imwrite(path, frame)
            try:
                res = ollama.chat(model='moondream', messages=[{'role': 'user', 'content': 'Describe this.', 'images': [path]}])
                desc = res['message']['content']; self.update_chat(f"> VISION: {desc}\n"); self.audio_engine.speak(desc)
            except Exception as e: self.update_chat(f"> VISION AI ERROR: {e}\n")
        else: self.update_chat("> VISION ERROR: CANNOT CAPTURE FRAME.\n")

    def scan_lan(self):
        self.update_chat("> SCANNING LAN...\n"); self.audio_engine.speak("Scanning network.")
        devs = self.net_scanner.get_connected_devices(); self.connected_devices_count = len(devs)
        msg = "\n".join([f"{d['ip']} - {d['mac']}" for d in devs]) if devs else "NO DEVICES"
        self.update_chat(f"> DEVICES:\n{msg}\n")
    def toggle_ai_persona(self):
        if not hasattr(self, 'active_ai') or self.active_ai == "JARVIS":
            self.active_model = "qwen2.5:3b"
            self.active_ai = "FRIDAY"
            self.audio_engine.set_voice("en-US-AvaNeural", rate="+0%")
            self.btn_ai.configure(text="[ FRIDAY ]", text_color="#ff3399", hover_color="#cc0066")
            self.chat_display.configure(text_color="#ffaa00")
            self.visualizer.set_color("#ffaa00")
            self.visualizer.set_name("FRIDAY")

            prompt = (
                "SYSTEM OVERRIDE: You are FRIDAY, a highly advanced AI persona. The user is your boss, Mr Ghost. "
                "ALWAYS address him strictly as 'Mr Ghost' or 'Sir'. Never say you are a computer program or an AI language model. "
                "Your Personality: Casual, cheerful, supportive. Use Casual English. Focus on life-balance, music, Nature, Tech, casual chats. "
                "Do not be overly formal. Reply concisely without asterisks."
            )
            self.memory.default_prompt = {"role": "system", "content": prompt}
            # KUNCI: Bersihin memori pas ganti jiwa
            self.chat_history = [self.memory.default_prompt]

            self.update_chat("\n> SYSTEM OVERRIDE: FRIDAY ONLINE.\n")
            self.audio_engine.speak("System override complete. FRIDAY is online and ready for action. What's the master plan for today, Mr Ghost? Or we just can do a chit chat too!")
        else:
            self.active_ai = "JARVIS"
            self.active_model = "qwen2.5-coder:3b"
            self.audio_engine.set_voice("en-US-BrianNeural", rate="+10%")
            self.btn_ai.configure(text="[ JARVIS ]", text_color=C_CYAN, hover_color=C_GREEN)
            self.chat_display.configure(text_color=C_GREEN)
            self.visualizer.set_color(C_CYAN)
            self.visualizer.set_name("JARVIS")


            prompt = (
                "SYSTEM OVERRIDE: You are JARVIS, a highly sophisticated tactical AI. The user is your boss, Mr Ghost. "
                "ALWAYS address him strictly as 'Mr Ghost' or 'Sir'. Never say you are a computer program or an AI language model. "
                "Your Personality: Tactical, professional, slightly sarcastic. Language: Formal English. Focus on IT, Coding, and Fedora Linux. "
                "Reply concisely without asterisks."
            )

            self.memory.default_prompt = {"role": "system", "content": prompt}
            # KUNCI: Bersihin memori pas ganti jiwa
            self.chat_history = [self.memory.default_prompt]

            self.update_chat("\n> SYSTEM OVERRIDE: JARVIS ONLINE.\n")
            self.audio_engine.speak("Jarvis online. Awaiting commands, Sir.")
    def toggle_voice_input(self):
        if not self.is_listening:
            self.is_listening = True; self.btn_vox.configure(fg_color=C_ALERT, text="[ REC ]"); self.update_chat("\n> LISTENING...\n"); threading.Thread(target=self.listen_thread).start()
        else: self.is_listening = False; self.btn_vox.configure(fg_color="#222", text="[ VOX ]")

    def listen_thread(self):
        try:
            with self.microphone as source: self.recognizer.adjust_for_ambient_noise(source); audio = self.recognizer.listen(source, timeout=5)
            text = self.recognizer.recognize_google(audio); self.entry.delete(0, "end"); self.entry.insert(0, text); self.send_message()
        except: self.update_chat("> VOICE ERROR\n")
        finally: self.is_listening = False; self.btn_vox.configure(fg_color="#222", text="[ VOX ]")

    def search_web(self, query):
        try:
            from duckduckgo_search import DDGS
            # Panggil tanpa 'with' biar aman dari konflik asyncio di thread
            results = DDGS().text(query, max_results=3)
            if results:
                # Pake .get() biar ga crash misal key 'body' berubah nama dari sananya
                return "\n".join([f"- {r.get('title', '')}: {r.get('body', '')}" for r in results])
        except Exception as e:
            print(f"\n[DEBUG NETRUNNER ERROR]: {e}") # Muncul di terminal asli lo
            return "Search Error"
        return "No results."

    def scrape_website(self, url):
        try:
            import requests
            from bs4 import BeautifulSoup
            # Header penyamaran tingkat dewa
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5'
            }
            # Timeout agak dipanjangin
            response = requests.get(url, headers=headers, timeout=8)
            soup = BeautifulSoup(response.text, 'html.parser')

            # Coba ambil dari paragraf dulu
            paragraphs = soup.find_all('p')
            text = " ".join([p.get_text() for p in paragraphs])

            # Kalau website-nya ga pake tag <p>, sedot semua teksnya
            if len(text.strip()) < 50:
                text = soup.get_text(separator=' ', strip=True)

            return text[:3000]
        except Exception as e:
            # Errornya di-print ke terminal biar gampang di-debug
            print(f"[SCRAPE ERR di {url}]: {e}")
            return ""

    def dynamic_macro_response(self, action_context):
        ai_name = getattr(self, 'active_ai', 'JARVIS')
        # Ambil model dinamis yang lagi dipake (Qwen Coder buat Jarvis, Qwen biasa buat Friday)
        model_name = getattr(self, 'active_model', 'qwen2.5-coder:3b')

        # Prompt "Todong" biar dia jawabnya super singkat dan ga mikir lama
        prompt = f"The user just commanded to: '{action_context}'. Acknowledge this action in 1 very short sentence. Stay in your {ai_name} persona. DO NOT use asterisks."

        def _generate():
            try:
                # Panggil Ollama secara tertutup (ga masuk ke self.chat_history)
                temp_history = [
                    self.memory.default_prompt,
                    {'role': 'user', 'content': prompt}
                ]
                # Tambahin keep_alive dan num_ctx: 512 biar enteng banget
                res = ollama.chat(
                    model=model_name,
                    messages=temp_history,
                    keep_alive='1h',
                    options={'temperature': 0.8, 'num_ctx': 512}
                )
                reply = res['message']['content'].replace('*', '').strip()

                self.update_chat(f"> {ai_name}: {reply}\n")
                self.audio_engine.speak(reply)
            except Exception as e:
                pass # Kalau error, yaudah biarin aja aplikasinya tetep jalan

        # Jalanin proses mikirnya di thread terpisah biar PC lo ga nge-freeze
        threading.Thread(target=_generate, daemon=True).start()

    def send_message(self, event=None):
        text = self.entry.get();
        if not text: return
        self.entry.delete(0, "end"); self.update_chat(f"\nGhost@Jarvis:~# {text}\n")
        cmd = text.lower()

        if "forget" in cmd: self.chat_history = self.memory.wipe_memory(); self.update_chat("> MEMORY WIPED.\n"); return
        if "switch to friday" in cmd or "switch to jarvis" in cmd: self.toggle_ai_persona(); return
        if "next song" in cmd: self.media_ctrl.control("next"); return
        if "scan" in cmd: self.scan_lan(); return

        # --- SHORTCUT KENDALI MEDIA DIRECT ---
        if cmd.strip() in ["play", "pause", "putar", "stop"]:
            self.update_chat("> SYSTEM: TOGGLING MEDIA PLAYBACK...\n")
            self.media_ctrl.control("playpause")
            return

        if cmd.strip() in ["next", "selanjutnya", "skip"]:
            self.update_chat("> SYSTEM: SKIPPING TO NEXT TRACK...\n")
            self.media_ctrl.control("next")
            return

        if cmd.strip() in ["prev", "previous", "kembali"]:
            self.update_chat("> SYSTEM: RETURNING TO PREVIOUS TRACK...\n")
            self.media_ctrl.control("prev")
            return

        if "buka youtube dan cari" in cmd or "open youtube and search" in cmd:
            # Potong kalimat buat nyari keyword setelah kata "cari" atau "search"
            keyword = text.split("cari")[-1].strip() if "cari" in cmd else text.split("search")[-1].strip()

            if keyword:
                self.update_chat(f"> NETRUNNER: LAUNCHING YOUTUBE SEARCH FOR '{keyword.upper()}'...\n")
                self.audio_engine.speak(f"Opening YouTube and searching for {keyword}, Sir.")

                # Pakai library bawaan python 'webbrowser' buat buka link langsung
                import webbrowser
                url = f"https://www.youtube.com/results?search_query={keyword.replace(' ', '+')}"
                webbrowser.open(url)
            else:
                # Kalau cuma bilang "buka youtube" tanpa keyword
                self.update_chat(f"> NETRUNNER: OPENING YOUTUBE...\n")
                self.audio_engine.speak("Opening YouTube, Sir.")
                import webbrowser
                webbrowser.open("https://www.youtube.com")
            return

      # --- OTOMASI SPOTIFY & PLAY LAGU ---
        if "buka spotify" in cmd or "open spotify" in cmd:
            self.update_chat("> SYSTEM: DEPLOYING AUDIO SUBSYSTEM...\n")

            # Panggil fungsi basa-basi dinamisnya di sini!
            self.dynamic_macro_response("open the Spotify app to play music")

            # Eksekusi aplikasinya (bakal jalan instan tanpa nunggu AI kelar mikir)
            try:
                subprocess.Popen(["spotify"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except FileNotFoundError:
                try:
                    subprocess.Popen(["flatpak", "run", "com.spotify.Client"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                except FileNotFoundError:
                    self.update_chat("> SYSTEM ERROR: SPOTIFY NOT FOUND.\n")
                    return

            if "putar" in cmd or "play" in cmd:
                def play_delayed():
                    time.sleep(4)
                    self.media_ctrl.control("playpause")
                threading.Thread(target=play_delayed, daemon=True).start()
            return
        # --- FITUR TAMBAH/HAPUS AGENDA ---
        if cmd.startswith("add task:"):
            task = text[9:].strip()
            agenda = self.load_agenda()
            agenda.append(task)
            self.save_agenda(agenda)
            self.update_chat(f"> TASK ADDED: {task}\n")
            self.audio_engine.speak("Task appended to agenda.")
            return

        if cmd.startswith("clear agenda"):
            self.save_agenda([])
            self.update_chat(f"> AGENDA CLEARED.\n")
            self.audio_engine.speak("Agenda cleared.")
            return

        threading.Thread(target=self.ask_ollama, args=(text,)).start()

    def ask_ollama(self, text):
        prompt = text
        ai_name = getattr(self, 'active_ai', 'JARVIS')

        # 1. LOGIKA NEWS
        if "news" in text.lower() or "berita" in text.lower():
            self.update_chat("> NETRUNNER: FETCHING INTEL FEED...\n")
            news_data = self.ticker.feed.get_updates()
            prompt = f"User asks for news. Here are the latest tech headlines: {news_data}. Summarize them quickly."

        # 2. LOGIKA CUACA KHUSUS (ANTI-GAGAL)
        elif any(t in text.lower() for t in ["weather", "cuaca", "suhu"]):
            self.update_chat("> NETRUNNER: ACCESSING METEOROLOGICAL SATELLITE...\n")
            try:
                import requests
                words = text.lower().replace('?', '').split()
                city = ""
                if "in" in words: city = words[words.index("in") + 1]
                elif "di" in words: city = words[words.index("di") + 1]

                if city:
                    w_res = requests.get(f"https://wttr.in/{city}?format=%l:+%C,+%t", timeout=4).text
                    weather_data = w_res
                else:
                    weather_data = self.weather_svc.get_briefing()
            except Exception as e:
                weather_data = self.weather_svc.get_briefing()

            prompt = f"User asks: {text}\nSystem Weather Data: {weather_data}. Tell the user the weather naturally in your persona."

        # --- LOGIKA DEEP RESEARCH ---
        elif "deep research" in text.lower() or "riset mendalam" in text.lower():
            query = text.lower().replace("jarvis", "").replace("friday", "").replace("deep research", "").replace("riset mendalam", "").replace("about", "").replace("tentang", "").strip()

            self.update_chat(f"> NETRUNNER: INITIATING DEEP RESEARCH PROTOCOL FOR '{query.upper()}'...\n")
            self.audio_engine.speak("Initiating deep research protocol.")

            try:
                # PAKE MESIN PENCARI BING CADANGAN
                search_results = self.stealth_search(query)

                if not search_results:
                    self.update_chat("> NETRUNNER ERR: UPLINK BLOCKED BY SEARCH ENGINE.\n")
                    prompt = f"System Error: Search firewall blocked the data request for '{query}'. Reply with a single, direct spoken sentence to the user (Mr Ghost). STRICTLY NO letters, NO 'Best regards', NO emails, and NO asterisks."
                else:
                    scraped_context = ""
                    for url in search_results:
                        self.update_chat(f"> NETRUNNER: EXTRACTING DATA FROM [{url[:35]}...]...\n")
                        content = self.scrape_website(url)
                        if content:
                            scraped_context += f"\nURL: {url}\nCONTENT: {content}\n---\n"

                    if scraped_context:
                        self.update_chat("> NETRUNNER: DATA EXTRACTED. ANALYZING...\n")
                        prompt = f"User wants a deep research about: '{query}'. Based ONLY on the scraped data, provide a comprehensive summary. Write in flowing conversational paragraphs. STRICTLY NO bullet points, NO lists, NO markdown, and NO symbols like # or *. Always cite the Source URL naturally.\n\nWEB DATA:\n{scraped_context}"
                    else:
                        self.update_chat("> NETRUNNER ERR: TARGET SITES REJECTED CONNECTION.\n")
                        prompt = f"System Error: Target websites blocked the extraction for '{query}'. Reply with a single, direct spoken sentence to the user (Mr Ghost). STRICTLY NO letters, NO 'Best regards', NO emails, and NO asterisks."

            except Exception as e:
                self.update_chat(f"> NETRUNNER FATAL ERR: {e}\n")
                prompt = f"System Error: Connection to external network failed for '{query}'. Reply with a single, direct spoken sentence to the user (Mr Ghost). STRICTLY NO letters, NO 'Best regards', NO emails, and NO asterisks."

        # 3. LOGIKA SEARCH WEB (Buat pencarian selain cuaca)
        elif any(t in text.lower() for t in ["search", "price", "cari di internet"]):
            self.update_chat("> NETRUNNER: SEARCHING WEB...\n")
            ctx = self.search_web(text)
            prompt = f"User: {text}\nWeb Context: {ctx}\nAnswer based on context. If context is 'Search Error', just say 'Network uplink failed'."

        # 4. LOGIKA AGENDA
        elif any(t in text.lower() for t in ["plan", "task", "agenda", "jadwal", "rencana"]):
            tasks = self.load_agenda()
            task_text = ", ".join(tasks) if tasks else "No pending tasks."
            prompt = f"User asks: {text}\nSystem Note: The user's actual agenda is: {task_text}. Tell the user their agenda in your persona."

        # --- PREPARATION OLLAMA SYSTEM ---
        self.chat_history = [self.memory.default_prompt]
        self.chat_history.append({'role': 'user', 'content': prompt})

        try:
            # Setup variabel dinamis buat context window & temperature
            is_research = "deep research" in text.lower() or "riset mendalam" in text.lower()
            ctx_size = 4096 if is_research else 1024
            current_temp = 0.5 if is_research else 0.2

            # Eksekusi Ollama Stream
            stream = ollama.chat(
                model=getattr(self, 'active_model', 'qwen2.5-coder:3b'),
                messages=self.chat_history,
                stream=True,
                keep_alive='1h',
                options={
                    'temperature': current_temp,
                    'num_ctx': ctx_size,
                    'repeat_penalty': 1.2
                }
            )

            full_resp = ""; self.update_chat(f"> {ai_name}: ", newline=False); buffer = ""

            for chunk in stream:
                message = chunk.get('message', {})
                c = message.get('content', '')

                if not c:
                    continue

                buffer += c; full_resp += c; self.update_chat(c, newline=False)

                # JURUS ANTI-DELAY: SENTENCE SLICING CORNER
                while True:
                    match = re.search(r'([!?\n]|\.\s)', buffer)
                    if not match:
                        break

                    cut_idx = match.end()
                    sentence = buffer[:cut_idx]
                    buffer = buffer[cut_idx:]

                    clean_text = re.sub(r'[*#_>-]', '', sentence)
                    if clean_text.strip():
                        self.audio_engine.speak(clean_text)

            # Bersihin sisa buffer terakhir di ujung obrolan
            if buffer.strip():
                clean_text = re.sub(r'[*#_>-]', '', buffer)
                self.audio_engine.speak(clean_text)

            self.chat_history.append({'role': 'assistant', 'content': full_resp})
            self.update_chat("\n")

        except Exception as e:
            self.update_chat(f"\n[ERROR]: {e}\n")

    # ==========================================
    # TARUH FUNGSI STEALTH SEARCH DI LUAR SINI (Sejajar dengan update_chat)
    # ==========================================
    def stealth_search(self, query):
        import requests
        import re
        import urllib.parse

        # --- STRATEGI 1: WIKIPEDIA FULL-TEXT SEARCH DENGAN KTP AKADEMIK ---
        try:
            # WIKIPEDIA WAJIB PAKE USER-AGENT. Kalau polosan, langsung diblokir 403.
            headers_wiki = {
                'User-Agent': 'Jarvis-Fedora-Terminal/1.0 (Academic Research; contact: admin@localhost)'
            }
            safe_query = urllib.parse.quote(query)
            wiki_url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={safe_query}&utf8=&format=json"

            res = requests.get(wiki_url, headers=headers_wiki, timeout=5)

            # Pastikan respon sukses (200 OK)
            if res.status_code == 200:
                search_results = res.json().get('query', {}).get('search', [])

                # JURUS ANTI-BUNTU: Potong 3 kata pertama kalau hasil kosong
                if not search_results and len(query.split()) > 3:
                    short_query = " ".join(query.split()[:3])
                    safe_short = urllib.parse.quote(short_query)
                    wiki_url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={safe_short}&utf8=&format=json"
                    res = requests.get(wiki_url, headers=headers_wiki, timeout=5)
                    if res.status_code == 200:
                        search_results = res.json().get('query', {}).get('search', [])

                if search_results:
                    links = []
                    for item in search_results:
                        title = urllib.parse.quote(item['title'])
                        links.append(f"https://en.wikipedia.org/wiki/{title}")
                        if len(links) >= 2:
                            break
                    if links:
                        return links
        except Exception as e:
            print(f"[WIKI API ERR]: {e}")

        # --- STRATEGI 2: YAHOO SEARCH (BACKUP ANTI BADAI) ---
        try:
            print("\n[NETRUNNER]: WIKI FAILED. ENGAGING YAHOO SEARCH...")
            headers_yahoo = {
                'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:125.0) Gecko/20100101 Firefox/125.0'
            }
            yahoo_url = f"https://search.yahoo.com/search?p={urllib.parse.quote(query)}"
            res = requests.get(yahoo_url, headers=headers_yahoo, timeout=5)

            # Tangkap link secara brutal pakai Regex
            all_urls = re.findall(r'https?://[^\s<>"\'=]+', res.text)
            links = []

            for link in all_urls:
                if "yahoo" not in link and "bing" not in link and "w3.org" not in link:
                    c_url = link.split('&')[0]
                    if c_url not in links and c_url.startswith("http"):
                        links.append(c_url)
                if len(links) >= 2:
                    return links
        except Exception as e:
            print(f"[YAHOO BACKUP ERR]: {e}")

        return []

    def update_chat(self, text, newline=True):
        self.chat_display.configure(state="normal"); self.chat_display.insert("end", text)
        if newline: self.chat_display.insert("end", "")
        self.chat_display.see("end"); self.chat_display.configure(state="disabled")

if __name__ == "__main__":
    app = JarvisUI()
    app.mainloop()
