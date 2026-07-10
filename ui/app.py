import customtkinter as ctk
from tkinter import filedialog, messagebox
import os

from config import *
from core import count_words
from tasks import AttackTask

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ZIP Cracker  //  Dictionary Attack")
        self.geometry(f"{WINDOW_W}x{WINDOW_H}")
        self.resizable(False, False)
        self.configure(fg_color=BG)

        self._zip_path    = ctk.StringVar()
        self._dico_path   = ctk.StringVar()
        self._total_words = 0
        self._task        = None

        self._build()

    # ── Construction ──────────────────────────────────────────────────────────

    def _build(self):
        self._build_header()
        ctk.CTkFrame(self, fg_color=GREEN, height=2, corner_radius=0).pack(fill="x")
        body = ctk.CTkFrame(self, fg_color=BG)
        body.pack(fill="both", expand=True, padx=24, pady=20)
        self._build_file_section(body)
        self._build_intensity(body)
        self._build_progress(body)
        self._build_log(body)
        self._build_buttons(body)

    def _build_header(self):
        f = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=0, height=64)
        f.pack(fill="x")
        f.pack_propagate(False)
        ctk.CTkLabel(f, text="⚡ ZIP CRACKER",
                     font=("Courier New", 22, "bold"), text_color=GREEN
                     ).place(relx=0.5, rely=0.45, anchor="center")
        ctk.CTkLabel(f, text="dictionary attack tool",
                     font=("Courier New", 10), text_color=TEXT_DIM
                     ).place(relx=0.5, rely=0.80, anchor="center")

    def _build_file_section(self, parent):
        self._section_label(parent, "01  /  ARCHIVE ZIP")
        self._zip_entry, _ = self._file_row(parent, self._zip_path,
                                             "Aucun fichier sélectionné…", self._pick_zip)

        self._section_label(parent, "02  /  DICTIONNAIRE")
        self._dico_entry, _ = self._file_row(parent, self._dico_path,
                                              "Aucun fichier sélectionné…", self._pick_dico)

    def _build_intensity(self, parent):
        self._section_label(parent, "03  /  INTENSITÉ  (vitesse vs CPU)")
        frame = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=10)
        frame.pack(fill="x", pady=(4, 12))

        self._intensity_var = ctk.IntVar(value=3)
        row = ctk.CTkFrame(frame, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=12)

        ctk.CTkSlider(
            row, from_=1, to=5, number_of_steps=4,
            variable=self._intensity_var,
            button_color=GREEN, button_hover_color=GREEN_DIM,
            progress_color=GREEN_DIM, fg_color=BORDER,
            command=self._on_intensity_change
        ).pack(side="left", fill="x", expand=True, padx=(0, 16))

        self._intensity_label = ctk.CTkLabel(
            row, text="⚡ Moyen",
            font=("Segoe UI", 12, "bold"), text_color=GREEN, width=100
        )
        self._intensity_label.pack(side="right")

        ticks = ctk.CTkFrame(frame, fg_color="transparent")
        ticks.pack(fill="x", padx=16, pady=(0, 8))
        for t in ["Léger", "Bas", "Moyen", "Élevé", "Maximal"]:
            ctk.CTkLabel(ticks, text=t, font=("Segoe UI", 9),
                         text_color=TEXT_DIM).pack(side="left", expand=True)

    def _build_progress(self, parent):
        self._section_label(parent, "04  /  PROGRESSION")
        frame = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=10)
        frame.pack(fill="x", pady=(4, 12))

        self._progress = ctk.CTkProgressBar(
            frame, height=14, corner_radius=6,
            progress_color=GREEN, fg_color=BORDER
        )
        self._progress.set(0)
        self._progress.pack(fill="x", padx=16, pady=(12, 6))

        stats = ctk.CTkFrame(frame, fg_color="transparent")
        stats.pack(fill="x", padx=16, pady=(0, 12))
        self._lbl_tried = ctk.CTkLabel(stats, text="Essais : 0",       font=FONT_MONO, text_color=TEXT_DIM)
        self._lbl_tried.pack(side="left")
        self._lbl_total = ctk.CTkLabel(stats, text="Total : —",        font=FONT_MONO, text_color=TEXT_DIM)
        self._lbl_total.pack(side="left", padx=24)
        self._lbl_speed = ctk.CTkLabel(stats, text="Vitesse : — m/s", font=FONT_MONO, text_color=TEXT_DIM)
        self._lbl_speed.pack(side="right")

    def _build_log(self, parent):
        self._section_label(parent, "05  /  LOG")
        self._log = ctk.CTkTextbox(
            parent, height=90, font=FONT_MONO,
            fg_color="#070810", text_color=GREEN,
            border_color=BORDER, border_width=1, corner_radius=8
        )
        self._log.pack(fill="x", pady=(4, 16))
        self._log.configure(state="disabled")

    def _build_buttons(self, parent):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x")

        self._btn_start = ctk.CTkButton(
            row, text="▶  DÉMARRER", height=46,
            font=("Courier New", 14, "bold"),
            fg_color=GREEN_DIM, hover_color=GREEN,
            text_color="#000000", corner_radius=10,
            command=self._start
        )
        self._btn_start.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self._btn_stop = ctk.CTkButton(
            row, text="■  ARRÊTER", height=46,
            font=("Courier New", 14, "bold"),
            fg_color="#3a1020", hover_color=RED,
            text_color=RED, corner_radius=10,
            command=self._stop, state="disabled"
        )
        self._btn_stop.pack(side="right", fill="x", expand=True, padx=(8, 0))

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _section_label(self, parent, text):
        ctk.CTkLabel(parent, text=text,
                     font=("Courier New", 10, "bold"),
                     text_color=TEXT_DIM).pack(anchor="w", pady=(0, 2))

    def _file_row(self, parent, var, placeholder, cmd):
        frame = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=10)
        frame.pack(fill="x", pady=(4, 12))
        entry = ctk.CTkEntry(
            frame, textvariable=var, placeholder_text=placeholder,
            font=FONT_MONO, text_color=TEXT,
            fg_color="#0a0c10", border_color=BORDER, height=38
        )
        entry.pack(side="left", fill="x", expand=True, padx=(12, 8), pady=10)
        btn = ctk.CTkButton(
            frame, text="Parcourir", width=110,
            font=FONT_UI, fg_color=BORDER, hover_color="#2a3050",
            text_color=TEXT, corner_radius=8, height=36, command=cmd
        )
        btn.pack(side="right", padx=(0, 12), pady=10)
        return entry, btn

    def _log_write(self, msg):
        self._log.configure(state="normal")
        self._log.insert("end", msg + "\n")
        self._log.see("end")
        self._log.configure(state="disabled")

    def _set_buttons(self, running: bool):
        self._btn_start.configure(state="disabled" if running else "normal")
        self._btn_stop.configure(state="normal"   if running else "disabled")

    # ── Événements ────────────────────────────────────────────────────────────

    def _pick_zip(self):
        p = filedialog.askopenfilename(filetypes=[("ZIP files", "*.zip"), ("All", "*.*")])
        if p:
            self._zip_path.set(p)
            self._log_write(f"[+] Archive : {os.path.basename(p)}")

    def _pick_dico(self):
        p = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("All", "*.*")])
        if p:
            self._dico_path.set(p)
            try:
                self._total_words = count_words(p)
                self._lbl_total.configure(text=f"Total : {self._total_words:,}")
                self._log_write(f"[+] Dico : {os.path.basename(p)}  ({self._total_words:,} mots)")
            except Exception as e:
                self._log_write(f"[!] Erreur : {e}")

    def _on_intensity_change(self, _=None):
        self._intensity_label.configure(
            text=INTENSITY_LABELS.get(self._intensity_var.get(), ""))

    def _start(self):
        if not self._zip_path.get():
            messagebox.showerror("Erreur", "Sélectionne un fichier ZIP.")
            return
        if not self._dico_path.get():
            messagebox.showerror("Erreur", "Sélectionne un dictionnaire.")
            return

        self._progress.set(0)
        self._progress.configure(progress_color=GREEN)
        self._log_write("─" * 48)
        self._log_write("[>] Démarrage de l'attaque…")
        self._set_buttons(running=True)

        self._task = AttackTask(
            zip_path   = self._zip_path.get(),
            dico_path  = self._dico_path.get(),
            intensity  = self._intensity_var.get(),
            on_progress  = self._cb_progress,
            on_found     = self._cb_found,
            on_not_found = self._cb_not_found,
            on_error     = self._cb_error,
        )
        self._task.start()

    def _stop(self):
        if self._task:
            self._task.stop()
        self._log_write("[■] Arrêté par l'utilisateur.")
        self._set_buttons(running=False)

    # ── Callbacks depuis le thread ────────────────────────────────────────────

    def _cb_progress(self, tried, speed):
        ratio = (tried / self._total_words) if self._total_words else 0
        self.after(0, self._lbl_tried.configure, {"text": f"Essais : {tried:,}"})
        self.after(0, self._lbl_speed.configure, {"text": f"Vitesse : {speed:,} m/s"})
        self.after(0, self._progress.set, min(ratio, 1.0))

    def _cb_found(self, password, tried, elapsed):
        self.after(0, self._progress.set, 1.0)
        self.after(0, self._log_write, f"🔓 TROUVÉ : {password}  ({tried:,} essais, {elapsed:.1f}s)")
        self.after(0, self._set_buttons, False)
        self.after(0, messagebox.showinfo, "Succès !", f"Mot de passe :\n\n  {password}")

    def _cb_not_found(self):
        self.after(0, self._progress.configure, {"progress_color": RED})
        self.after(0, self._progress.set, 1.0)
        self.after(0, self._log_write, "❌ Aucun mot de passe trouvé.")
        self.after(0, self._set_buttons, False)

    def _cb_error(self, msg):
        self.after(0, self._log_write, f"[!] Erreur : {msg}")
        self.after(0, self._set_buttons, False)
