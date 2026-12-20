# Script Developer: Gabriel Mihai Sandu
# GitHub Profile: https://github.com/Gabrieliam42

import tkinter as tk
from decimal import Decimal, InvalidOperation
from tkinter import font, ttk

from vram_estimates import BIT_CONFIGS, MODEL_SIZES, iter_vram_estimates

BACKGROUND = "#151619"
SURFACE = "#1c1e22"
HEADER = "#24262b"
BORDER = "#393d45"
TEXT = "#ffffff"
SECONDARY_TEXT = "#c8cad0"
ACCENT = "#344b69"
ACCENT_HOVER = "#425c7e"
ERROR = "#ffb8ad"


def configure_styles(root):
    root.configure(background=BACKGROUND)
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(
        ".",
        background=BACKGROUND,
        foreground=TEXT,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        troughcolor=BACKGROUND,
        font=("Segoe UI", 10),
    )
    style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"))
    style.configure("Note.TLabel", foreground=SECONDARY_TEXT)
    style.configure("Error.TLabel", foreground=ERROR)
    style.configure(
        "TEntry",
        fieldbackground=SURFACE,
        insertcolor=TEXT,
        selectbackground=ACCENT,
        selectforeground=TEXT,
        padding=6,
    )
    style.map("TEntry", bordercolor=[("focus", ACCENT_HOVER)])
    style.configure("TButton", background=ACCENT, padding=(12, 6), focuscolor=TEXT)
    style.map("TButton", background=[("pressed", ACCENT), ("active", ACCENT_HOVER)])
    style.configure(
        "TCheckbutton",
        indicatorbackground=SURFACE,
        indicatorforeground=TEXT,
        focuscolor=TEXT,
    )
    style.map(
        "TCheckbutton",
        background=[("active", HEADER)],
        foreground=[("disabled", SECONDARY_TEXT)],
        indicatorbackground=[("selected", ACCENT), ("!selected", SURFACE)],
    )
    style.configure("Treeview", background=SURFACE, fieldbackground=SURFACE, rowheight=29)
    style.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", TEXT)])
    style.configure(
        "Treeview.Heading",
        background=HEADER,
        font=("Segoe UI", 10, "bold"),
        padding=(8, 7),
    )
    style.map("Treeview.Heading", background=[("active", HEADER)])
    style.configure("TScrollbar", background=HEADER, arrowcolor=TEXT)
    style.map("TScrollbar", background=[("active", BORDER)])


def format_estimate(estimate, memory_budget):
    total = f"{estimate:.2f}"
    if memory_budget is None:
        return total

    vram, ram = memory_budget
    estimated_total = Decimal(str(estimate))
    if estimated_total <= vram:
        return total

    ram_needed = estimated_total - vram
    if ram_needed > ram:
        return "--"

    ram_label = "<0.01" if ram_needed < Decimal("0.01") else f"{ram_needed:.2f}"
    return f"{total} ({vram:g}VRAM+{ram_label}RAM)"


