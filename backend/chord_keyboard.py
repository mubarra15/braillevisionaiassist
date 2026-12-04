
# ==========================================================
# BRAILLEVISION AI
# Improved Six-Dot Chord Keyboard
# F D S J K L -> Dots 1 2 3 4 5 6
# ==========================================================

from pynput import keyboard
from braille import dots_to_unicode
import time
import threading


KEY_TO_DOT = {
    "f": "1",
    "d": "2",
    "s": "3",
    "j": "4",
    "k": "5",
    "l": "6"
}

CHORD_WINDOW = 0.15

pressed_keys = set()
chord_keys = set()

lock = threading.Lock()
chord_timer = None


def get_key_char(key):
    try:
        return key.char.lower()
    except (AttributeError, TypeError):
        return None


def submit_chord():

    global chord_timer

    with lock:

        if pressed_keys:
            return

        if not chord_keys:
            return

        dots = "".join(sorted(
            KEY_TO_DOT[k] for k in chord_keys
        ))

        chord_keys.clear()
        chord_timer = None

    unicode_char = dots_to_unicode(dots)

    print(f"Dots: {dots} | Braille: {unicode_char}")


def on_press(key):

    global chord_timer

    char = get_key_char(key)

    if char not in KEY_TO_DOT:
        return

    with lock:

        pressed_keys.add(char)
        chord_keys.add(char)

        if chord_timer:
            chord_timer.cancel()
            chord_timer = None


def on_release(key):

    global chord_timer

    char = get_key_char(key)

    if char in KEY_TO_DOT:

        with lock:

            pressed_keys.discard(char)

            if not pressed_keys and chord_keys:

                chord_timer = threading.Timer(
                    CHORD_WINDOW,
                    submit_chord
                )

                chord_timer.start()

    if key == keyboard.Key.space:

        print("Space")

    if key == keyboard.Key.esc:

        print("\nBraille keyboard stopped.")
        return False


def start_keyboard():

    print("=" * 50)
    print("BRAILLEVISION AI - CHORD KEYBOARD")
    print("=" * 50)

    for key, dot in KEY_TO_DOT.items():
        print(f"{key.upper()} = Dot {dot}")

    print("\nPress multiple keys together.")
    print("Release all keys to submit one Braille cell.")
    print("Press SPACE for space.")
    print("Press ESC to exit.")
    print("=" * 50)

    with keyboard.Listener(
        on_press=on_press,
        on_release=on_release
    ) as listener:

        listener.join()


if __name__ == "__main__":
    start_keyboard()
