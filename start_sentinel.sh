#!/bin/bash
cd /home/ghost/Jarvis

# Jalanin HUD di background (&)
./venv/bin/python hud.py &

# Jalanin Sentinel
./venv/bin/python sentinel.py
