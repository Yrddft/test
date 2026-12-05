import math
import tkinter as tk
from tkinter import messagebox


class ScientificCalculator:

  def __init__(self, root):
    self.root = root
    self.root.title("Scientific Calculator")
    self.root.geometry("420x620")
    self.root.resizable(False, False)
    self.root.configure(bg="#2c3e50")

    self.expression = ""
    self.angle_mode = "DEG"  # DEG or RAD

    # Main display entry
    self.display_var = tk.StringVar()

    # Create UI widgets
    self.create_widgets()

  def create_widgets(self):
    # Top frame for mode and history/display
    display_frame = tk.Frame(self.root, bg="#2c3e50")
    display_frame.pack(expand=False, fill="both", padx=10, pady=10)

    # Angle mode toggle button
    self.mode_btn = tk.Button(
        display_frame,
        text=self.angle_mode,
        font=("Arial", 10, "bold"),
        bg="#e67e22",
        fg="white",
        bd=0,
        command=self.toggle_angle_mode,
    )
    self.mode_btn.pack(anchor="w", pady=(0, 5))

    # Display Entry
    self.entry = tk.Entry(
        display_frame,
        font=("Arial", 22),
        textvariable=self.display_var,
        justify="right",
        bd=5,
        relief=tk.FLAT,
        bg="#ecf0f1",
        fg="#2c3e50",
    )
    self.entry.pack(expand=True, fill="both", ipady=8)

    # Buttons frame
    btn_frame = tk.Frame(self.root, bg="#2c3e50")
    btn_frame.pack(expand=True, fill="both", padx=10, pady=(0, 10))

    # Button layout definition: (text, row, col, bg, fg)
    buttons = [
        # Row 0: Scientific functions & clearing
        ("sin", 0, 0, "#34495e", "white"),
        ("cos", 0, 1, "#34495e", "white"),
        ("tan", 0, 2, "#34495e", "white"),
        ("C", 0, 3, "#c0392b", "white"),
        ("⌫", 0, 4, "#c0392b", "white"),
        # Row 1: Logarithmic & powers
        ("log", 1, 0, "#34495e", "white"),
        ("ln", 1, 1, "#34495e", "white"),
        ("x^y", 1, 2, "#34495e", "white"),
        ("sqrt", 1, 3, "#34495e", "white"),
        ("(", 1, 4, "#7f8c8d", "white"),
        # Row 2: Constants & parentheses & division
        ("pi", 2, 0, "#16a085", "white"),
        ("e", 2, 1, "#16a085", "white"),
        ("!", 2, 2, "#34495e", "white"),
        (")", 2, 3, "#7f8c8d", "white"),
        ("/", 2, 4, "#2980b9", "white"),
        # Row 3: 7, 8, 9, *, etc.
        ("7", 3, 0, "#344998", "white"),
        ("8", 3, 1, "#344998", "white"),
        ("9", 3, 2, "#344998", "white"),
        ("*", 3, 3, "#2980b9", "white"),
        ("1/x", 3, 4, "#34495e", "white"),
        # Row 4: 4, 5, 6, -
        ("4", 4, 0, "#344998", "white"),
        ("5", 4, 1, "#344998", "white"),
        ("6", 4, 2, "#344998", "white"),
        ("-", 4, 3, "#2980b9", "white"),
        ("%", 4, 4, "#34495e", "white"),
        # Row 5: 1, 2, 3, +
        ("1", 5, 0, "#344998", "white"),
        ("2", 5, 1, "#344998", "white"),
        ("3", 5, 2, "#344998", "white"),
        ("+", 5, 3, "#2980b9", "white"),
        # Row 6: 0, ., =
        ("0", 6, 0, "#344998", "white"),
        (".", 6, 1, "#344998", "white"),
        ("=", 6, 2, 2, "#27ae60", "white"),  # Span 2 cols
    ]

    # Configure grid weights
    for i in range(7):
      btn_frame.rowconfigure(i, weight=1)
    for j in range(5):
      btn_frame.columnconfigure(j, weight=1)

    for btn_info in buttons:
      text = btn_info[0]
      row = btn_info[1]
      col = btn_info[2]
      colspan = btn_info[3] if len(btn_info) > 5 else 1
      bg = btn_info[3] if len(btn_info) <= 5 else btn_info[4]
      fg = btn_info[4] if len(btn_info) <= 5 else btn_info[5]

      btn = tk.Button(
          btn_frame,
          text=text,
          font=("Arial", 12, "bold"),
          bg=bg,
          fg=fg,
          bd=1,
          relief=tk.RAISED,
          command=lambda t=text: self.on_button_click(t),
      )
      if colspan > 1:
        btn.grid(row=row, column=col, columnspan=colspan, sticky="nsew", padx=2, pady=2)
      else:
        btn.grid(row=row, column=col, sticky="nsew", padx=2, pady=2)

  def toggle_angle_mode(self):
    if self.angle_mode == "DEG":
      self.angle_mode = "RAD"
    else:
      self.angle_mode = "DEG"
    self.mode_btn.config(text=self.angle_mode)

  def on_button_click(self, char):
    if char == "C":
      self.expression = ""
      self.display_var.set("")
    elif char == "⌫":
      self.expression = self.expression[:-1]
      self.display_var.set(self.expression)
    elif char == "=":
      try:
        # Preprocess expression for friendly scientific syntax evaluation
        eval_str = self.preprocess_expression(self.expression)
        result = eval(eval_str)
        # Format result to avoid excessive floating-point decimals if integer or clean float
        if isinstance(result, float) and result.is_integer():
          result = int(result)
        self.display_var.set(str(result))
        self.expression = str(result)
      except ZeroDivisionError:
        messagebox.showerror("Error", "Division by zero is undefined.")
        self.expression = ""
        self.display_var.set("")
      except Exception as e:
        messagebox.showerror("Error", f"Invalid Expression: {e}")
        self.expression = ""
        self.display_var.set("")
    else:
      # Append character to expression
      if char == "pi":
        self.expression += "pi"
      elif char == "e":
        self.expression += "e"
      elif char == "sqrt":
        self.expression += "sqrt("
      elif char in ["sin", "cos", "tan", "log", "ln"]:
        self.expression += f"{char}("
      elif char == "x^y":
        self.expression += "**"
      elif char == "1/x":
        self.expression += "1/("
      elif char == "!":
        self.expression += "factorial("
      else:
        self.expression += char
      self.display_var.set(self.expression)

  def preprocess_expression(self, expr):
    # Replace user-friendly tokens with python math equivalents
    expr = expr.replace("pi", str(math.pi))
    expr = expr.replace("e", str(math.e))

    # Handle trigonometric functions with angle modes (DEG / RAD)
    # Helper lambda for angles
    def handle_trig(func_name, val_str):
      try:
        val = eval(val_str, {"__builtins__": None}, {"pi": math.pi, "e": math.e})
        if self.angle_mode == "DEG":
          val = math.radians(val)
        if func_name == "sin":
          return math.sin(val)
        elif func_name == "cos":
          return math.cos(val)
        elif func_name == "tan":
          return math.tan(val)
      except Exception:
        raise ValueError(f"Invalid input for {func_name}")
      return 0.0

    # Custom evaluation wrapper functions
    def sqrt(x):
      return math.sqrt(x)

    def log(x):
      return math.log10(x)

    def ln(x):
      return math.log(x)

    def factorial(x):
      return math.factorial(int(x))

    # Parse bracket expressions or let python eval safely with math functions in scope
    # To keep eval simple and secure, we can map math functions directly or evaluate substrings.
    # Let's replace function names with math equivalents or handle them in the safe dict:
    safe_dict = {
        "__builtins__": None,
        "pi": math.pi,
        "e": math.e,
        "sqrt": math.sqrt,
        "log": math.log10,
        "ln": math.log,
        "factorial": math.factorial,
        "sin": lambda x: math.sin(math.radians(x) if self.angle_mode == "DEG" else x),
        "cos": lambda x: math.cos(math.radians(x) if self.angle_mode == "DEG" else x),
        "tan": lambda x: math.tan(math.radians(x) if self.angle_mode == "DEG" else x),
    }

    # Evaluate using python eval with restricted safe dictionary
    return expr


if __name__ == "__main__":
  root = tk.Tk()
  app = ScientificCalculator(root)
  root.mainloop()
