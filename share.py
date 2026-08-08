import sys
import os
import socket
import qrcode
import http.server
import socketserver
import signal

# --- CONFIG ---
PORT = 8000
# Warna-warni Hacker
CYAN = "\033[1;36m"
GREEN = "\033[1;32m"
RED = "\033[1;31m"
RESET = "\033[0m"

def get_local_ip():
    # Trik cari IP WiFi (bukan localhost 127.0.0.1)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Gak perlu konek beneran, cuma ping dummy ke Google DNS
        s.connect(('8.8.8.8', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

def signal_handler(sig, frame):
    print(f"\n{RED}[!] Portal Closed.{RESET}")
    sys.exit(0)

def main():
    # Bersihin layar biar dramatis
    os.system('clear')

    if len(sys.argv) < 2:
        print(f"{RED}Usage: share <filename>{RESET}")
        return

    filename = sys.argv[1]
    
    # Cek file ada gak
    if not os.path.exists(filename):
        print(f"{RED}[!] File '{filename}' not found in current directory.{RESET}")
        return

    # Siapin Data
    ip = get_local_ip()
    link = f"http://{ip}:{PORT}/{filename}"
    
    # Generate QR Code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=2,
    )
    qr.add_data(link)
    qr.make(fit=True)

    # TAMPILIN QR CODE
    print(f"{GREEN}=== SECURE FILE PORTAL ==={RESET}")
    print(f"{CYAN}File: {filename}{RESET}")
    print(f"{CYAN}Link: {link}{RESET}")
    print(f"{GREEN}Scan this code to download:{RESET}\n")
    
    # Print QR ke Terminal (ASCII)
    qr.print_ascii(invert=True)
    
    print(f"\n{GREEN}[✓] Server Active. Press Ctrl+C to close portal.{RESET}")

    # Jalanin HTTP Server
    # Handler ini otomatis melayani file di folder tempat kita jalanin command
    Handler = http.server.SimpleHTTPRequestHandler
    
    # Mastiin port bisa dipake ulang (biar gak error 'Address already in use')
    socketserver.TCPServer.allow_reuse_address = True
    
    try:
        with socketserver.TCPServer(("", PORT), Handler) as httpd:
            signal.signal(signal.SIGINT, signal_handler)
            httpd.serve_forever()
    except OSError as e:
        print(f"{RED}[!] Error: Port {PORT} is busy. Stop other python servers.{RESET}")

if __name__ == "__main__":
    main()