def build_app(root):
    root.title("LLM GPU VRAM Calculator")
    root.geometry("744x632")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)
    configure_styles(root)

    frame = ttk.Frame(root, padding=20)
    frame.grid(sticky="nsew")
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(3, weight=1)
    ttk.Label(frame, text="LLM GPU VRAM Calculator", style="Title.TLabel").grid(
        sticky="w"
    )

    controls = ttk.Frame(frame)
    controls.grid(row=1, column=0, sticky="ew", pady=(16, 8))
    ttk.Label(controls, text="Available GPU VRAM (GiB)").grid(row=0, column=0, sticky="w")
    vram_entry = ttk.Entry(controls, width=12)
    vram_entry.grid(row=1, column=0, sticky="ew", padx=(0, 16), pady=(4, 0))

    ttk.Label(controls, text="Available RAM Offload (GiB)").grid(
        row=0, column=1, sticky="w"
    )
    ram_entry = ttk.Entry(controls, width=12)
    ram_entry.insert(0, "0")
    ram_entry.grid(row=1, column=1, sticky="ew", padx=(0, 16), pady=(4, 0))

    fits_only = tk.BooleanVar(root, value=False)
    memory_budget = None
    preset_range = f"{MODEL_SIZES[0]:g}B to {MODEL_SIZES[-1]:g}B"

    results = ttk.Frame(frame)
    results.grid(row=3, column=0, sticky="nsew")
    results.columnconfigure(0, weight=1)
    results.rowconfigure(0, weight=1)

    estimate_columns = tuple(f"q{bits}" for bits in BIT_CONFIGS)
    columns = ("size", *estimate_columns)
    table = ttk.Treeview(results, columns=columns, show="headings", selectmode="browse")
    cell_font = font.Font(root=root, font=ttk.Style(root).lookup("Treeview", "font"))
    table.heading("size", text="Parameters", anchor="w")
    table.column("size", anchor="w", minwidth=108, width=120, stretch=False)
    for bits, column in zip(BIT_CONFIGS, estimate_columns, strict=True):
        table.heading(column, text=f"{bits}-bit (GiB)", anchor="e")
        table.column(column, anchor="e", minwidth=136, width=160)
    table.tag_configure("alternate", background=HEADER)
    table.grid(row=0, column=0, sticky="nsew")

    vertical_scroll = ttk.Scrollbar(results, orient="vertical", command=table.yview)
    vertical_scroll.grid(row=0, column=1, sticky="ns")
    horizontal_scroll = ttk.Scrollbar(results, orient="horizontal", command=table.xview)
    horizontal_scroll.grid(row=1, column=0, sticky="ew")
    table.configure(yscrollcommand=vertical_scroll.set, xscrollcommand=horizontal_scroll.set)

    status = ttk.Label(frame)
    status.grid(row=4, column=0, sticky="w", pady=(8, 0))

    ttk.Label(
        frame,
        text="Estimates include 15% overhead. Parentheses show your VRAM plus the RAM needed. "
        "-- exceeds the combined budget. Actual usage depends on the backend, "
        "quantization, and context.",
        style="Note.TLabel",
        wraplength=560,
    ).grid(row=5, column=0, sticky="w", pady=(4, 0))

    def show_results(keep_position=False):
        scroll_position = table.yview()[0] if keep_position else 0
        table.delete(*table.get_children())
        filter_fits = memory_budget is not None and fits_only.get()
        shown = 0
        minimum_width = 136
        for size, estimates in iter_vram_estimates():
            values = tuple(
                format_estimate(estimate, memory_budget)
                for estimate in estimates
            )
            if filter_fits and all(value == "--" for value in values):
                continue
            minimum_width = max(
                minimum_width, max(cell_font.measure(value) for value in values) + 12
            )
            tag = "alternate" if shown % 2 else ""
            table.insert("", "end", values=(size, *values), tags=(tag,) if tag else ())
            shown += 1

        for column in estimate_columns:
            table.column(column, minwidth=minimum_width, width=max(160, minimum_width))
        table.yview_moveto(scroll_position)
        if memory_budget is None:
            message = f"Showing {shown} sizes from {preset_range}."
        else:
            vram, ram = memory_budget
            if filter_fits:
                summary = f"{shown} sizes fit" if shown else "No sizes fit"
            else:
                summary = f"Showing {shown} sizes from {preset_range}"
            message = f"{summary} with {vram:g} GiB VRAM + {ram:g} GiB RAM."
        status.configure(text=message, style="Note.TLabel")

    def check_models(event=None):
        nonlocal memory_budget
        capacities = []
        for entry, label, default in (
            (vram_entry, "GPU VRAM", ""),
            (ram_entry, "RAM offload", "0"),
        ):
            try:
                capacity = Decimal(entry.get().strip() or default)
                if not capacity.is_finite() or capacity < 0:
                    raise InvalidOperation
            except InvalidOperation:
                status.configure(
                    text=f"Enter a finite, non-negative {label} amount in GiB.",
                    style="Error.TLabel",
                )
                entry.focus_set()
                return
            capacities.append(capacity)

        memory_budget = tuple(capacities)
        fits_toggle.state(["!disabled"])
        show_results(keep_position=not fits_only.get())

    ttk.Button(controls, text="Check Models", command=check_models).grid(
        row=1, column=2, sticky="w", pady=(4, 0)
    )
    fits_toggle = ttk.Checkbutton(
        frame, text="Hide sizes with no fits", variable=fits_only, command=show_results
    )
    fits_toggle.state(["disabled"])
    fits_toggle.grid(row=2, column=0, sticky="w", pady=(0, 10))

    root.update_idletasks()
    root.minsize(max(630, controls.winfo_reqwidth() + 40), 400)
    root.bind("<Return>", check_models)
    vram_entry.focus_set()
    show_results()


if __name__ == "__main__":
    root = tk.Tk()
    build_app(root)
    root.mainloop()
