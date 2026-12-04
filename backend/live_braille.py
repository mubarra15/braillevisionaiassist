
# ==========================================================
# BRAILLEVISION AI
# LIVE BRAILLE KEYBOARD
# English + Bangla
# Multi-cell Sequence Decoder
# ==========================================================

from pynput import keyboard
from braille import (
    dots_to_unicode,
    braille_to_text
)
import threading


# ==========================================================
# 1. CONFIGURATION
# ==========================================================

KEY_TO_DOT = {
    "f": "1",
    "d": "2",
    "s": "3",
    "j": "4",
    "k": "5",
    "l": "6"
}

CHORD_DELAY = 0.20
BANGLA_SEQUENCE_DELAY = 0.80


# ==========================================================
# 2. GLOBAL VARIABLES
# ==========================================================

pressed = set()
current_chord = set()

braille_buffer = []

output_text = ""

language = "en"

chord_timer = None
sequence_timer = None

lock = threading.RLock()

running = True


# ==========================================================
# 3. KEY DETECTION
# ==========================================================

def get_char(key):

    try:
        return key.char.lower()

    except (AttributeError, TypeError):
        return None


# ==========================================================
# 4. DISPLAY
# ==========================================================

def display_text():

    with lock:
        current = output_text

    print("\nCurrent text:", current)


def append_text(value):

    global output_text

    with lock:
        output_text += value


# ==========================================================
# 5. FLUSH BANGLA BUFFER
# ==========================================================

def flush_bangla_buffer():

    global sequence_timer

    with lock:

        if not braille_buffer:
            return

        pattern = " ".join(braille_buffer)

        braille_buffer.clear()
        sequence_timer = None

    try:

        decoded = braille_to_text(
            pattern,
            "bn"
        )

        append_text(decoded)

        print("\nBraille sequence:", pattern)
        print("Decoded text:", decoded)

        display_text()

    except Exception as error:

        print("\nBangla decoding error:", error)


# ==========================================================
# 6. ADD BANGLA CELL
# ==========================================================

def add_bangla_cell(dots):

    global sequence_timer

    with lock:

        braille_buffer.append(dots)

        if sequence_timer is not None:
            sequence_timer.cancel()

        sequence_timer = threading.Timer(
            BANGLA_SEQUENCE_DELAY,
            flush_bangla_buffer
        )

        sequence_timer.start()


# ==========================================================
# 7. COMMIT CHORD
# ==========================================================

def commit_chord():

    global chord_timer

    with lock:

        if pressed or not current_chord:
            return

        dots = "".join(
            sorted(
                KEY_TO_DOT[key]
                for key in current_chord
            )
        )

        current_chord.clear()
        chord_timer = None

    try:

        unicode_char = dots_to_unicode(dots)

        print(
            f"\nDots: {dots} | "
            f"Braille: {unicode_char}"
        )

        # --------------------------------------------------
        # ENGLISH MODE
        # --------------------------------------------------

        if language == "en":

            decoded = braille_to_text(
                dots,
                "en"
            )

            append_text(decoded)

            print("Text:", decoded)

            display_text()

        # --------------------------------------------------
        # BANGLA MODE
        # --------------------------------------------------

        else:

            add_bangla_cell(dots)

            print(
                "Bangla cell buffered:",
                dots
            )

    except Exception as error:

        print("\nDecoding error:", error)


# ==========================================================
# 8. KEY PRESS EVENT
# ==========================================================

def on_press(key):

    global chord_timer

    char = get_char(key)

    if char not in KEY_TO_DOT:
        return

    with lock:

        if char in pressed:
            return

        pressed.add(char)
        current_chord.add(char)

        if chord_timer is not None:

            chord_timer.cancel()
            chord_timer = None


# ==========================================================
# 9. KEY RELEASE EVENT
# ==========================================================

def on_release(key):

    global chord_timer
    global sequence_timer

    char = get_char(key)

    # ------------------------------------------------------
    # BRAILLE DOT RELEASE
    # ------------------------------------------------------

    if char in KEY_TO_DOT:

        with lock:

            pressed.discard(char)

            if not pressed and current_chord:

                if chord_timer is not None:
                    chord_timer.cancel()

                chord_timer = threading.Timer(
                    CHORD_DELAY,
                    commit_chord
                )

                chord_timer.start()

        return

    # ------------------------------------------------------
    # SPACE
    # ------------------------------------------------------

    if key == keyboard.Key.space:

        if language == "bn":
            flush_bangla_buffer()

        append_text(" ")

        display_text()

        return

    # ------------------------------------------------------
    # BACKSPACE
    # ------------------------------------------------------

    if key == keyboard.Key.backspace:

        with lock:

            if braille_buffer:

                braille_buffer.pop()

                print(
                    "\nLast pending Braille cell deleted."
                )

            elif output_text:

                output_text = output_text[:-1]

        display_text()

        return

    # ------------------------------------------------------
    # ESC
    # ------------------------------------------------------

    if key == keyboard.Key.esc:

        if chord_timer is not None:
            chord_timer.cancel()

        if sequence_timer is not None:
            sequence_timer.cancel()

        if language == "bn":
            flush_bangla_buffer()

        print("\n" + "=" * 50)
        print("FINAL TEXT:", output_text)
        print("BRAILLEVISION AI STOPPED")
        print("=" * 50)

        return False


# ==========================================================
# 10. START APPLICATION
# ==========================================================

def start():

    global language

    print("=" * 55)
    print("BRAILLEVISION AI - LIVE BRAILLE KEYBOARD")
    print("=" * 55)

    print("\nKEYBOARD MAPPING")

    print("F = DOT 1")
    print("D = DOT 2")
    print("S = DOT 3")
    print("J = DOT 4")
    print("K = DOT 5")
    print("L = DOT 6")

    print("\nCONTROLS")

    print("SPACE     = Insert Space")
    print("BACKSPACE = Delete")
    print("ESC       = Exit")

    print("\nLANGUAGE SELECTION")

    choice = input(
        "\nEnglish (1) / Bangla (2): "
    ).strip()

    if choice == "2":

        language = "bn"

    else:

        language = "en"

    print("\nSelected language:", language)

    print("\nListener starting...")

    listener = keyboard.Listener(
        on_press=on_press,
        on_release=on_release,
        suppress=False
    )

    listener.start()

    print(
        "LISTENER RUNNING:",
        listener.is_alive()
    )

    print("\nPress F, D, S, J, K, L to test.")

    print("Press ESC to exit.")

    try:

        while listener.is_alive():

            listener.join(timeout=1)

    except KeyboardInterrupt:

        print("\nKeyboard interrupted.")

    finally:

        if chord_timer is not None:
            chord_timer.cancel()

        if sequence_timer is not None:
            sequence_timer.cancel()

        if listener.is_alive():
            listener.stop()

        print("\nBrailleVision AI closed.")


# ==========================================================
# 11. MAIN
# ==========================================================

if __name__ == "__main__":

    start()