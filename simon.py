#!/usr/bin/env python3

import random
import sys
import time
import tkinter as tk

try:
    import winsound
    HAVE_SOUND = True
except Exception:
    HAVE_SOUND = False

PAD_SIZE = 160
GAP = 14
FLASH_MS = 450
PAUSE_MS = 180
HUMAN_FLASH_MS = 220
START_PAUSE_MS = 700
BG = "#0f1115"

PADS = [
    {"name": "Green",  "base": "#2dd36f", "lit": "#6df09f", "tone": 415},
    {"name": "Red",    "base": "#ef4444", "lit": "#ff7b7b", "tone": 311},
    {"name": "Yellow", "base": "#f59e0b", "lit": "#ffd166", "tone": 252},
    {"name": "Blue",   "base": "#3b82f6", "lit": "#7fb3ff", "tone": 208},
]

class SimonGame:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Simon (Tkinter)")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.sequence = []
        self.step_index = 0
        self.level = 0
        self.high_score = 0
        self.playing_back = False
        self.game_active = False

        self._build_ui()

    def _build_ui(self):
        top = tk.Frame(self.root, bg=BG)
        top.pack(padx=16, pady=(16, 8))

        self.level_var = tk.StringVar(value="Level: 0")
        self.high_var = tk.StringVar(value="High score: 0")
        self.status_var = tk.StringVar(value="Click Start to begin")

        level_lbl = tk.Label(top, textvariable=self.level_var, fg="#e5e7eb", bg=BG, font=("Segoe UI", 12, "bold"))
        high_lbl = tk.Label(top, textvariable=self.high_var, fg="#94a3b8", bg=BG, font=("Segoe UI", 10))
        status_lbl = tk.Label(self.root, textvariable=self.status_var, fg="#cbd5e1", bg=BG, font=("Segoe UI", 11))

        level_lbl.grid(row=0, column=0, sticky="w", padx=(0, 10))
        high_lbl.grid(row=0, column=1, sticky="w")

        board = tk.Frame(self.root, bg=BG)
        board.pack(padx=16, pady=8)

        self.buttons = []
        for i, pad in enumerate(PADS):
            btn = tk.Canvas(board, width=PAD_SIZE, height=PAD_SIZE, highlightthickness=0, bd=0, bg=BG)
            self._draw_pad(btn, pad["base"])
            btn.grid(row=i // 2, column=i % 2, padx=GAP, pady=GAP)
            btn.bind("<Button-1>", lambda e, idx=i: self.on_pad_click(idx))
            self.buttons.append(btn)

        status_lbl.pack(pady=(4, 0))

        controls = tk.Frame(self.root, bg=BG)
        controls.pack(padx=16, pady=(8, 16))

        self.start_btn = tk.Button(
            controls, text="Start", command=self.start_game,
            fg="#0b1020", bg="#a3e635", activebackground="#bef264",
            font=("Segoe UI", 11, "bold"), padx=16, pady=6, relief="flat"
        )
        self.start_btn.grid(row=0, column=0, padx=(0, 8))

        self.reset_btn = tk.Button(
            controls, text="Reset", command=self.reset_game,
            fg="#0b1020", bg="#fde047", activebackground="#facc15",
            font=("Segoe UI", 11, "bold"), padx=16, pady=6, relief="flat", state="disabled"
        )
        self.reset_btn.grid(row=0, column=1)

    def _draw_pad(self, canvas: tk.Canvas, color: str):
        r = 26
        w = PAD_SIZE
        h = PAD_SIZE
        canvas.delete("all")
        canvas.create_arc((0, 0, 2*r, 2*r), start=90, extent=90, fill=color, outline=color)
        canvas.create_arc((w-2*r, 0, w, 2*r), start=0, extent=90, fill=color, outline=color)
        canvas.create_arc((0, h-2*r, 2*r, h), start=180, extent=90, fill=color, outline=color)
        canvas.create_arc((w-2*r, h-2*r, w, h), start=270, extent=90, fill=color, outline=color)
        canvas.create_rectangle((r, 0, w-r, h), fill=color, outline=color)
        canvas.create_rectangle((0, r, w, h-r), fill=color, outline=color)

    def start_game(self):
        if self.playing_back:
            return
        self.sequence.clear()
        self.level = 0
        self.step_index = 0
        self.game_active = True
        self.status_var.set("Watch the sequence...")
        self.start_btn.config(state="disabled")
        self.reset_btn.config(state="normal")
        self.root.after(START_PAUSE_MS, self.next_round)

    def reset_game(self):
        if self.playing_back:
            return
        self.sequence.clear()
        self.level = 0
        self.step_index = 0
        self.game_active = False
        self.level_var.set("Level: 0")
        self.status_var.set("Reset. Click Start to play again.")
        self.start_btn.config(state="normal")
        self.reset_btn.config(state="disabled")

    def next_round(self):
        self.sequence.append(random.randint(0, 3))
        self.level += 1
        self.level_var.set(f"Level: {self.level}")
        self.step_index = 0
        self.status_var.set("Watch the sequence...")
        self.play_sequence()

    def play_sequence(self):
        self.playing_back = True
        for i, idx in enumerate(self.sequence):
            delay = i * (FLASH_MS + PAUSE_MS)
            self.root.after(delay, lambda pad_idx=idx: self.flash_pad(pad_idx, FLASH_MS))
        total = len(self.sequence) * (FLASH_MS + PAUSE_MS)
        self.root.after(total, self._sequence_done)

    def _sequence_done(self):
        self.playing_back = False
        if self.game_active:
            self.status_var.set("Your turn: repeat the sequence")

    def on_pad_click(self, idx: int):
        if not self.game_active or self.playing_back:
            return
        self.flash_pad(idx, HUMAN_FLASH_MS)
        expected = self.sequence[self.step_index]
        if idx == expected:
            self.step_index += 1
            if self.step_index == len(self.sequence):
                self.high_score = max(self.high_score, self.level)
                self.high_var.set(f"High score: {self.high_score}")
                self.status_var.set("Nice! Get ready...")
                self.root.after(START_PAUSE_MS, self.next_round)
        else:
            self.game_over()

    def game_over(self):
        self.game_active = False
        self.status_var.set(f"Oops! You reached level {self.level}. Click Start to try again.")
        self.blink_all(times=2)
        self.start_btn.config(state="normal")
        self.reset_btn.config(state="disabled")

    def blink_all(self, times=2):
        def one_blink(k=0):
            if k >= times:
                return
            for i in range(4):
                self._set_pad_color(i, PADS[i]["lit"])
            self._maybe_beep(180)
            self.root.after(220, lambda: off_blink(k))
        def off_blink(k):
            for i in range(4):
                self._set_pad_color(i, PADS[i]["base"])
            self.root.after(140, lambda: one_blink(k+1))
        one_blink(0)

    def flash_pad(self, idx: int, duration_ms: int):
        self._set_pad_color(idx, PADS[idx]["lit"])
        self._maybe_beep(duration_ms, freq=PADS[idx]["tone"])
        self.root.after(duration_ms, lambda: self._set_pad_color(idx, PADS[idx]["base"]))

    def _set_pad_color(self, idx: int, color: str):
        self._draw_pad(self.buttons[idx], color)
        self.buttons[idx].update_idletasks()

    def _maybe_beep(self, duration_ms: int, freq: int = 400):
        if HAVE_SOUND:
            try:
                winsound.Beep(freq, max(50, duration_ms - 20))
            except Exception:
                pass

def main():
    root = tk.Tk()
    game = SimonGame(root)
    root.mainloop()

if __name__ == "__main__":
    main()
