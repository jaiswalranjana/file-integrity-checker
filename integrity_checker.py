import hashlib
import json
import os
import tkinter as tk
from tkinter import filedialog, scrolledtext

BASELINE_NAME = "baseline.json"


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(4096), b""):
            h.update(block)
    return h.hexdigest()


def hash_folder(folder):
    result = {}
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if os.path.isfile(path) and name != BASELINE_NAME:
            result[name] = sha256_of(path)
    return result


def save_baseline(folder):
    hashes = hash_folder(folder)
    with open(os.path.join(folder, BASELINE_NAME), "w") as f:
        json.dump(hashes, f, indent=2)
    return hashes


def compare(folder):
    with open(os.path.join(folder, BASELINE_NAME)) as f:
        old = json.load(f)
    new = hash_folder(folder)
    report = []
    for name, h in old.items():
        if name not in new:
            report.append((name, "MISSING"))
        elif new[name] == h:
            report.append((name, "UNCHANGED"))
        else:
            report.append((name, "MODIFIED"))
    for name in new:
        if name not in old:
            report.append((name, "NEW FILE"))
    return report


class App:
    def __init__(self, root):
        self.root = root
        self.folder = ""
        root.title("File Integrity Checker (SHA-256)")
        root.geometry("720x450")

        top = tk.Frame(root)
        top.pack(fill="x", padx=10, pady=10)
        tk.Button(top, text="Select Folder", command=self.choose).pack(side="left")
        tk.Button(top, text="Save Baseline", command=self.baseline).pack(side="left", padx=8)
        tk.Button(top, text="Check Changes", command=self.check).pack(side="left")
        self.label = tk.Label(top, text="No folder selected")
        self.label.pack(side="left", padx=12)

        self.out = scrolledtext.ScrolledText(root, font=("Consolas", 10))
        self.out.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def show(self, text):
        self.out.delete("1.0", tk.END)
        self.out.insert(tk.END, text)

    def choose(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder = folder
            self.label.config(text=folder)

    def baseline(self):
        if not self.folder:
            self.show("Please select a folder first.")
            return
        hashes = save_baseline(self.folder)
        lines = ["Baseline saved:\n"]
        for name, h in hashes.items():
            lines.append(f"{name}\n  {h}\n")
        self.show("\n".join(lines))

    def check(self):
        if not self.folder:
            self.show("Please select a folder first.")
            return
        if not os.path.exists(os.path.join(self.folder, BASELINE_NAME)):
            self.show("No baseline found. Click 'Save Baseline' first.")
            return
        lines = ["Comparison with baseline:\n"]
        for name, status in compare(self.folder):
            lines.append(f"{name:20} : {status}")
        self.show("\n".join(lines))


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
