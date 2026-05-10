import time
import win32gui
import win32con
from pynput.keyboard import Key, KeyCode, Controller as KbController
from pynput.mouse import Controller as MouseController

kb    = KbController()
mouse = MouseController()

def focus_last_window():
    cv_window = win32gui.FindWindow(None, "Gesture Controller")
    if cv_window:
        win32gui.ShowWindow(cv_window, win32con.SW_MINIMIZE)
    time.sleep(0.5)

def hotkey(*keys):
    focus_last_window()
    for k in keys:
        kb.press(k)
    for k in reversed(keys):
        kb.release(k)

def press_media(key):
    kb.press(key)
    kb.release(key)

def take_screenshot():
    focus_last_window()
    kb.press(Key.cmd)
    kb.press(Key.shift)
    kb.press(KeyCode.from_char('s'))
    kb.release(KeyCode.from_char('s'))
    kb.release(Key.shift)
    kb.release(Key.cmd)

def scroll(direction):
    focus_last_window()
    if direction == "UP":
        mouse.scroll(0, 3)
    else:
        mouse.scroll(0, -3)

def zoom(direction):
    focus_last_window()
    if direction == "IN":
        hotkey(Key.ctrl, KeyCode.from_char('='))
    else:
        hotkey(Key.ctrl, KeyCode.from_char('-'))

ACTIONS = {
    "OPEN_PALM": lambda: hotkey(Key.ctrl, KeyCode.from_char('w')),
    "VSHAPE":    lambda: hotkey(Key.ctrl, KeyCode.from_char('t')),
    "THUMBSUP":  lambda: press_media(Key.media_volume_up),
    "PINKY":     lambda: hotkey(Key.cmd, Key.tab),
    "ROCK":      lambda: take_screenshot(),
}

SWIPE_ACTIONS = {
    "SWIPE_RIGHT": lambda: hotkey(Key.ctrl, Key.tab),
    "SWIPE_LEFT":  lambda: hotkey(Key.ctrl, Key.shift, Key.tab),
}

def trigger(gesture):
    action = ACTIONS.get(gesture)
    if action:
        action()
        print(f"[FIRED] {gesture}")

def trigger_swipe(direction):
    action = SWIPE_ACTIONS.get(direction)
    if action:
        action()
        print(f"[SWIPE] {direction}")