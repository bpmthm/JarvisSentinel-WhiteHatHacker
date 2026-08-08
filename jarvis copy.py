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
C_GREEN     = "#00ff33"
C_GREEN_DIM = "#004411"
C_CYAN      = "#00ffff"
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
            if command == "next": pyautogui.press("nexttrack")
            elif command == "prev": pyautogui.press("prevtrack")
            elif command == "playpause": pyautogui.press("playpause")
        except: pass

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
        self.filename = filename
        self.default_prompt = {"role": "system", "content": "SYSTEM OVERRIDE: You are JARVIS. User: 'Ghost'. Personality: Tactical, Cyberpunk. Language: English."}
    
    def load_memory(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    history = json.load(f)
                    if history and history[0]["role"] == "system": history[0] = self.default_prompt
                    return history
            except: pass
        return [self.default_prompt]
    
    def save_memory(self, history):
        # FIX: Indentasi diperbaiki di sini
        trimmed = [history[0]] + history[-30:] if len(history) > 30 else history 
        try:
            with open(self.filename, 'w') as f:
                json.dump(trimmed, f, indent=2)
        except:
            pass
            
    def wipe_memory(self):
        if os.path.exists(self.filename): os.remove(self.filename)
        return [self.default_prompt]

class WeatherService:
    def __init__(self): self.city = "Unknown"; self.temp = 0; self.condition = "Unknown"; self.update_data()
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
        threading.Thread(target=self.generator_worker, daemon=True).start()
        threading.Thread(target=self.player_worker, daemon=True).start()
    def speak(self, text):
        if text.strip(): self.gen_queue.put(text)
    async def generate_audio_stream(self, text):
        communicate = edge_tts.Communicate(text, "en-US-BrianNeural", rate="+10%") 
        audio_data = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio": audio_data.write(chunk["data"])
        audio_data.seek(0); return audio_data
    def generator_worker(self):
        loop = asyncio.new_event_loop(); asyncio.set_event_loop(loop)
        startup_file = "startup_v34.mp3"
        if not os.path.exists(startup_file):
            w_rep = self.weather_svc.get_briefing() if self.weather_svc else ""
            async def save(): await edge_tts.Communicate(f"Ghost Protocol V34. Launchpad systems online. {w_rep}", "en-US-BrianNeural").save(startup_file)
            try: loop.run_until_complete(save())
            except: pass
        if os.path.exists(startup_file): self.play_queue.put(startup_file)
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

# --- MATRIX RAIN SCREENSAVER ---
class MatrixRain(tk.Canvas):
    def __init__(self, master, **kwargs):
        if 'bg' not in kwargs: kwargs['bg'] = "#000000"
        super().__init__(master, **kwargs)
        self.width = self.winfo_screenwidth(); self.height = 600
        self.columns = int(self.width / 20); self.drops = [0 for _ in range(self.columns)]
        self.chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ@#$%&"; self.is_running = False
    def start(self):
        if not self.is_running: self.is_running = True; self.animate()
    def stop(self): self.is_running = False; self.delete("all")
    def animate(self):
        if not self.is_running: return
        self.create_rectangle(0, 0, self.winfo_width(), self.winfo_height(), fill='#000000', stipple='gray25', outline="")
        for i in range(len(self.drops)):
            text = random.choice(self.chars); x = i * 20; y = self.drops[i] * 20
            color = "#00ff00" if random.random() > 0.1 else "#ccffcc"
            self.create_text(x, y, text=text, fill=color, font=("Consolas", 14), tag="matrix")
            if y > self.winfo_height() and random.random() > 0.975: self.drops[i] = 0
            self.drops[i] += 1
        self.after(50, self.animate)

# --- GRAFIS UI ---
class HUDCanvas(tk.Canvas):
    def __init__(self, master, bg_color=C_BG, **kwargs):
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
        self.data = [50] * 40; self.is_active = False; self.phase = 0; self.song_info = ""; self.animate()
    def set_active(self, active): self.is_active = active
    def update_song_info(self, info): self.song_info = info
    def animate(self):
        self.delete("all"); self.draw_grid_and_corners() 
        w = self.winfo_width(); h = self.winfo_height(); self.data.pop(0)
        target = random.randint(20, h-20) if self.is_active else (h/2) + math.sin(time.time()*3)*5
        self.data.append(target)
        self.draw_wave(w, h, 0, C_GREEN, 2); self.draw_wave(w, h, 20, "#00aa22", 1); self.draw_wave(w, h, -20, "#008811", 1)
        if self.song_info and self.song_info != "NO_MEDIA":
            self.create_text(20, 20, text="▶ NOW PLAYING:", fill=C_CYAN, font=("Consolas", 10), anchor="w")
            self.create_text(20, 40, text=self.song_info[:35], fill=C_TEXT, font=("Consolas", 12, "bold"), anchor="w")
        self.phase += 0.2; self.after(30, self.animate)
    def draw_wave(self, w, h, offset, color, width):
        points = []
        step = w / len(self.data)
        for i, val in enumerate(self.data):
            mod_val = val + math.sin(i*0.5 + self.phase + offset)*10
            points.extend([i*step, mod_val])
        if len(points) > 4: self.create_line(points, fill=color, width=width, smooth=True)

# --- ASCII FACE LOCK MODULE (REPLACEMENT) ---
class SentinelFaceLock(ctk.CTkLabel):
    def __init__(self, master, on_unlock_callback=None):
        # Pake Font Monospace biar ASCII-nya rapi rata
        super().__init__(master, text="INITIALIZING ASCII PROTOCOL...", font=("Courier", 10), text_color=C_GREEN, justify="left")
        self.on_unlock = on_unlock_callback
        self.cap = None
        self.is_locked = True
        self.scan_counter = 0
        self.frame_skip = 0 
        
        # Karakter dari gelap ke terang
        self.ascii_chars = " @%#*+=-:. "
        
        self.start_camera()
        self.update_feed()

    def start_camera(self):
        if self.cap is None: self.cap = cv2.VideoCapture(0)

    def stop_camera(self):
        if self.cap is not None: self.cap.release(); self.cap = None; print(">> CAMERA KILLED")

    def frame_to_ascii(self, frame, new_width=60):
        # 1. Ubah jadi Grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # 2. Resize kecil biar jadi teks (Aspect ratio terminal)
        height, width = gray.shape
        aspect_ratio = height / width / 1.6 # Koreksi font height
        new_height = int(new_width * aspect_ratio)
        resized_gray = cv2.resize(gray, (new_width, new_height))
        
        # 3. Mapping Pixel ke Char
        ascii_str = ""
        for pixel_val in resized_gray.flatten():
            ascii_str += self.ascii_chars[pixel_val // 28] # 255/9 chars ~= 28
            
        # 4. Formatting jadi blok teks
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

                # --- PROSES DETEKSI (Pake Frame Asli) ---
                frame_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                faces = face_cascade.detectMultiScale(frame_gray, 1.1, 4)
                
                # --- PROSES VISUAL (Pake ASCII) ---
                # Flip biar kayak cermin
                frame_display = cv2.flip(frame, 1)
                
                # Kalau ada wajah, counter nambah
                if len(faces) > 0:
                    self.scan_counter += 1
                    status_text = f"TARGET ACQUIRED... MATCHING ({self.scan_counter*10}%)"
                else:
                    self.scan_counter = 0 
                    status_text = "SCANNING SECTOR..."

                # Konversi ke ASCII
                ascii_art = self.frame_to_ascii(frame_display)
                
                # Update UI dengan Teks ASCII
                final_display = f"{ascii_art}\n>> {status_text}"
                self.configure(text=final_display, image=None) # Hapus image, pake text

                if self.scan_counter > 8: self.unlock_system()
        
        self.after(50, self.update_feed)

    def unlock_system(self):
        self.is_locked = False; self.stop_camera()
        # Efek Unlock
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
        self.after(30, self.animate)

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
        
        self.is_listening = False; self.connected_devices_count = 0; self.info_cycle = 0; self.last_net_io = psutil.net_io_counters()
        self.last_interaction = time.time(); self.is_screensaver_active = False
        
        self.setup_ui()
        self.start_monitoring()
        self.audio_engine = AudioEngine(visualizer_callback=self.update_visuals, weather_svc=self.weather_svc)
        self.recognizer = sr.Recognizer(); self.microphone = sr.Microphone()
        
        self.bind('<Motion>', self.reset_idle_timer)
        self.bind('<Key>', self.reset_idle_timer)
        self.check_idle()

    def setup_ui(self):
        # PANELS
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
        self.input_frame.pack(fill="x", padx=15, pady=20)
        ctk.CTkLabel(self.input_frame, text="Ghost@Jarvis:~#", font=FONT_BOLD, text_color=C_GREEN).pack(side="left", padx=10)
        self.entry = ctk.CTkEntry(self.input_frame, placeholder_text="Command...", font=FONT_MONO, fg_color="#111", border_width=0, text_color=C_TEXT, height=40)
        self.entry.pack(side="left", fill="both", expand=True)
        self.entry.bind("<Return>", self.send_message)
        
        # TOMBOL
        cmds = [
            ("[ VOX ]", self.toggle_voice_input, C_GREEN), 
            ("[ EYE ]", self.analyze_vision, C_CYAN), 
            ("[ NET ]", self.scan_lan, C_CYAN), 
            ("[ LNCH ]", self.open_launchpad, C_CYAN),
            ("[ MATX ]", self.start_screensaver, "#fff"), 
            ("[ ENC ]", self.encrypt_input, C_YELLOW), 
            ("[ DEC ]", self.decrypt_input, C_YELLOW)
        ]
        
        for txt, cmd, col in cmds:
            btn = ctk.CTkButton(self.input_frame, text=txt, width=40, font=FONT_BOLD, fg_color="#222", hover_color=col, text_color=col, command=cmd)
            btn.pack(side="right", padx=2)
            if txt == "[ VOX ]": self.btn_vox = btn

        self.pnl_net = self.create_hud_frame(self, "NETWORK_UPLINK", 1, 2)
        self.net_lbl = ctk.CTkLabel(self.pnl_net, text="-- KB/s", font=FONT_BOLD, text_color=C_CYAN, anchor="e")
        self.net_lbl.pack(fill="x", padx=10, pady=5)
        self.net_graph = SentinelGraph(self.pnl_net, color=C_CYAN); self.net_graph.pack(fill="both", expand=True, padx=5, pady=5)
        self.ticker = CyberTicker(self, height=35); self.ticker.grid(row=2, column=0, columnspan=3, sticky="ew", padx=2, pady=2)
        self.matrix_frame = MatrixRain(self, bg="#000000")

    def create_hud_frame(self, parent, title, row, col, rowspan=1, colspan=1):
        f = ctk.CTkFrame(parent, fg_color=C_BG, corner_radius=0, border_width=0)
        f.grid(row=row, column=col, rowspan=rowspan, columnspan=colspan, sticky="nsew", padx=2, pady=2)
        ctk.CTkFrame(f, fg_color="#111", height=30, corner_radius=0).pack(fill="x", side="top")
        ctk.CTkLabel(f, text=f"/// {title}", font=FONT_HEADER, text_color=C_GREEN, bg_color="#111").place(x=5, y=2)
        return f

    def open_launchpad(self):
        LaunchpadSystem(self, self.audio_engine)

    def encrypt_input(self):
        text = self.entry.get(); 
        if not text: return
        enc = self.enigma.encrypt(text); self.entry.delete(0, "end"); self.entry.insert(0, enc)
        self.update_chat(f"\n> ENIGMA: SECURED.\n> TOKEN: {enc[:20]}...\n"); self.audio_engine.speak("Encrypted.")
    def decrypt_input(self):
        text = self.entry.get(); 
        if not text: return
        dec = self.enigma.decrypt(text); self.update_chat(f"\n> ENIGMA: DECRYPTED.\n> MESSAGE: {dec}\n"); self.audio_engine.speak("Decrypted.")
    def reset_idle_timer(self, event=None):
        self.last_interaction = time.time()
        if self.is_screensaver_active: self.stop_screensaver()
    def check_idle(self):
        if time.time() - self.last_interaction > 60 and not self.is_screensaver_active: self.start_screensaver()
        self.after(1000, self.check_idle)
    def start_screensaver(self):
        self.is_screensaver_active = True; self.matrix_frame.place(relx=0, rely=0, relwidth=1, relheight=1); self.matrix_frame.start()
    def stop_screensaver(self):
        self.is_screensaver_active = False; self.matrix_frame.stop(); self.matrix_frame.place_forget()
    def on_face_unlocked(self):
        self.audio_engine.speak("Identity confirmed. Welcome back, Ghost.")
        self.info_lbl.configure(text="ACCESS GRANTED | USER: GHOST", text_color=C_GREEN)
        self.update_chat("\n> BIOMETRIC SCAN COMPLETE.\n> SYSTEM UNLOCKED.\n")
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
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=3))
                if results: return "\n".join([f"- {r['title']}: {r['body']}" for r in results])
        except: return "Search Error"
        return "No results."
    def send_message(self, event=None):
        text = self.entry.get(); 
        if not text: return
        self.entry.delete(0, "end"); self.update_chat(f"\nGhost@Jarvis:~# {text}\n")
        cmd = text.lower()
        if "forget" in cmd: self.chat_history = self.memory.wipe_memory(); self.update_chat("> MEMORY WIPED.\n"); return
        if "next song" in cmd: self.media_ctrl.control("next"); return
        if "scan" in cmd: self.scan_lan(); return
        if "matrix" in cmd: self.start_screensaver(); return
        threading.Thread(target=self.ask_ollama, args=(text,)).start()
    def ask_ollama(self, text):
        prompt = text
        if any(t in text.lower() for t in ["search", "weather", "news", "price"]):
            self.update_chat("> NETRUNNER: SEARCHING...\n"); ctx = self.search_web(text)
            prompt = f"User: {text}\nWeb Context: {ctx}\nAnswer based on context."
        self.chat_history.append({'role': 'user', 'content': prompt})
        try:
            stream = ollama.chat(model='qwen2.5-coder:3b', messages=self.chat_history, stream=True)
            full_resp = ""; self.update_chat("> JARVIS: ", newline=False); buffer = ""
            for chunk in stream:
                c = chunk['message']['content']; buffer += c; full_resp += c; self.update_chat(c, newline=False)
                if re.search(r'[.!?\n]', c): self.audio_engine.speak(buffer); buffer = ""
            if buffer.strip(): self.audio_engine.speak(buffer)
            self.chat_history.append({'role': 'assistant', 'content': full_resp})
            self.memory.save_memory(self.chat_history)
            self.update_chat("\n")
        except Exception as e: self.update_chat(f"\n[ERROR]: {e}\n")
    def update_chat(self, text, newline=True):
        self.chat_display.configure(state="normal"); self.chat_display.insert("end", text)
        if newline: self.chat_display.insert("end", "")
        self.chat_display.see("end"); self.chat_display.configure(state="disabled")

if __name__ == "__main__":
    app = JarvisUI()
    app.mainloop()
