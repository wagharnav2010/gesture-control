import math

def finger_state(landmarks, handedness="Right"):
    state = []
    if handedness == "Right":
        state.append(1 if landmarks[4].x < landmarks[3].x else 0)
    else:
        state.append(1 if landmarks[4].x > landmarks[3].x else 0)
    tips = [8,  12, 16, 20]
    pip  = [6,  10, 14, 18]
    for tip_id, pip_id in zip(tips, pip):
        state.append(1 if landmarks[tip_id].y < landmarks[pip_id].y else 0)
    return state

def pinch_distance(landmarks):
    dx = landmarks[4].x - landmarks[8].x
    dy = landmarks[4].y - landmarks[8].y
    return math.sqrt(dx*dx + dy*dy)

GESTURE_MAP = {
    (0, 0, 0, 0, 0): "FIST",
    (1, 1, 1, 1, 1): "OPEN_PALM",
    (0, 1, 0, 0, 0): "INDEX",
    (0, 1, 1, 0, 0): "VSHAPE",
    (0, 1, 1, 1, 0): "THREE",
    (1, 0, 0, 0, 0): "THUMBSUP",
    (0, 0, 0, 0, 1): "PINKY",
    (0, 1, 0, 0, 1): "ROCK",
}

def classify(landmarks, handedness="Right"):
    state = finger_state(landmarks, handedness)
    return GESTURE_MAP.get(tuple(state), "UNKNOWN")