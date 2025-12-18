"""
Simple Tkinter GUI to drive the hybrid research workflow.

- Prompts for email, password (masked), topics (one per line as "query|count"), options, and an output folder.
- Runs `run_hybrid_research` in a background thread so the UI stays responsive.
- Shows basic logs in a text widget.

This is intentionally small and dependency-free (uses builtin tkinter).
"""

import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import queue
import os
from .newFScrape import run_hybrid_research


class HybridResearchGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hybrid Research Runner")
        self.geometry("700x520")

        self._create_widgets()
        self.log_queue = queue.Queue()
        self.after(200, self._poll_log_queue)

    def _create_widgets(self):
        frm = ttk.Frame(self, padding=10)
        frm.pack(fill=tk.BOTH, expand=True)

        # Credentials
        cred_frame = ttk.LabelFrame(frm, text="Credentials")
        cred_frame.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(cred_frame, text="Email:").grid(row=0, column=0, sticky=tk.W)
        self.email_var = tk.StringVar()
        ttk.Entry(cred_frame, textvariable=self.email_var, width=50).grid(row=0, column=1, sticky=tk.W)

        ttk.Label(cred_frame, text="Password:").grid(row=1, column=0, sticky=tk.W)
        self.password_var = tk.StringVar()
        ttk.Entry(cred_frame, textvariable=self.password_var, show="*", width=50).grid(row=1, column=1, sticky=tk.W)

        # Topics
        topics_frame = ttk.LabelFrame(frm, text="Topics (one per line: query|count)")
        topics_frame.pack(fill=tk.BOTH, padx=5, pady=5, expand=True)
        self.topics_text = tk.Text(topics_frame, height=6)
        self.topics_text.insert(tk.END, "black swan events financial|40\nsystemic crisis banking|40")
        self.topics_text.pack(fill=tk.BOTH, expand=True)

        # Options
        opts = ttk.Frame(frm)
        opts.pack(fill=tk.X, padx=5, pady=5)
        self.headless_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(opts, text="Headless mode", variable=self.headless_var).pack(side=tk.LEFT)
        self.use_profile_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(opts, text="Use browser profile", variable=self.use_profile_var).pack(side=tk.LEFT)

        ttk.Label(opts, text="Output dir:").pack(side=tk.LEFT, padx=(10, 0))
        self.output_var = tk.StringVar(value=os.path.abspath('hybrid_research_output'))
        ttk.Entry(opts, textvariable=self.output_var, width=30).pack(side=tk.LEFT)
        ttk.Button(opts, text="Browse", command=self._browse_output).pack(side=tk.LEFT, padx=4)

        # Buttons
        btns = ttk.Frame(frm)
        btns.pack(fill=tk.X, padx=5, pady=5)
        self.run_btn = ttk.Button(btns, text="Run", command=self._on_run)
        self.run_btn.pack(side=tk.LEFT)
        ttk.Button(btns, text="Quit", command=self.destroy).pack(side=tk.LEFT, padx=4)

        # Log box
        log_frame = ttk.LabelFrame(frm, text="Logs")
        log_frame.pack(fill=tk.BOTH, padx=5, pady=5, expand=True)
        self.log_text = tk.Text(log_frame, height=12)
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def _browse_output(self):
        d = filedialog.askdirectory(initialdir=self.output_var.get() or '.')
        if d:
            self.output_var.set(d)

    def _on_run(self):
        email = self.email_var.get().strip()
        password = self.password_var.get().strip()
        topics_raw = self.topics_text.get('1.0', tk.END).strip()
        topics = []
        for line in topics_raw.splitlines():
            if '|' in line:
                q, n = line.split('|', 1)
                try:
                    topics.append((q.strip(), int(n.strip())))
                except Exception:
                    pass
            elif line.strip():
                topics.append((line.strip(), 40))

        params = {
            'email': email or None,
            'password': password or None,
            'topics': topics or None,
            'headless': self.headless_var.get(),
            'use_profile': self.use_profile_var.get(),
            'output_dir': self.output_var.get(),
            'link_check': False,
            'interactive': False
        }

        self.run_btn.config(state=tk.DISABLED)
        self.log_text.insert(tk.END, "Starting run...\n")

        t = threading.Thread(target=self._worker, args=(params,), daemon=True)
        t.start()

    def _worker(self, params):
        try:
            result = run_hybrid_research(**params)
            self.log_queue.put("Run finished. Collected articles: {}\n".format(len(result.get('all_articles', []))))
            self.log_queue.put("Stat report saved.\n")
        except Exception as e:
            self.log_queue.put(f"Error: {e}\n")
        finally:
            self.log_queue.put("__DONE__")

    def _poll_log_queue(self):
        try:
            while True:
                msg = self.log_queue.get_nowait()
                if msg == "__DONE__":
                    self.run_btn.config(state=tk.NORMAL)
                else:
                    self.log_text.insert(tk.END, msg)
                    self.log_text.see(tk.END)
        except queue.Empty:
            pass
        finally:
            self.after(200, self._poll_log_queue)


def main():
    app = HybridResearchGUI()
    app.mainloop()


if __name__ == '__main__':
    main()