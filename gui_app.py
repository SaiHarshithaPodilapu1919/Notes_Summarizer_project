"""
Automatic Notes Summarizer — Tkinter GUI
=========================================
A clean desktop GUI for the NLP summarizer.
Run: python gui_app.py
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, font
from summarizer import generate_summary, EXAMPLE_TEXT


# ─── Color Palette ────────────────────────────────────────────────────────────
COLORS = {
    "bg":        "#1E1E2E",    # dark navy background
    "panel":     "#2A2A3E",    # slightly lighter panel
    "card":      "#313145",    # card surface
    "accent":    "#7C6FCD",    # purple accent
    "accent2":   "#5DCAA5",    # teal accent
    "text":      "#CDD6F4",    # primary text
    "muted":     "#6C7086",    # muted text
    "highlight": "#F9E2AF",    # sentence highlight (amber)
    "border":    "#45475A",    # border color
    "key_bg":    "#1E3A2F",    # key sentence background
    "stat_bg":   "#252538",    # stat card background
}


class NoteSummarizerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Automatic Notes Summarizer")
        self.geometry("1100x750")
        self.configure(bg=COLORS["bg"])
        self.resizable(True, True)

        self._setup_fonts()
        self._build_ui()

    def _setup_fonts(self):
        self.f_title  = font.Font(family="Segoe UI", size=16, weight="bold")
        self.f_header = font.Font(family="Segoe UI", size=11, weight="bold")
        self.f_body   = font.Font(family="Segoe UI", size=10)
        self.f_mono   = font.Font(family="Consolas",  size=10)
        self.f_small  = font.Font(family="Segoe UI", size=9)
        self.f_stat   = font.Font(family="Segoe UI", size=18, weight="bold")

    def _build_ui(self):
        # ── Header ──
        header = tk.Frame(self, bg=COLORS["panel"], pady=14)
        header.pack(fill="x")
        tk.Label(header, text="Automatic Notes Summarizer",
                 bg=COLORS["panel"], fg=COLORS["text"],
                 font=self.f_title).pack(side="left", padx=20)
        tk.Label(header, text="NLP-Based Extractive Summarization",
                 bg=COLORS["panel"], fg=COLORS["muted"],
                 font=self.f_small).pack(side="left", padx=4)

        # ── Main Content ──
        main = tk.Frame(self, bg=COLORS["bg"])
        main.pack(fill="both", expand=True, padx=16, pady=12)

        # Left column (input + controls)
        left = tk.Frame(main, bg=COLORS["bg"])
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))

        # Right column (output)
        right = tk.Frame(main, bg=COLORS["bg"])
        right.pack(side="right", fill="both", expand=True, padx=(8, 0))

        self._build_input_panel(left)
        self._build_controls(left)
        self._build_output_panel(right)
        self._build_stats_bar()

    def _build_input_panel(self, parent):
        tk.Label(parent, text="Input Text / Notes",
                 bg=COLORS["bg"], fg=COLORS["muted"],
                 font=self.f_header).pack(anchor="w", pady=(0, 4))

        self.input_text = scrolledtext.ScrolledText(
            parent, wrap=tk.WORD, height=18,
            bg=COLORS["card"], fg=COLORS["text"],
            insertbackground=COLORS["text"],
            font=self.f_body, relief="flat",
            borderwidth=1, padx=10, pady=10,
            selectbackground=COLORS["accent"]
        )
        self.input_text.pack(fill="both", expand=True)

        # word count label
        self.input_count_var = tk.StringVar(value="0 words")
        tk.Label(parent, textvariable=self.input_count_var,
                 bg=COLORS["bg"], fg=COLORS["muted"],
                 font=self.f_small).pack(anchor="e", pady=(2, 0))

        self.input_text.bind("<KeyRelease>", self._update_input_count)

    def _build_controls(self, parent):
        ctrl = tk.Frame(parent, bg=COLORS["bg"])
        ctrl.pack(fill="x", pady=10)

        # Summary length
        tk.Label(ctrl, text="Summary length:",
                 bg=COLORS["bg"], fg=COLORS["muted"],
                 font=self.f_body).pack(side="left", padx=(0, 8))

        self.length_var = tk.StringVar(value="medium")
        for val, label in [("short", "Short"), ("medium", "Medium"), ("long", "Long")]:
            rb = tk.Radiobutton(ctrl, text=label, variable=self.length_var, value=val,
                                bg=COLORS["bg"], fg=COLORS["text"],
                                selectcolor=COLORS["panel"],
                                activebackground=COLORS["bg"],
                                activeforeground=COLORS["accent"],
                                font=self.f_body)
            rb.pack(side="left", padx=4)

        # Buttons
        btn_frame = tk.Frame(parent, bg=COLORS["bg"])
        btn_frame.pack(fill="x", pady=(0, 4))

        self._make_btn(btn_frame, "Summarize", self._run_summary,
                       COLORS["accent"]).pack(side="left", padx=(0, 8))
        self._make_btn(btn_frame, "Load Example", self._load_example,
                       COLORS["accent2"]).pack(side="left", padx=(0, 8))
        self._make_btn(btn_frame, "Clear", self._clear_all,
                       COLORS["muted"]).pack(side="left")

    def _make_btn(self, parent, text, cmd, color):
        return tk.Button(parent, text=text, command=cmd,
                         bg=color, fg="white",
                         font=self.f_body,
                         relief="flat", padx=14, pady=6,
                         cursor="hand2",
                         activebackground=COLORS["panel"],
                         activeforeground="white")

    def _build_output_panel(self, parent):
        # Tabs for Summary / Key Sentences / Sentence Scores
        self.notebook = ttk.Notebook(parent)
        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook",
                        background=COLORS["bg"],
                        borderwidth=0)
        style.configure("TNotebook.Tab",
                        background=COLORS["panel"],
                        foreground=COLORS["muted"],
                        padding=[12, 6],
                        font=("Segoe UI", 10))
        style.map("TNotebook.Tab",
                  background=[("selected", COLORS["accent"])],
                  foreground=[("selected", "white")])

        self.notebook.pack(fill="both", expand=True)

        # Tab 1: Summary
        tab1 = tk.Frame(self.notebook, bg=COLORS["bg"])
        self.notebook.add(tab1, text="  Summary  ")

        tk.Label(tab1, text="Generated Summary",
                 bg=COLORS["bg"], fg=COLORS["muted"],
                 font=self.f_header).pack(anchor="w", pady=(8, 4), padx=4)

        self.summary_text = scrolledtext.ScrolledText(
            tab1, wrap=tk.WORD, height=14,
            bg=COLORS["card"], fg=COLORS["text"],
            font=self.f_body, relief="flat",
            borderwidth=0, padx=10, pady=10,
            state="disabled"
        )
        self.summary_text.pack(fill="both", expand=True, padx=4)

        self.summary_count_var = tk.StringVar(value="0 words")
        tk.Label(tab1, textvariable=self.summary_count_var,
                 bg=COLORS["bg"], fg=COLORS["muted"],
                 font=self.f_small).pack(anchor="e", padx=4, pady=2)

        # Tab 2: Key Sentences
        tab2 = tk.Frame(self.notebook, bg=COLORS["bg"])
        self.notebook.add(tab2, text="  Key Sentences  ")

        tk.Label(tab2, text="Top-ranked sentences from your text:",
                 bg=COLORS["bg"], fg=COLORS["muted"],
                 font=self.f_small).pack(anchor="w", pady=(8, 4), padx=4)

        self.keys_frame = tk.Frame(tab2, bg=COLORS["bg"])
        self.keys_frame.pack(fill="both", expand=True, padx=4)

        # Tab 3: Scores
        tab3 = tk.Frame(self.notebook, bg=COLORS["bg"])
        self.notebook.add(tab3, text="  Sentence Scores  ")

        self.scores_text = scrolledtext.ScrolledText(
            tab3, wrap=tk.WORD, height=16,
            bg=COLORS["card"], fg=COLORS["text"],
            font=self.f_mono, relief="flat",
            borderwidth=0, padx=10, pady=10,
            state="disabled"
        )
        self.scores_text.pack(fill="both", expand=True, padx=4, pady=8)

    def _build_stats_bar(self):
        self.stats_bar = tk.Frame(self, bg=COLORS["stat_bg"], pady=10)
        self.stats_bar.pack(fill="x", side="bottom")

        self.stat_vars = {}
        stats_def = [
            ("orig_words", "Original Words"),
            ("summ_words", "Summary Words"),
            ("reduction",  "Reduction"),
            ("keywords",   "Top Keywords"),
        ]
        for key, label in stats_def:
            cell = tk.Frame(self.stats_bar, bg=COLORS["stat_bg"])
            cell.pack(side="left", expand=True)

            var = tk.StringVar(value="—")
            self.stat_vars[key] = var
            tk.Label(cell, textvariable=var,
                     bg=COLORS["stat_bg"], fg=COLORS["text"],
                     font=self.f_stat).pack()
            tk.Label(cell, text=label,
                     bg=COLORS["stat_bg"], fg=COLORS["muted"],
                     font=self.f_small).pack()

    # ── Actions ───────────────────────────────────────────────────────────────

    def _update_input_count(self, event=None):
        text = self.input_text.get("1.0", tk.END).strip()
        words = len(text.split()) if text else 0
        self.input_count_var.set(f"{words} words")

    def _load_example(self):
        self.input_text.delete("1.0", tk.END)
        self.input_text.insert("1.0", EXAMPLE_TEXT)
        self._update_input_count()

    def _clear_all(self):
        self.input_text.delete("1.0", tk.END)
        self._set_summary("")
        self._clear_keys()
        self._set_scores_text("")
        self.input_count_var.set("0 words")
        self.summary_count_var.set("0 words")
        for var in self.stat_vars.values():
            var.set("—")

    def _run_summary(self):
        text = self.input_text.get("1.0", tk.END).strip()
        length = self.length_var.get()

        result = generate_summary(text, length)

        if "error" in result:
            messagebox.showerror("Input Error", result["error"])
            return

        # ── Tab 1: Summary ──
        self._set_summary(result["summary"])
        wc = len(result["summary"].split())
        self.summary_count_var.set(f"{wc} words")

        # ── Tab 2: Key Sentences ──
        self._populate_key_sentences(result["key_sentences"])

        # ── Tab 3: Scores ──
        self._populate_scores(
            result["all_sentences"],
            result["sentence_scores"],
            result["selected_indices"]
        )

        # ── Stats Bar ──
        s = result["stats"]
        self.stat_vars["orig_words"].set(str(s["original_words"]))
        self.stat_vars["summ_words"].set(str(s["summary_words"]))
        self.stat_vars["reduction"].set(f"{s['reduction_pct']}%")
        self.stat_vars["keywords"].set(", ".join(s["top_keywords"][:4]))

    def _set_summary(self, text):
        self.summary_text.config(state="normal")
        self.summary_text.delete("1.0", tk.END)
        if text:
            self.summary_text.insert("1.0", text)
        self.summary_text.config(state="disabled")

    def _clear_keys(self):
        for w in self.keys_frame.winfo_children():
            w.destroy()

    def _populate_key_sentences(self, sentences):
        self._clear_keys()
        for i, sent in enumerate(sentences, 1):
            card = tk.Frame(self.keys_frame, bg=COLORS["key_bg"],
                            pady=8, padx=10)
            card.pack(fill="x", pady=4)

            tk.Label(card, text=f"#{i}",
                     bg=COLORS["key_bg"], fg=COLORS["accent2"],
                     font=self.f_header).pack(side="left", padx=(0, 8))
            tk.Label(card, text=sent, wraplength=400,
                     bg=COLORS["key_bg"], fg=COLORS["text"],
                     font=self.f_body, justify="left").pack(side="left", fill="x")

    def _set_scores_text(self, text):
        self.scores_text.config(state="normal")
        self.scores_text.delete("1.0", tk.END)
        if text:
            self.scores_text.insert("1.0", text)
        self.scores_text.config(state="disabled")

    def _populate_scores(self, sentences, scores, selected):
        lines = ["  Score   Sel  Sentence\n" + "─" * 60 + "\n"]
        sorted_by_pos = sorted(scores.keys())
        for i in sorted_by_pos:
            score = scores[i]
            sel = "✓" if i in selected else " "
            preview = sentences[i][:60] + ("…" if len(sentences[i]) > 60 else "")
            lines.append(f"  {score:5.3f}   [{sel}]  {preview}")
        self._set_scores_text("\n".join(lines))


# ─── Entry Point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = NoteSummarizerApp()
    app.mainloop()