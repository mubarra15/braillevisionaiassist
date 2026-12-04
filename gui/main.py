# ==========================================================
# BRAILLEVISION AI
# COMPACT BILINGUAL BRAILLE CONVERTER
# Keyboard + Mouse | English + Bangla
# AUTO VOICE + COPY OUTPUT
# ==========================================================

import tkinter as tk
from tkinter import ttk
import os
import sys
import threading
import pyperclip
import pyttsx3


def resource_path(relative_path):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


# ==========================================================
# BACKEND
# ==========================================================

if getattr(sys, "frozen", False):
    PROJECT_DIR = sys._MEIPASS
else:
    PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BACKEND_DIR = os.path.join(PROJECT_DIR, "backend")

if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

try:
    from braille import dots_to_unicode, braille_to_text
except ImportError as error:
    print(f"Backend import error: {error}")
    dots_to_unicode = None
    braille_to_text = None

KEY_TO_DOT = {
    "f": "1",
    "d": "2",
    "s": "3",
    "j": "4",
    "k": "5",
    "l": "6"
}

ENGLISH_MAP = {
    "a": "1", "b": "12", "c": "14", "d": "145",
    "e": "15", "f": "124", "g": "1245", "h": "125",
    "i": "24", "j": "245", "k": "13", "l": "123",
    "m": "134", "n": "1345", "o": "135", "p": "1234",
    "q": "12345", "r": "1235", "s": "234", "t": "2345",
    "u": "136", "v": "1236", "w": "2456", "x": "1346",
    "y": "13456", "z": "1356"
}

ENGLISH_REVERSE = {
    value: key.upper() for key, value in ENGLISH_MAP.items()
}


