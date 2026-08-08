#!/bin/bash

# --- KONFIGURASI ---
PIPER_DIR="$HOME/Jarvis/piper_tts"
PIPER_BIN="$PIPER_DIR/piper"
# Pastikan nama modelnya bener (sesuai yang lo download, misal alan-medium)
VOICE_MODEL="$PIPER_DIR/en_GB-alan-medium.onnx"

# Cek file
if [ ! -f "$PIPER_BIN" ] || [ ! -f "$VOICE_MODEL" ]; then
    echo "Error: Cek lokasi Piper dan Model Suara lo!"
    exit 1
fi

clear
echo "=========================================="
echo "       JARVIS SYSTEM ONLINE (Smart Mode)"
echo "=========================================="
echo ""

while true; do
    # 1. Input User
    echo -e "\033[1;32mYou:\033[0m"
    read -r user_input

    # Exit logic
    if [[ "$user_input" == "exit" || "$user_input" == "bye" ]]; then
        echo "Goodbye, Sir." | "$PIPER_BIN" --model "$VOICE_MODEL" --output_file - | mpv --no-video - > /dev/null 2>&1
        break
    fi

    if [[ -z "$user_input" ]]; then continue; fi

    # 2. AMBIL DATA REAL-TIME (Jurus Contekan)
    # Kita ambil jam, tanggal, user, dan hostname
    NOW_TIME=$(date '+%H:%M')
    NOW_DATE=$(date '+%A, %d %B %Y')
    MY_USER=$(whoami)

    # Coba ambil info baterai (kalau ada upower)
    BATTERY_INFO=$(upower -i $(upower -e | grep 'BAT') | grep -E "state|percentage" | xargs)

    # 3. RAKIT PROMPT RAHASIA
    # Ini gak akan keliatan di layar, tapi dibaca sama Jarvis
    HIDDEN_CONTEXT="[SYSTEM DATA: Current Time: $NOW_TIME. Date: $NOW_DATE. User: $MY_USER. Battery: $BATTERY_INFO. Respond to the user request based on this data.]"

    FULL_PROMPT="$HIDDEN_CONTEXT User says: $user_input"

    echo -e "\033[1;34mJarvis:\033[0m"

    # 4. EKSEKUSI
    # Kita kirim FULL_PROMPT ke Ollama, tapi outputnya suara tetep jalan
    ollama run jarvis "$FULL_PROMPT" | \
    tee /dev/tty | \
    "$PIPER_BIN" --model "$VOICE_MODEL" --output_file - 2>/dev/null | \
    mpv --no-video - > /dev/null 2>&1

    echo ""
done
