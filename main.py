import random
import time
import threading
import sys
from pynput import mouse, keyboard
from pynput.mouse import Controller, Button

mouse_controller = Controller()

lock = threading.Lock()
synthetic_depth = 0
last_natural_ts = 0.0
DEBOUNCE_SEC = 0.06

mouse_listener = None  # 提前宣告，方便在 on_press 裡停止

def random_clicks():
    global synthetic_depth
    num_clicks = random.randint(0, 3)
    for _ in range(num_clicks):
        time.sleep(random.uniform(0.01, 0.02))
        with lock:
            synthetic_depth += 1
        try:
            mouse_controller.press(Button.left)
            mouse_controller.release(Button.left)
        finally:
            with lock:
                synthetic_depth -= 1

def on_click(x, y, button, pressed):
    global last_natural_ts
    if button is Button.left and pressed:
        with lock:
            if synthetic_depth > 0:
                return

        now = time.monotonic()
        if now - last_natural_ts < DEBOUNCE_SEC:
            return
        last_natural_ts = now

        threading.Thread(target=random_clicks, daemon=True).start()

def on_press(key):
    global mouse_listener
    if key == keyboard.Key.esc:
        print("偵測到 ESC，程式結束")
        if mouse_listener is not None:
            mouse_listener.stop()  # 停掉滑鼠監聽
        return False  # 停掉鍵盤監聽

if __name__ == "__main__":
    with mouse.Listener(on_click=on_click) as ml, \
         keyboard.Listener(on_press=on_press) as kl:
        mouse_listener = ml
        ml.join()
        kl.join()
    sys.exit(0)
