import tkinter as tk
from tkinter import font as tkfont
import math
import re

# ==========================================
# کلاس دکمه سفارشی با گوشه‌های گرد (بدون کتابخانه خارجی)
# ==========================================
class RoundedButton(tk.Canvas):
    def __init__(self, master, text, radius=25, btn_bg="#1e1e1e", btn_fg="white", 
                 hover_bg="#333333", click_bg="#555555", bg_color="#0a0a0a", 
                 font=("Arial", 14, "bold"), command=None, args, *kwargs):
        super().__init__(master, background=bg_color, borderwidth=0, highlightthickness=0, args, kwargs)
        self.text = text
        self.radius = radius
        self.btn_bg = btn_bg
        self.btn_fg = btn_fg
        self.hover_bg = hover_bg
        self.click_bg = click_bg
        self.font = font
        self.command = command

        self.is_hovered = False

        # اتصال رویدادها
        self.bind("<Configure>", self.draw_button)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<ButtonPress-1>", self.on_press)
        self.bind("<ButtonRelease-1>", self.on_release)

    def draw_button(self, event=None, color=None):
        self.delete("all")
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 10 or h < 10: return

        # محدود کردن شعاع گردی به حداکثر ۶۰ درصد (نصف عرض/ارتفاع)
        r = min(self.radius, w/2, h/2) 

        points = [
            r, 0,  w-r, 0,  w, 0,  w, r,
            w, h-r,  w, h,  w-r, h,  r, h,
            0, h,  0, h-r,  0, r,  0, 0,  r, 0
        ]

        if color is None:
            color = self.hover_bg if self.is_hovered else self.btn_bg

        self.create_polygon(points, fill=color, smooth=True, tags="btn")
        self.create_text(w/2, h/2, text=self.text, fill=self.btn_fg, font=self.font, tags="text")

    def on_enter(self, e):
        self.is_hovered = True
        self.draw_button()

    def on_leave(self, e):
        self.is_hovered = False
        self.draw_button()

    def on_press(self, e):
        self.draw_button(color=self.click_bg)

    def on_release(self, e):
        self.draw_button()
        if self.command:
            self.command()

# ==========================================
# کلاس اصلی ماشین‌حساب
# ==========================================
class SayeCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("SAYE Calculator")
        self.root.geometry("400x700")
        self.root.resizable(False, False)
        self.is_fullscreen = False

        # تنظیمات رنگ
        self.bg_color = "#0a0a0a"
        self.display_color = "#121212"
        self.text_color = "#ffffff"
        self.operator_color = "#2ecc71"
        self.equal_color = "#2d8cff"
        self.result_color = "#ffd84d"
        self.button_bg = "#1e1e1e"
        self.button_hover = "#333333"
        self.border_color = "#2a2a2a"

        self.root.configure(bg=self.bg_color)

        self.expression = ""
        self.expression_var = tk.StringVar()
        self.result_var = tk.StringVar()

        self._build_ui()
        self._bind_keys()

    def _bind_keys(self):
        self.root.bind("<Return>", lambda e: self.calculate())
        self.root.bind("<BackSpace>", lambda e: self.backspace())
        self.root.bind("<Delete>", lambda e: self.clear())
        self.root.bind("<F11>", self.toggle_fullscreen)

        for char in "0123456789+-/.()":
            self.root.bind(char, lambda e, c=char: self.on_click(c))

    def toggle_fullscreen(self, event=None):
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)

    def _build_ui(self):
        # بخش نمایشگر
        self.display_frame = tk.Frame(self.root, bg=self.display_color, height=150, 
                                      highlightbackground=self.border_color, highlightthickness=1)
        self.display_frame.pack(fill="x", padx=10, pady=(10, 0))
        self.displ