class BrailleVisionAI:

    def __init__(self, root):

        self.root = root
        self.root.title("BRAILLEVISION AI")
        self.root.geometry("950x760")
        self.root.minsize(720, 650)
        self.root.configure(bg="#101827")

        self.language = tk.StringVar(value="en")

        self.current_dots = set()
        self.cells = []

        # Prevent keyboard auto-repeat while a key is held.
        self.pressed_keys = set()

        self.listener = None
        self.dot_buttons = {}

        # ==================================================
        # TEXT TO SPEECH SETTINGS
        # ==================================================

        self.tts_engine = None
        self.tts_lock = threading.Lock()
        self.speech_thread = None
        self.speech_stop_event = threading.Event()

        self.create_gui()
        self.start_keyboard()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.close_application
        )

    # ======================================================
    # GUI
    # ======================================================

    def create_gui(self):

        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(2, weight=1)

        # Header
        header = tk.Frame(
            self.root,
            bg="#101827"
        )
        header.grid(
            row=0, column=0,
            sticky="ew",
            pady=(10, 5)
        )

        tk.Label(
            header,
            text="BRAILLEVISION AI",
            font=("Segoe UI", 25, "bold"),
            fg="#38BDF8",
            bg="#101827"
        ).pack()

        tk.Label(
            header,
            text="Bilingual Braille Input and Conversion Engine",
            font=("Segoe UI", 10),
            fg="#CBD5E1",
            bg="#101827"
        ).pack(pady=2)

        # Language
        language_frame = tk.Frame(
            self.root,
            bg="#1E293B",
            padx=15,
            pady=8
        )
        language_frame.grid(
            row=1, column=0,
            sticky="ew",
            padx=25,
            pady=5
        )

        tk.Label(
            language_frame,
            text="OUTPUT LANGUAGE",
            font=("Segoe UI", 10, "bold"),
            fg="white",
            bg="#1E293B"
        ).pack(side="left", padx=10)

        ttk.Radiobutton(
            language_frame,
            text="English",
            variable=self.language,
            value="en",
            command=self.update_output
        ).pack(side="left", padx=15)

        ttk.Radiobutton(
            language_frame,
            text="বাংলা",
            variable=self.language,
            value="bn",
            command=self.update_output
        ).pack(side="left", padx=15)

        # Main content
        main = tk.Frame(
            self.root,
            bg="#101827"
        )
        main.grid(
            row=2, column=0,
            sticky="nsew",
            padx=25,
            pady=5
        )

        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(0, weight=3)
        main.grid_rowconfigure(1, weight=2)

        # Braille input panel
        input_frame = tk.Frame(
            main,
            bg="#1E293B",
            padx=15,
            pady=8
        )
        input_frame.grid(
            row=0, column=0,
            sticky="nsew",
            pady=(0, 7)
        )

        tk.Label(
            input_frame,
            text="BRAILLE DOT KEYBOARD",
            font=("Segoe UI", 15, "bold"),
            fg="#38BDF8",
            bg="#1E293B"
        ).pack(pady=3)

        tk.Label(
            input_frame,
            text="F D S J K L = DOT 1 2 3 4 5 6",
            font=("Segoe UI", 10, "bold"),
            fg="#FACC15",
            bg="#1E293B"
        ).pack(pady=2)

        tk.Label(
            input_frame,
            text="Press dot keys or click buttons. SPACE = Finish Cell",
            font=("Segoe UI", 9),
            fg="#CBD5E1",
            bg="#1E293B"
        ).pack(pady=2)

        # Six dot buttons
        dots_frame = tk.Frame(
            input_frame,
            bg="#1E293B"
        )
        dots_frame.pack(pady=5)

        positions = [
            ("1", 0, 0, "F"),
            ("4", 0, 1, "J"),
            ("2", 1, 0, "D"),
            ("5", 1, 1, "K"),
            ("3", 2, 0, "S"),
            ("6", 2, 1, "L")
        ]

        for dot, row, col, key_name in positions:

            button = tk.Button(
                dots_frame,
                text=f"DOT {dot}  |  {key_name}",
                font=("Segoe UI", 10, "bold"),
                width=14,
                height=1,
                bg="#334155",
                fg="white",
                activebackground="#0284C7",
                activeforeground="white",
                relief="flat",
                command=lambda d=dot: self.add_dot(d)
            )

            button.grid(
                row=row,
                column=col,
                padx=5,
                pady=3
            )

            self.dot_buttons[dot] = button

        # Current cell
        tk.Label(
            input_frame,
            text="CURRENT BRAILLE CELL",
            font=("Segoe UI", 9, "bold"),
            fg="#FACC15",
            bg="#1E293B"
        ).pack(pady=(5, 2))

        self.current_cell_label = tk.Label(
            input_frame,
            text="⠀",
            font=("Segoe UI Symbol", 30),
            fg="white",
            bg="#0F172A",
            width=8,
            pady=2
        )
        self.current_cell_label.pack()

        self.selected_label = tk.Label(
            input_frame,
            text="Selected dots: None",
            font=("Segoe UI", 9),
            fg="#CBD5E1",
            bg="#1E293B"
        )
        self.selected_label.pack(pady=2)

        # Braille input display
        tk.Label(
            input_frame,
            text="BRAILLE INPUT",
            font=("Segoe UI", 11, "bold"),
            fg="#38BDF8",
            bg="#1E293B"
        ).pack(anchor="w", pady=(5, 2))

        self.input_box = tk.Text(
            input_frame,
            height=2,
            font=("Segoe UI Symbol", 25),
            bg="#0F172A",
            fg="white",
            wrap="word",
            relief="flat",
            padx=8,
            pady=5,
            state="disabled"
        )
        self.input_box.pack(
            fill="x",
            expand=False
        )

        tk.Button(
            input_frame,
            text="FINISH CELL  |  SPACE",
            font=("Segoe UI", 10, "bold"),
            bg="#0284C7",
            fg="white",
            relief="flat",
            padx=15,
            pady=6,
            command=self.finish_cell
        ).pack(pady=6)

        # Text output panel
        output_frame = tk.Frame(
            main,
            bg="#1E293B",
            padx=15,
            pady=8
        )
        output_frame.grid(
            row=1, column=0,
            sticky="nsew"
        )

        tk.Label(
            output_frame,
            text="TEXT OUTPUT",
            font=("Segoe UI", 15, "bold"),
            fg="#38BDF8",
            bg="#1E293B"
        ).pack(anchor="w", pady=3)

        self.output_box = tk.Text(
            output_frame,
            height=4,
            font=("Segoe UI", 20),
            bg="#0F172A",
            fg="#F8FAFC",
            wrap="word",
            relief="flat",
            padx=10,
            pady=8,
            state="disabled"
        )
        self.output_box.pack(
            fill="both",
            expand=True
        )

        # Controls
        controls = tk.Frame(
            self.root,
            bg="#101827"
        )
        controls.grid(
            row=3, column=0,
            sticky="ew",
            pady=7
        )

        tk.Button(
            controls,
            text="WORD SPACE",
            bg="#475569",
            fg="white",
            padx=12,
            pady=7,
            relief="flat",
            command=self.add_word_space
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="BACKSPACE",
            bg="#B45309",
            fg="white",
            padx=12,
            pady=7,
            relief="flat",
            command=self.backspace
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="CLEAR ALL",
            bg="#DC2626",
            fg="white",
            padx=12,
            pady=7,
            relief="flat",
            command=self.clear_all
        ).pack(side="left", padx=5)

        # ==================================================
        # NEW SPEECH AND COPY BUTTONS
        # ==================================================

        tk.Button(
            controls,
            text="SPEAK OUTPUT",
            bg="#16A34A",
            fg="white",
            padx=12,
            pady=7,
            relief="flat",
            command=self.speak_output
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="STOP VOICE",
            bg="#991B1B",
            fg="white",
            padx=12,
            pady=7,
            relief="flat",
            command=self.stop_speech
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="COPY OUTPUT",
            bg="#2563EB",
            fg="white",
            padx=12,
            pady=7,
            relief="flat",
            command=self.copy_output
        ).pack(side="left", padx=5)

        self.status_label = tk.Label(
            self.root,
            text="SYSTEM READY",
            font=("Segoe UI", 9, "bold"),
            fg="#22C55E",
            bg="#101827"
        )
        self.status_label.grid(
            row=4, column=0,
            sticky="ew",
            pady=(0, 7)
        )

    # ======================================================
    # DOT INPUT
    # ======================================================

    def add_dot(self, dot):

        if dot in self.current_dots:
            self.finish_cell()

        self.current_dots.add(dot)
        self.update_current_cell()

    # ======================================================
    # CURRENT CELL DISPLAY
    # ======================================================

    def update_current_cell(self):

        dots = sorted(
            self.current_dots,
            key=int
        )

        for dot, button in self.dot_buttons.items():

            button.configure(
                bg="#0284C7" if dot in self.current_dots
                else "#334155"
            )

        if dots:

            pattern = "".join(dots)

            try:
                symbol = dots_to_unicode(pattern)
            except Exception:
                symbol = "?"

            self.current_cell_label.configure(
                text=str(symbol)
            )

            self.selected_label.configure(
                text="Selected dots: " + ", ".join(dots)
            )

        else:

            self.current_cell_label.configure(text="⠀")
            self.selected_label.configure(
                text="Selected dots: None"
            )

        self.update_input_display()

    # ======================================================
    # FINISH CELL
    # ======================================================

    def finish_cell(self):

        if not self.current_dots:
            return

        pattern = "".join(
            sorted(self.current_dots, key=int)
        )

        try:
            symbol = str(dots_to_unicode(pattern))
        except Exception:
            symbol = "?"

        self.cells.append({
            "pattern": pattern,
            "symbol": symbol,
            "space": False
        })

        self.current_dots.clear()

        self.update_current_cell()
        self.update_input_display()
        self.update_output()

        self.status_label.configure(
            text="BRAILLE CELL COMPLETED",
            fg="#22C55E"
        )

    # ======================================================
    # INPUT DISPLAY
    # ======================================================

    def update_input_display(self):

        self.input_box.configure(state="normal")
        self.input_box.delete("1.0", tk.END)

        for cell in self.cells:

            if cell["space"]:
                self.input_box.insert(tk.END, " ")
            else:
                self.input_box.insert(
                    tk.END,
                    cell["symbol"]
                )

        if self.current_dots:

            pattern = "".join(
                sorted(self.current_dots, key=int)
            )

            try:
                symbol = dots_to_unicode(pattern)
            except Exception:
                symbol = "?"

            self.input_box.insert(tk.END, str(symbol))

        self.input_box.configure(state="disabled")
        self.input_box.see(tk.END)

    # ======================================================
    # CONVERSION
    # ======================================================

    def decode_backend(self, patterns):

        lang = self.language.get()

        language_options = (
            ["en", "English", "english"]
            if lang == "en"
            else ["bn", "Bangla", "bangla"]
        )

        last_error = None

        for language_name in language_options:

            try:
                result = braille_to_text(
                    " ".join(patterns),
                    language_name
                )

                if result is not None:
                    return str(result)

            except Exception as error:
                last_error = error

        if last_error:
            raise last_error

        return ""

    # ======================================================
    # ENGLISH FALLBACK
    # ======================================================

    def english_fallback(self, patterns):

        output = []

        for pattern in patterns:

            if pattern == "0":
                output.append(" ")
            elif pattern in ENGLISH_REVERSE:
                output.append(ENGLISH_REVERSE[pattern])
            else:
                output.append("?")

        return "".join(output)

    # ======================================================
    # UPDATE OUTPUT
    # ======================================================

    def update_output(self):

        if not self.cells:
            self.set_output("")
            return

        patterns = [
            "0" if cell["space"] else cell["pattern"]
            for cell in self.cells
        ]

        try:

            output = self.decode_backend(patterns)

            if not output and self.language.get() == "en":
                output = self.english_fallback(patterns)

            self.set_output(output)

            if output:
                self.status_label.configure(
                    text="CONVERSION SUCCESSFUL",
                    fg="#22C55E"
                )
            else:
                self.status_label.configure(
                    text="No output: check backend language mapping",
                    fg="#FACC15"
                )

        except Exception as error:

            self.set_output("")

            self.status_label.configure(
                text=f"CONVERSION ERROR: {error}",
                fg="#F87171"
            )

    # ======================================================
    # OUTPUT BOX
    # ======================================================

    def set_output(self, text):

        self.output_box.configure(state="normal")
        self.output_box.delete("1.0", tk.END)
        self.output_box.insert(tk.END, text)
        self.output_box.configure(state="disabled")
        self.output_box.see(tk.END)

    # ======================================================
    # COPY OUTPUT
    # ======================================================

    def copy_output(self):

        text = self.output_box.get(
            "1.0",
            "end-1c"
        ).strip()

        if not text:

            self.status_label.configure(
                text="NOTHING TO COPY",
                fg="#FACC15"
            )
            return

        try:

            pyperclip.copy(text)

            self.status_label.configure(
                text="TEXT COPIED SUCCESSFULLY",
                fg="#22C55E"
            )

        except Exception as error:

            self.status_label.configure(
                text=f"COPY ERROR: {error}",
                fg="#F87171"
            )

    # ======================================================
    # SPEAK OUTPUT
    # ======================================================

    def speak_output(self):

        text = self.output_box.get(
            "1.0",
            "end-1c"
        ).strip()

        if not text:

            self.status_label.configure(
                text="NO TEXT AVAILABLE TO SPEAK",
                fg="#FACC15"
            )
            return

        self.stop_speech()

        self.speech_stop_event.clear()

        self.status_label.configure(
            text="SPEAKING OUTPUT...",
            fg="#22C55E"
        )

        self.speech_thread = threading.Thread(
            target=self._speak_text,
            args=(text, self.language.get()),
            daemon=True
        )

        self.speech_thread.start()

    def _speak_text(self, text, language):

        engine = None

        try:

            with self.tts_lock:

                if self.speech_stop_event.is_set():
                    return

                engine = pyttsx3.init()
                self.tts_engine = engine

                voices = engine.getProperty("voices")

                selected_voice = None

                if language == "bn":

                    keywords = [
                        "bangla",
                        "bengali",
                        "bn-bd",
                        "bn-in"
                    ]

                else:

                    keywords = [
                        "english",
                        "en-us",
                        "en-gb"
                    ]

                for voice in voices:

                    voice_info = (
                        str(voice.name) + " " +
                        str(voice.id)
                    ).lower()

                    if any(
                        keyword in voice_info
                        for keyword in keywords
                    ):
                        selected_voice = voice.id
                        break

                if selected_voice:
                    engine.setProperty(
                        "voice",
                        selected_voice
                    )

                engine.setProperty("rate", 145)
                engine.setProperty("volume", 1.0)

                if not self.speech_stop_event.is_set():

                    engine.say(text)
                    engine.runAndWait()

                engine.stop()

                self.tts_engine = None

            if not self.speech_stop_event.is_set():

                self.root.after(
                    0,
                    lambda: self.status_label.configure(
                        text="SPEECH COMPLETED",
                        fg="#22C55E"
                    )
                )

        except Exception as error:

            self.tts_engine = None

            self.root.after(
                0,
                lambda err=str(error): self.status_label.configure(
                    text=f"SPEECH ERROR: {err}",
                    fg="#F87171"
                )
            )

        finally:

            self.tts_engine = None

    # ======================================================
    # STOP VOICE
    # ======================================================

    def stop_speech(self):

        self.speech_stop_event.set()

        try:

            if self.tts_engine is not None:
                self.tts_engine.stop()

        except Exception as error:

            print("Speech stop error:", error)

        self.status_label.configure(
            text="SPEECH STOP REQUESTED",
            fg="#FACC15"
        )

    # ======================================================
    # WORD SPACE + AUTO VOICE
    # ======================================================

    def add_word_space(self):

        if self.current_dots:
            self.finish_cell()

        if self.cells and not self.cells[-1]["space"]:

            self.cells.append({
                "pattern": "0",
                "symbol": " ",
                "space": True
            })

            self.update_input_display()
            self.update_output()

            # Automatically speak completed text
            self.root.after(
                200,
                self.speak_output
            )

    # ======================================================
    # BACKSPACE
    # ======================================================

    def backspace(self):

        if self.current_dots:

            last_dot = sorted(
                self.current_dots,
                key=int
            )[-1]

            self.current_dots.remove(last_dot)

            self.update_current_cell()
            return

        if self.cells:
            self.cells.pop()
            self.update_input_display()
            self.update_output()

    # ======================================================
    # CLEAR ALL
    # ======================================================

    def clear_all(self):

        self.stop_speech()

        self.current_dots.clear()
        self.cells.clear()

        self.update_current_cell()
        self.update_input_display()
        self.update_output()

        self.status_label.configure(
            text="ALL INPUT CLEARED",
            fg="#22C55E"
        )

    # ======================================================
    # KEYBOARD LISTENER
    # ======================================================

    def start_keyboard(self):

        try:

            from pynput import keyboard

            def on_press(key):

                if key in self.pressed_keys:
                    return

                self.pressed_keys.add(key)

                try:
                    char = key.char.lower()
                except (AttributeError, TypeError):
                    char = None

                if char in KEY_TO_DOT:

                    dot = KEY_TO_DOT[char]

                    self.root.after(
                        0,
                        lambda d=dot: self.add_dot(d)
                    )

                elif key == keyboard.Key.space:

                    self.root.after(
                        0,
                        self.finish_cell
                    )

                elif key == keyboard.Key.enter:

                    self.root.after(
                        0,
                        self.add_word_space
                    )

                elif key == keyboard.Key.backspace:

                    self.root.after(
                        0,
                        self.backspace
                    )

                elif key == keyboard.Key.esc:

                    self.root.after(
                        0,
                        self.clear_all
                    )

            def on_release(key):

                self.pressed_keys.discard(key)

            self.listener = keyboard.Listener(
                on_press=on_press,
                on_release=on_release,
                suppress=False
            )

            self.listener.start()

            self.status_label.configure(
                text="KEYBOARD ACTIVE: F D S J K L",
                fg="#22C55E"
            )

        except Exception as error:

            self.status_label.configure(
                text=f"Keyboard error: {error}",
                fg="#F87171"
            )

    # ======================================================
    # CLOSE
    # ======================================================

    def close_application(self):

        self.speech_stop_event.set()

        try:

            if self.listener:
                self.listener.stop()

            if self.tts_engine:
                self.tts_engine.stop()

        except Exception:
            pass

        self.root.destroy()


# ==========================================================
# RUN APPLICATION
# ==========================================================

if __name__ == "__main__":

    root = tk.Tk()
    app = BrailleVisionAI(root)
    root.mainloop()
