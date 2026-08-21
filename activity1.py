import cv2
import mediapipe as mp
import pyautogui
import time
pyautogui.FAILSAFE = False
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
cap = cv2.VideoCapture(0)
scroll_cooldown = 0.5 
last_scroll_time = 0
def count_fingers_up(hand_landmarks):
    """Return number of fingers up. Uses tip vs pip joint"""
    fingers = []
    tip_ids = [4, 8, 12, 16, 20] 
    if hand_landmarks.landmark[tip_ids[0]].x < hand_landmarks.landmark[tip_ids[0]-1].x:
        fingers.append(1)
    else:
        fingers.append(0)
    for id in range(1, 5):
        if hand_landmarks.landmark[tip_ids[id]].y < hand_landmarks.landmark[tip_ids[id]-2].y:
            fingers.append(1)
        else:
            fingers.append(0)
    return sum(fingers)
print("Controls:")
print("Open Palm (5 fingers) = Scroll UP")
print("Closed Fist (0-1 fingers) = Scroll DOWN")
print("Press 'q' to Quit")
while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.flip(frame, 1) 
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)
    gesture_text = "No Hand"
    current_time = time.time()
    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            fingers_up = count_fingers_up(hand_landmarks)
            if fingers_up >= 4: 
                gesture_text = "SCROLL UP"
                if current_time - last_scroll_time > scroll_cooldown:
                    pyautogui.scroll(100) 
                    last_scroll_time = current_time
            elif fingers_up <= 1: 
                gesture_text = "SCROLL DOWN"
                if current_time - last_scroll_time > scroll_cooldown:
                    pyautogui.scroll(-100) 
                    last_scroll_time = current_time
            else:
                gesture_text = f"{fingers_up} Fingers"
    cv2.putText(frame, gesture_text, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(frame, "5 fingers = Up | Fist = Down", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
    cv2.imshow("Gesture Controlled Scrolling", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
cap.release()
cv2.destroyAllWindows()