ay_frame.pack_propagate(False)

        self.exp_label = tk.Label(self.display_frame, textvariable=self.

expression_var, 
                                  bg=self.display_color, fg=self.text_color, 
                                  font=("Arial", 18), anchor="se", justify="right")
        self.exp_label.pack(fill="both", expand=True, padx=10, pady=(10, 0))

        self.res_label = tk.Label(self.display_frame, textvariable=self.result_var, 
                                  bg=self.display_color, fg=self.result_color, 
                                  font=("Arial", 28, "bold"), anchor="se", justify="right")
        self.res_label.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # بخش دکمه‌ها
        self.grid_frame = tk.Frame(self.root, bg=self.bg_color)
        self.grid_frame.pack(fill="both", expand=True, padx=10, pady=10)

        buttons = [
            ["C", "⌫", "(", ")", "÷"],
            ["sin", "cos", "7", "8", "9"],
            ["tan", "cot", "4", "5", "6"],
            ["log", "ln", "1", "2", "3"],
            ["sqrt", "^", "0", ".", "×"],
            ["π", "e", "AC", "-", "="]
        ]

        scientific_funcs = ["sin", "cos", "tan", "cot", "log", "ln", "sqrt", "^", "π", "e"]
        operators = ["÷", "×", "-", "+", "=", "C", "AC", "⌫"]

        for r, row in enumerate(buttons):
            self.grid_frame.rowconfigure(r, weight=1)
            for c, txt in enumerate(row):
                self.grid_frame.columnconfigure(c, weight=1)

                # تعیین رنگ پس‌زمینه دکمه
                btn_bg = self.equal_color if txt == "=" else self.button_bg

                # تعیین رنگ متن دکمه
                if txt in operators:
                    fg = self.operator_color
                elif txt in scientific_funcs:
                    fg = "#63ace5"
                else:
                    fg = self.text_color

                # استفاده از دکمه سفارشی جایگزین tk.Button
                btn = RoundedButton(
                    self.grid_frame,
                    text=txt,
                    radius=22,  # تنظیم انحنای گوشه‌ها
                    btn_bg=btn_bg,
                    btn_fg=fg,
                    hover_bg=self.button_hover,
                    click_bg="#555555",
                    bg_color=self.bg_color,
                    font=("Arial", 14, "bold"),
                    command=lambda t=txt: self.on_click(t)
                )

                # حفظ چیدمان گرید و موازی بودن
                btn.grid(row=r, column=c, sticky="nsew", padx=3, pady=3)

    def on_click(self, char):
        if char in ("C", "AC"):
            self.clear()
        elif char == "⌫":
            self.backspace()
        elif char == "=":
            self.calculate()
        elif char == "sqrt":
            self.append("sqrt(")
        elif char in ("sin", "cos", "tan", "cot", "log", "ln"):
            self.append(f"{char}(")
        elif char == "×":
            self.append("*")
        elif char == "÷":
            self.append("/")
        else:
            self.append(char)

    def append(self, char):
        if self.result_var.get() and char.isdigit():
            self.clear()
        self.expression += str(char)
        self.update_display()

    def update_display(self):
        display_text = self.expression.replace("*", "×").replace("/", "÷")
        self.expression_var.set(display_text)

    def clear(self):
        self.expression = ""
        self.expression_var.set("")
        self.result_var.set("")

    def backspace(self):
        self.expression = self.expression[:-1]
        self.update_display()

    def calculate(self):
        try:
            expr = self.expression
            # جایگزینی توابع برای محاسبه
            expr = expr.replace("^", "**")
            expr = expr.replace("π", "math.pi").replace("e", "math.e")
            expr = expr.replace("sin(", "math.sin(math.radians(")
            expr = expr.replace("cos(", "math.cos(math.radians(")
            expr = expr.replace("tan(", "math.tan(math.radians(")
            expr = expr.replace("cot(",

"(1/math.tan(math.radians(")
            expr = expr.replace("log(", "math.log10(")
            expr = expr.replace("ln(", "math.log(")

expr = expr.replace("sqrt(", "math.sqrt(")

            # بستن خودکار پرانتزها
            open_p = expr.count("(")
            close_p = expr.count(")")
            expr += ")" * (open_p - close_p)

            # محاسبه ایمن با استفاده از ماژول math
            result = eval(expr, {"__builtins__": {}}, {"math": math})

            # فرمت‌بندی خروجی
            if isinstance(result, float):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 8)

            self.result_var.set(f"= {result}")
            self.expression = str(result)

        except Exception:
            self.result_var.set("Error | خطا")


if name == "__main__":
    root = tk.Tk()

    # فعال‌سازی خودکار فول‌اسکرین در صورت کوچک بودن صفحه‌نمایش (موبایل و ...)
    if root.winfo_screenwidth() < 600:
        root.attributes("-fullscreen", True)

    app = SayeCalculator(root)
    root.mainloop()