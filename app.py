"""tipsy - tip calculator and bill splitter."""
import json
import os
import tkinter as tk
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from tkinter import ttk

NAME = "tipsy"
PRESETS = (10, 15, 18, 20, 25)


def config_dir():
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def money(x):
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def to_dec(text, allow_blank=False):
    t = text.strip().replace(",", "").replace("$", "")
    if not t:
        if allow_blank:
            return Decimal(0)
        raise ValueError("blank")
    try:
        v = Decimal(t)
    except InvalidOperation:
        raise ValueError("not a number")
    if not v.is_finite() or v < 0:
        raise ValueError("negative or invalid")
    return v


def calculate(bill, tip_pct, people, round_up=False):
    """Return dict with tip, total, per_person and the shares list (which sums to total)."""
    tip = money(bill * tip_pct / 100)
    total = bill + tip
    if round_up:
        total = total.to_integral_value(rounding="ROUND_CEILING")
        tip = total - bill
    total = money(total)
    base = money(total / people)
    # make shares add up exactly: give leftover cents to the first people
    shares = [base] * people
    diff = total - base * people
    cent = Decimal("0.01") if diff > 0 else Decimal("-0.01")
    i = 0
    while diff != 0 and i < people * 2:
        shares[i % people] += cent
        diff -= cent
        i += 1
    return {"tip": money(tip), "total": total, "per_person": base, "shares": shares}


class TipsyApp:
    def __init__(self, root):
        self.root = root
        self.path = os.path.join(config_dir(), "settings.json")
        st = self.load()
        root.title("tipsy")
        root.minsize(420, 440)
        self.bill = tk.StringVar(value="")
        self.tip = tk.StringVar(value=str(st.get("tip", "18")))
        self.people = tk.StringVar(value=str(st.get("people", "1")))
        self.round_up = tk.BooleanVar(value=st.get("round_up", False))
        self.out = {k: tk.StringVar(value="-") for k in ("tip", "total", "each")}
        self.msg = tk.StringVar(value="Enter the bill amount.")
        self.build()
        self.bind_keys()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                d = json.load(f)
            return d if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def save(self):
        d = {"tip": self.tip.get(), "people": self.people.get(), "round_up": self.round_up.get()}
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(d, f)
        except OSError:
            pass

    def build(self):
        main = ttk.Frame(self.root, padding=14)
        main.pack(fill="both", expand=True)
        form = ttk.Frame(main)
        form.pack(fill="x")
        ttk.Label(form, text="Bill").grid(row=0, column=0, sticky="w", pady=3)
        self.bill_entry = ttk.Entry(form, textvariable=self.bill, width=14)
        self.bill_entry.grid(row=0, column=1, sticky="w", padx=8)
        ttk.Label(form, text="Tip %").grid(row=1, column=0, sticky="w", pady=3)
        ttk.Entry(form, textvariable=self.tip, width=14).grid(row=1, column=1, sticky="w", padx=8)
        ttk.Label(form, text="People").grid(row=2, column=0, sticky="w", pady=3)
        ttk.Spinbox(form, from_=1, to=99, textvariable=self.people, width=12,
                    command=self.update).grid(row=2, column=1, sticky="w", padx=8)
        presets = ttk.Frame(main)
        presets.pack(fill="x", pady=6)
        for p in PRESETS:
            ttk.Button(presets, text="%d%%" % p, width=5, command=lambda p=p: self.set_tip(p)).pack(side="left", padx=2)
        ttk.Checkbutton(main, text="Round total up to a whole amount", variable=self.round_up,
                        command=self.update).pack(anchor="w")
        res = ttk.LabelFrame(main, text="Result", padding=10)
        res.pack(fill="x", pady=10)
        for r, (label, key) in enumerate((("Tip", "tip"), ("Total", "total"), ("Each", "each"))):
            ttk.Label(res, text=label).grid(row=r, column=0, sticky="w")
            ttk.Label(res, textvariable=self.out[key], font=("TkDefaultFont", 16, "bold")).grid(
                row=r, column=1, sticky="e", padx=20)
        res.columnconfigure(1, weight=1)
        self.shares_lbl = ttk.Label(main, text="", wraplength=380, foreground="#555")
        self.shares_lbl.pack(anchor="w")
        ttk.Label(main, textvariable=self.msg, foreground="#a33").pack(anchor="w", pady=6)
        ttk.Button(main, text="Copy summary", command=self.copy).pack(anchor="w")
        for v in (self.bill, self.tip, self.people):
            v.trace_add("write", lambda *a: self.update())

    def bind_keys(self):
        r = self.root
        r.bind("<Control-b>", lambda e: (self.bill_entry.focus_set(), self.bill_entry.select_range(0, "end")))
        r.bind("<Control-r>", lambda e: self.round_up.set(not self.round_up.get()) or self.update())
        r.bind("<Control-plus>", lambda e: self.bump(1))
        r.bind("<Control-equal>", lambda e: self.bump(1))
        r.bind("<Control-minus>", lambda e: self.bump(-1))
        r.bind("<Control-Shift-C>", lambda e: self.copy())
        r.bind("<Control-q>", lambda e: self.close())
        for i, p in enumerate(PRESETS, start=1):
            r.bind("<Alt-Key-%d>" % i, lambda e, p=p: self.set_tip(p))

    def set_tip(self, p):
        self.tip.set(str(p))

    def bump(self, step):
        try:
            n = int(self.people.get())
        except ValueError:
            n = 1
        self.people.set(str(max(1, min(99, n + step))))

    def result(self):
        bill = to_dec(self.bill.get())
        tip = to_dec(self.tip.get(), allow_blank=True)
        n = self.people.get().strip()
        if not n.isdigit() or not 1 <= int(n) <= 99:
            raise ValueError("people")
        return bill, tip, int(n)

    def update(self):
        try:
            bill, tip, n = self.result()
        except ValueError as exc:
            for v in self.out.values():
                v.set("-")
            self.shares_lbl.config(text="")
            self.last = None
            if not self.bill.get().strip():
                self.msg.set("Enter the bill amount.")
            elif str(exc) == "people":
                self.msg.set("People must be a whole number from 1 to 99.")
            else:
                self.msg.set("Bill and tip must be positive numbers.")
            return
        self.msg.set("")
        c = calculate(bill, tip, n, self.round_up.get())
        self.last = (bill, tip, n, c)
        self.out["tip"].set("%s" % c["tip"])
        self.out["total"].set("%s" % c["total"])
        self.out["each"].set("%s" % c["per_person"])
        if len(set(c["shares"])) > 1:
            self.shares_lbl.config(text="Shares differ by a cent: " + ", ".join(str(s) for s in c["shares"]))
        else:
            self.shares_lbl.config(text="")
        self.save()

    def copy(self):
        last = getattr(self, "last", None)
        if not last:
            self.msg.set("Nothing to copy yet.")
            return
        bill, tip, n, c = last
        text = "Bill %s, tip %s%% (%s), total %s, %d people: %s each" % (
            money(bill), tip, c["tip"], c["total"], n, c["per_person"])
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.msg.set("")

    def close(self):
        self.save()
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    TipsyApp(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
