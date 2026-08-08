#!/bin/bash

# 1. Matikan Firewall dulu biar koneksi TEMBUS
echo -e "\033[1;33m🔓 Membuka Firewall sementara...\033[0m"
sudo systemctl stop firewalld

# 2. Jalanin Script Python Share (Tunggu sampe user nutup)
# "$1" itu buat nangkep nama file yang lo ketik nanti
/home/ghost/Jarvis/venv/bin/python /home/ghost/Jarvis/share.py "$1"

# 3. Begitu script Python ditutup (Ctrl+C), nyalain lagi Firewall-nya
echo -e "\n\033[1;32m🔒 Menutup Firewall kembali. Aman.\033[0m"
sudo systemctl start firewalld
