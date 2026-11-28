 import cv2
import mediapipe as mp
import pyautogui
import time

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands   
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

# Start webcam
cap = cv2.VideoCapture(0)

# Cooldown mechanism
last_trigger_time = 0  
cooldown_time = 1.5  # 1.5-second cooldown

def count_fingers(hand_landmarks):
    """Count number of raised fingers based on hand landmarks."""
    tips = [8, 12, 16, 20]  # Index, Middle, Ring, Pinky tips
    count = 0

    # Thumb check (left vs right hand detection)
    thumb_tip = hand_landmarks.landmark[4].x
    thumb_base = hand_landmarks.landmark[2].x  # Base of the thumb for better accuracy
    if thumb_tip < thumb_base:  # Adjust if detection is flipped
        count += 1

    # Finger detection
    for tip in tips:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y + 0.02:  # Adjusted threshold
            count += 1

    return count

def control_youtube(fingers):
    """Control YouTube based on number of raised fingers."""
    global last_trigger_time
    current_time = time.time()

    if current_time - last_trigger_time < cooldown_time:
        return  # Ignore repeated inputs within cooldown period

    if fingers == 1:
        print("Gesture: 1 Finger - Forward 5 sec")
        pyautogui.press('right')
    elif fingers == 2:
        print("Gesture: 2 Fingers - Rewind 5 sec")
        pyautogui.press('left')
    elif fingers == 3:
        print("Gesture: 3 Fingers - Toggle Full-Screen (Fixed)")
        pyautogui.press('f')
    elif fingers == 4:
        print("Gesture: 4 Fingers - Play Next Video")
        pyautogui.hotkey('shift', 'n')  
    elif fingers == 5:
        print("Gesture: 5 Fingers - Play/Pause")
        pyautogui.press('space')

    last_trigger_time = current_time  # Update last action time

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        print("Camera not detected! Try restarting your PC.")
        break

    frame = cv2.flip(frame, 1)  # Flip for natural interaction
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            fingers_count = count_fingers(hand_landmarks)
            control_youtube(fingers_count)

            # Display the number of fingers detected
            cv2.putText(frame, f'Fingers: {fingers_count}', (50, 100),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.imshow("Hand Gesture Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()