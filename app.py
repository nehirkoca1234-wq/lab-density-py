import math
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont

# Renk paleti
BG_HEADER = "#111b27"
BG_PAGE = "#f3f5f7"
BG_PANEL = "#ffffff"
BG_CANVAS = "#f7f9fb"
TEXT = "#1c2630"
MUTED = "#5b6876"
LINE = "#d5dbe2"
ACCENT = "#2f6fa3"
ACCENT_DARK = "#285d89"

# Şekil başına girdi alanları: (anahtar, etiket, varsayılan değer)
SHAPES = {
    "Prizma": [
        ("m", "Kütle m (g)", "45.50"),
        ("dm", "Terazi hassasiyeti ±Δm (g)", "0.01"),
        ("a", "Kenar a (cm)", "3.00"),
        ("b", "Kenar b (cm)", "4.00"),
        ("c", "Kenar c (cm)", "5.00"),
        ("dl", "Kumpas hassasiyeti ±Δl (cm)", "0.005"),
    ],
    "Silindir": [
        ("m", "Kütle m (g)", "62.25"),
        ("dm", "Terazi hassasiyeti ±Δm (g)", "0.01"),
        ("r", "Yarıçap r (cm)", "2.00"),
        ("h", "Yükseklik h (cm)", "6.00"),
        ("dl", "Kumpas hassasiyeti ±Δl (cm)", "0.005"),
    ],
}

POSITIVE_KEYS = {"m", "a", "b", "c", "r", "h"}   # sıfırdan büyük olmalı
ERROR_KEYS = {"dm", "dl"}                         # sıfır veya büyük olmalı


def pick_font(root, candidates, fallback):
    available = set(tkfont.families(root))
    for name in candidates:
        if name in available:
            return name
    return fallback


class FizikLabApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Fizik 1 Lab - Geometrik Modelleme ve Hata Analizi")
        self.root.geometry("980x620")
        self.root.minsize(820, 540)
        self.root.config(bg=BG_PAGE)

        self.sans = pick_font(root, ("IBM Plex Sans", "Segoe UI", "Helvetica Neue", "Helvetica", "Arial"), "Helvetica")
        self.mono = pick_font(root, ("IBM Plex Mono", "Consolas", "Menlo", "Courier New"), "Courier")

        self.shape_var = tk.StringVar(value="Prizma")
        self.entries = {}
        self.result_vars = {}
        self.geometry = None          # (şekil, ölçüler) - son geçerli hesaplama
        self.angle_x = 0.5
        self.angle_y = 0.6
        self.last_x = 0
        self.last_y = 0

        self.configure_styles()
        self.build_layout()
        self.build_inputs()
        self.calculate()

    # ---------- Arayüz ----------
    def configure_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background=BG_PANEL)
        style.configure("TLabel", background=BG_PANEL, foreground=TEXT, font=(self.sans, 10))
        style.configure("Section.TLabel", font=(self.sans, 10, "bold"))
        style.configure("Value.TLabel", font=(self.mono, 10))
        style.configure("Report.TLabel", font=(self.mono, 11, "bold"), foreground=ACCENT)
        style.configure("TRadiobutton", background=BG_PANEL, foreground=TEXT, font=(self.sans, 10))
        style.map("TRadiobutton", background=[("active", BG_PANEL)])
        style.configure("TEntry", fieldbackground="#ffffff", padding=4)
        style.configure("Accent.TButton", background=ACCENT, foreground="#ffffff",
                        font=(self.sans, 10, "bold"), padding=(12, 7), borderwidth=0)
        style.map("Accent.TButton", background=[("active", ACCENT_DARK)])
        style.configure("TSeparator", background=LINE)

    def build_layout(self):
        header = tk.Frame(self.root, bg=BG_HEADER)
        header.pack(fill=tk.X)
        tk.Label(header, text="Fizik 1 Lab: Geometrik Modelleme ve Hata Analizi",
                 font=(self.sans, 13, "bold"), bg=BG_HEADER, fg="#ffffff",
                 padx=22, pady=12).pack(anchor="w")

        body = tk.Frame(self.root, bg=BG_PAGE)
        body.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(body, padding=(20, 16), width=350)
        left.pack(side=tk.LEFT, fill=tk.Y)
        left.pack_propagate(False)

        tk.Frame(body, width=1, bg=LINE).pack(side=tk.LEFT, fill=tk.Y)

        right = tk.Frame(body, bg=BG_CANVAS)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Şekil seçimi
        ttk.Label(left, text="Şekil", style="Section.TLabel").pack(anchor="w")
        ttk.Separator(left).pack(fill=tk.X, pady=(4, 8))
        shape_row = ttk.Frame(left)
        shape_row.pack(anchor="w")
        ttk.Radiobutton(shape_row, text="Dikdörtgen prizma", variable=self.shape_var,
                        value="Prizma", command=self.on_shape_change).pack(side=tk.LEFT, padx=(0, 16))
        ttk.Radiobutton(shape_row, text="Silindir", variable=self.shape_var,
                        value="Silindir", command=self.on_shape_change).pack(side=tk.LEFT)

        # Ölçümler
        ttk.Label(left, text="Ölçümler", style="Section.TLabel").pack(anchor="w", pady=(18, 0))
        ttk.Separator(left).pack(fill=tk.X, pady=(4, 8))
        self.inputs_frame = ttk.Frame(left)
        self.inputs_frame.pack(fill=tk.X)
        self.inputs_frame.columnconfigure(0, weight=1)

        ttk.Button(left, text="Hesapla", style="Accent.TButton",
                   command=self.calculate).pack(anchor="w", pady=(14, 0))

        # Sonuçlar
        ttk.Label(left, text="Sonuçlar", style="Section.TLabel").pack(anchor="w", pady=(20, 0))
        ttk.Separator(left).pack(fill=tk.X, pady=(4, 8))
        results = ttk.Frame(left)
        results.pack(fill=tk.X)
        results.columnconfigure(0, weight=1)
        rows = [
            ("V", "Hacim V (cm³)"),
            ("dV", "Hacim hatası ΔV (cm³)"),
            ("rho", "Yoğunluk ρ (g/cm³)"),
            ("rel", "Bağıl hata"),
            ("abs", "Mutlak hata Δρ (g/cm³)"),
        ]
        for i, (key, text) in enumerate(rows):
            var = tk.StringVar(value="-")
            self.result_vars[key] = var
            ttk.Label(results, text=text).grid(row=i, column=0, sticky="w", pady=3)
            ttk.Label(results, textvariable=var, style="Value.TLabel").grid(row=i, column=1, sticky="e", pady=3)
        self.report_var = tk.StringVar(value="")
        ttk.Label(left, textvariable=self.report_var, style="Report.TLabel").pack(anchor="w", pady=(12, 0))

        # 3D çizim alanı
        self.canvas = tk.Canvas(right, bg=BG_CANVAS, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda e: self.redraw())
        self.canvas.bind("<Button-1>", self.on_mouse_press)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.root.bind("<Return>", lambda e: self.calculate())

    def build_inputs(self):
        for widget in self.inputs_frame.winfo_children():
            widget.destroy()
        self.entries.clear()
        for i, (key, label, default) in enumerate(SHAPES[self.shape_var.get()]):
            ttk.Label(self.inputs_frame, text=label).grid(row=i, column=0, sticky="w", pady=4)
            entry = ttk.Entry(self.inputs_frame, width=10, font=(self.mono, 10), justify="right")
            entry.insert(0, default)
            entry.grid(row=i, column=1, sticky="e", pady=4, padx=(8, 0))
            self.entries[key] = entry

    def on_shape_change(self):
        self.build_inputs()
        self.calculate()

    # ---------- Hesaplama ----------
    def read_values(self):
        values = {}
        for key, entry in self.entries.items():
            text = entry.get().strip().replace(",", ".")
            try:
                values[key] = float(text)
            except ValueError:
                raise ValueError("Tüm alanlara geçerli sayısal değerler girin.")
            if key in POSITIVE_KEYS and values[key] <= 0:
                raise ValueError("Kütle ve boyut değerleri sıfırdan büyük olmalıdır.")
            if key in ERROR_KEYS and values[key] < 0:
                raise ValueError("Hassasiyet değerleri negatif olamaz.")
        return values

    def calculate(self):
        try:
            v = self.read_values()
        except ValueError as err:
            messagebox.showerror("Hata", str(err))
            return

        m, dm, dl = v["m"], v["dm"], v["dl"]
        if self.shape_var.get() == "Prizma":
            a, b, c = v["a"], v["b"], v["c"]
            volume = a * b * c
            rel_v = math.sqrt((dl / a) ** 2 + (dl / b) ** 2 + (dl / c) ** 2)
            self.geometry = ("Prizma", (a, b, c))
        else:
            r, h = v["r"], v["h"]
            volume = math.pi * r ** 2 * h
            rel_v = math.sqrt((2 * dl / r) ** 2 + (dl / h) ** 2)
            self.geometry = ("Silindir", (r, h))

        rho = m / volume
        rel_rho = math.sqrt((dm / m) ** 2 + rel_v ** 2)
        delta_rho = rho * rel_rho

        self.result_vars["V"].set(f"{volume:.4f}")
        self.result_vars["dV"].set(f"± {volume * rel_v:.4f}")
        self.result_vars["rho"].set(f"{rho:.4f}")
        self.result_vars["rel"].set(f"% {rel_rho * 100:.4f}")
        self.result_vars["abs"].set(f"± {delta_rho:.4f}")
        self.report_var.set(f"ρ = ({rho:.3f} ± {delta_rho:.3f}) g/cm³")
        self.redraw()

    # ---------- 3B çizim ----------
    def on_mouse_press(self, event):
        self.last_x, self.last_y = event.x, event.y

    def on_mouse_drag(self, event):
        self.angle_y += (event.x - self.last_x) * 0.01
        self.angle_x += (event.y - self.last_y) * 0.01
        self.last_x, self.last_y = event.x, event.y
        self.redraw()

    def project(self, x, y, z, scale, cx, cy):
        # Y ekseni etrafında dönme
        x1 = x * math.cos(self.angle_y) - z * math.sin(self.angle_y)
        z1 = x * math.sin(self.angle_y) + z * math.cos(self.angle_y)
        # X ekseni etrafında dönme
        y2 = y * math.cos(self.angle_x) - z1 * math.sin(self.angle_x)
        return cx + x1 * scale, cy - y2 * scale

    def redraw(self):
        canvas = self.canvas
        canvas.delete("all")
        if not self.geometry:
            return

        width = max(canvas.winfo_width(), 100)
        height = max(canvas.winfo_height(), 100)
        cx, cy = width / 2, height / 2
        kind, dims = self.geometry

        if kind == "Prizma":
            a, b, c = dims
            hx, hy, hz = a / 2, c / 2, b / 2
            radius = math.sqrt(hx ** 2 + hy ** 2 + hz ** 2)
            scale = 0.38 * min(width, height) / radius

            vertices = [
                (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
                (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz),
            ]
            edges = [
                (0, 1), (1, 2), (2, 3), (3, 0),
                (4, 5), (5, 6), (6, 7), (7, 4),
                (0, 4), (1, 5), (2, 6), (3, 7),
            ]
            points = [self.project(x, y, z, scale, cx, cy) for x, y, z in vertices]
            for i, j in edges:
                canvas.create_line(*points[i], *points[j], fill=ACCENT, width=2)
            for px, py in points:
                canvas.create_oval(px - 3, py - 3, px + 3, py + 3, fill=TEXT, outline="")
        else:
            r, h = dims
            half_h = h / 2
            radius = math.hypot(r, half_h)
            scale = 0.38 * min(width, height) / radius

            steps = 32
            top, bottom = [], []
            for i in range(steps):
                theta = 2 * math.pi * i / steps
                x, z = r * math.cos(theta), r * math.sin(theta)
                top.append(self.project(x, half_h, z, scale, cx, cy))
                bottom.append(self.project(x, -half_h, z, scale, cx, cy))
            for i in range(steps):
                j = (i + 1) % steps
                canvas.create_line(*top[i], *top[j], fill=ACCENT, width=2)
                canvas.create_line(*bottom[i], *bottom[j], fill=ACCENT, width=2)
            for i in range(0, steps, 4):
                canvas.create_line(*top[i], *bottom[i], fill=ACCENT, width=1)


if __name__ == "__main__":
    root = tk.Tk()
    FizikLabApp(root)
    root.mainloop()
