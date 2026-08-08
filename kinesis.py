import cv2
import mediapipe as mp
import pyautogui
import numpy as np
import time

# --- KONFIGURASI PHANTOM ---
CAMERA_ID = 0           # Ganti 0, 1, atau 2 sesuai yang jalan tadi
SMOOTHING = 3           # Gue turunin dikit biar lebih responsif (sebelumnya 5)
FRAME_REDUCTION = 80    

# Setup Layar & Kamera
screen_w, screen_h = pyautogui.size()
cap = cv2.VideoCapture(CAMERA_ID, cv2.CAP_V4L2)

# PAKSA 640x480 (Wajib buat i3)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M', 'J', 'P', 'G'))

# Setup AI
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    model_complexity=0,            # Mode Paling Ringan
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)
# KITA MATIKAN DRAWING UTILS (Biang kerok lag)
# mp_draw = mp.solutions.drawing_utils 

prev_x, prev_y = 0, 0
curr_x, curr_y = 0, 0
p_time = 0

print("\033[1;35m[👻] PHANTOM MODE ACTIVE. No Skeleton, Just Magic.\033[0m")

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    frame_h, frame_w, _ = img.shape
    rgb_frame = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    results = hands.process(rgb_frame)
    
    # Kotak Area Gerak (Biar lo tau batesnya)
    cv2.rectangle(img, (FRAME_REDUCTION, FRAME_REDUCTION), 
                 (frame_w - FRAME_REDUCTION, frame_h - FRAME_REDUCTION),
                 (255, 0, 255), 1)
    
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # --- BAGIAN INI KITA HAPUS BIAR RINGAN ---
            # mp_draw.draw_landmarks(img, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            landmarks = hand_landmarks.landmark
            
            # Ambil koordinat penting aja
            idx_x = int(landmarks[8].x * frame_w)
            idx_y = int(landmarks[8].y * frame_h)
            thumb_x = int(landmarks[4].x * frame_w)
            thumb_y = int(landmarks[4].y * frame_h)
            
            # Mapping & Smoothing
            target_x = np.interp(idx_x, (FRAME_REDUCTION, frame_w - FRAME_REDUCTION), (0, screen_w))
            target_y = np.interp(idx_y, (FRAME_REDUCTION, frame_h - FRAME_REDUCTION), (0, screen_h))
            
            curr_x = prev_x + (target_x - prev_x) / SMOOTHING
            curr_y = prev_y + (target_y - prev_y) / SMOOTHING
            
            try:
                pyautogui.moveTo(curr_x, curr_y)
            except:
                pass 
            
            prev_x, prev_y = curr_x, curr_y

            # Logika Klik
            distance = ((idx_x - thumb_x)**2 + (idx_y - thumb_y)**2)**0.5
            
            # Cuma gambar SATU titik di telunjuk (Biar lo tau kursor dimana)
            # Gak usah gambar seluruh tangan
            if distance < 30:
                # Pas Klik: Titik jadi HIJAU
                cv2.circle(img, (idx_x, idx_y), 10, (0, 255, 0), cv2.FILLED)
                pyautogui.click()
            else:
                # Pas Gerak: Titik KUNING kecil
                cv2.circle(img, (idx_x, idx_y), 7, (0, 255, 255), cv2.FILLED)

    # FPS Counter
    c_time = time.time()
    fps = 1 / (c_time - p_time)
    p_time = c_time
    
    cv2.putText(img, f'FPS: {int(fps)}', (20, 50), cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)

    cv2.imshow("Jarvis Phantom", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
