"""
Jarvis GUI — a lightweight desktop front-end for the existing voice pipeline.

Runs the same listen -> understand -> act -> speak loop as main.py, but shows
it visually. The voice loop runs on a background thread; a queue.Queue passes
events to the Tkinter UI thread, since Tkinter itself is not thread-safe.

Run:
    python gui.py
"""

import config  # noqa: F401  (loads .env)

import queue
import threading
import time
import tkinter as tk

import customtkinter as ctk
import speech_recognition as sr

from core.listener import listen_for_command, calibrate
from core.speaker import say
from core.brain import ask
from skills.registry import find_and_run

import skills.files          # noqa: F401
import skills.smart_home      # noqa: F401
import skills.system           # noqa: F401
import skills.web               # noqa: F401
import skills.apps               # noqa: F401

BG = "#0D1420"
CARD = "#121B2B"
INK = "#E7ECF3"
INK_DIM = "#93A2B8"
TEAL = "#4FD8C4"
GOLD = "#D9B26A"

STATUS_COLORS = {
    "idle": INK_DIM,
    "listening": TEAL,
    "thinking": GOLD,
    "speaking": "#6EE9D6",
}
STATUS_LABELS = {
    "idle": 'Say "Jarvis" to begin',
    "listening": "Listening...",
    "thinking": "Thinking...",
    "speaking": "Speaking...",
}

event_queue = queue.Queue()
paused = threading.Event()  # set = paused


def voice_worker():
    recognizer = sr.Recognizer()
    microphone = sr.Microphone()
    calibrate(recognizer, microphone)
    event_queue.put(("status", "idle"))

    while True:
        if paused.is_set():
            time.sleep(0.2)
            continue

        event_queue.put(("status", "listening"))
        command = listen_for_command(recognizer, microphone)
        if command is None or paused.is_set():
            continue

        event_queue.put(("you", command if command else "(said Jarvis)"))
        event_queue.put(("status", "thinking"))

        response = "Yes?" if command == "" else (find_and_run(command) or ask(command))

        event_queue.put(("jarvis", response))
        event_queue.put(("status", "speaking"))
        say(response)
        event_queue.put(("status", "idle"))


def handle_typed_command(text):
    def run():
        event_queue.put(("you", text))
        event_queue.put(("status", "thinking"))
        response = find_and_run(text) or ask(text)
        event_queue.put(("jarvis", response))
        event_queue.put(("status", "speaking"))
        say(response)
        event_queue.put(("status", "idle"))
    threading.Thread(target=run, daemon=True).start()


class JarvisApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.title("JARVIS")
        self.geometry("460x640")
        self.configure(fg_color=BG)

        self.canvas = tk.Canvas(self, width=140, height=140, bg=BG, highlightthickness=0)
        self.canvas.pack(pady=(28, 6))
        self.orb = self.canvas.create_oval(20, 20, 120, 120, fill=STATUS_COLORS["idle"], outline="")

        self.status_label = ctk.CTkLabel(
            self, text=STATUS_LABELS["idle"], text_color=INK_DIM,
            font=ctk.CTkFont(family="Consolas", size=13),
        )
        self.status_label.pack(pady=(0, 16))

        self.transcript = ctk.CTkTextbox(
            self, width=420, height=380, fg_color=CARD, text_color=INK,
            font=ctk.CTkFont(family="Consolas", size=12), wrap="word",
        )
        self.transcript.pack(padx=20, pady=(0, 14))
        self.transcript.configure(state="disabled")

        input_row = ctk.CTkFrame(self, fg_color="transparent")
        input_row.pack(padx=20, fill="x")

        self.entry = ctk.CTkEntry(
            input_row, placeholder_text="Type a command instead...",
            fg_color=CARD, text_color=INK, border_color=TEAL,
        )
        self.entry.pack(side="left", expand=True, fill="x", padx=(0, 8))
        self.entry.bind("<Return>", self.on_send)

        send_btn = ctk.CTkButton(
            input_row, text="Send", width=70, fg_color=TEAL, text_color=BG,
            hover_color="#6EE9D6", command=self.on_send,
        )
        send_btn.pack(side="left")

        self.pause_btn = ctk.CTkButton(
            self, text="Pause Listening", fg_color=CARD, text_color=INK,
            hover_color="#1B2739", border_width=1, border_color=GOLD,
            command=self.toggle_pause,
        )
        self.pause_btn.pack(pady=(14, 20))

        self.after(100, self.poll_queue)

    def on_send(self, event=None):
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, "end")
        handle_typed_command(text)

    def toggle_pause(self):
        if paused.is_set():
            paused.clear()
            self.pause_btn.configure(text="Pause Listening")
        else:
            paused.set()
            self.pause_btn.configure(text="Resume Listening")
            self.set_status("idle", "Paused")

    def append_line(self, prefix, text):
        self.transcript.configure(state="normal")
        self.transcript.insert("end", f"{prefix} {text}\n\n")
        self.transcript.configure(state="disabled")
        self.transcript.see("end")

    def set_status(self, status, label=None):
        self.canvas.itemconfig(self.orb, fill=STATUS_COLORS.get(status, INK_DIM))
        self.status_label.configure(text=label or STATUS_LABELS.get(status, status))

    def poll_queue(self):
        try:
            while True:
                kind, payload = event_queue.get_nowait()
                if kind == "status":
                    self.set_status(payload)
                elif kind == "you":
                    self.append_line("You:", payload)
                elif kind == "jarvis":
                    self.append_line("Jarvis:", payload)
        except queue.Empty:
            pass
        self.after(100, self.poll_queue)


def main():
    threading.Thread(target=voice_worker, daemon=True).start()
    app = JarvisApp()
    app.mainloop()


if __name__ == "__main__":
    main()