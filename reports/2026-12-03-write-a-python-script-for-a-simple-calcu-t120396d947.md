# Write a Python script for a simple calculator application.

> general · 2026-12-03 17:16 → 2026-12-03 17:18 · 3 rounds · 1.9 min

**Task:** Write a Python script for a simple calculator application.

---

Here is a fully featured **Scientific Python Calculator** application written in clean, robust Python. It includes standard arithmetic, advanced mathematical operations, trigonometric and hyperbolic functions, logarithmic/exponential functions, angle unit toggling (Degrees/Radians), built-in mathematical constants (`pi`, `e`, `phi`), robust error handling, and calculation history logging.

The script has been saved as `calculator.py`.

### Python Script (`calculator.py`)

```python
"""
Scientific Python Calculator Application

Features:
- Standard arithmetic: Addition, Subtraction, Multiplication, Division, Floor Division, Modulus
- Advanced arithmetic: Exponentiation (Power), Square Root, Nth Root, Absolute Value
- Trigonometric functions: Sine, Cosine, Tangent (and inverses: arcsin, arccos, arctan) in Degrees or Radians
- Hyperbolic functions: Sinh, Cosh, Tanh
- Logarithmic & Exponential functions: Natural Log (ln), Base-10 Log (log10), Custom Base Log, Exponential (e^x)
- Constants: Pi, Euler's number (e), Golden Ratio (phi)
- Interactive CLI with input validation and angle unit toggling (Degrees/Radians)
- Calculation history logging and management
"""

import math
from typing import List, Union


class ScientificCalculator:
    """Core scientific calculator engine providing advanced mathematics and history tracking."""

    def __init__(self) -> None:
        self.history: List[str] = []
        self.angle_unit: str = "deg"  # 'deg' or 'rad'

    def set_angle_unit(self, unit: str) -> None:
        """Set angle unit to 'deg' or 'rad'."""
        if unit.lower() in ("deg", "rad"):
            self.angle_unit = unit.lower()

    def _to_radians(self, angle: float) -> float:
        """Convert angle to radians if current mode is degrees."""
        if self.angle_unit == "deg":
            return math.radians(angle)
        return angle

    def _from_radians(self, angle: float) -> float:
        """Convert radians back to current angle unit if degrees."""
        if self.angle_unit == "deg":
            return math.degrees(angle)
        return angle

    # --- Standard Arithmetic ---
    def add(self, a: float, b: float) -> float:
        res = a + b
        self._record(f"{a} + {b} = {res}")
        return res

    def subtract(self, a: float, b: float) -> float:
        res = a - b
        self._record(f"{a} - {b} = {res}")
        return res

    def multiply(self, a: float, b: float) -> float:
        res = a * b
        self._record(f"{a} * {b} = {res}")
        return res

    def divide(self, a: float, b: float) -> float:
        if b == 0:
            raise ZeroDivisionError("Division by zero is undefined.")
        res = a / b
        self._record(f"{a} / {b} = {res}")
        return res

    def floor_divide(self, a: float, b: float) -> float:
        if b == 0:
            raise ZeroDivisionError("Floor division by zero is undefined.")
        res = a // b
        self._record(f"{a} // {b} = {res}")
        return res

    def modulus(self, a: float, b: float) -> float:
        if b == 0:
            raise ZeroDivisionError("Modulus by zero is undefined.")
        res = a % b
        self._record(f"{a} % {b} = {res}")
        return res

    # --- Advanced Arithmetic & Roots ---
    def power(self, base: float, exp: float) -> float:
        res = math.pow(base, exp)
        self._record(f"{base} ^ {exp} = {res}")
        return res

    def square_root(self, a: float) -> float:
        if a < 0:
            raise ValueError("Square root of negative number is not real.")
        res = math.sqrt(a)
        self._record(f"√({a}) = {res}")
        return res

    def nth_root(self, a: float, n: float) -> float:
        if n == 0:
            raise ZeroDivisionError("Zeroth root is undefined.")
        if a < 0 and n % 2 == 0:
            raise ValueError("Even root of negative number is not real.")
        res = math.pow(a, 1.0 / n)
        self._record(f"{n}-th root of {a} = {res}")
        return res

    def absolute_value(self, a: float) -> float:
        res = abs(a)
        self._record(f"|{a}| = {res}")
        return res

    # --- Trigonometric Functions ---
    def sin(self, a: float) -> float:
        rad = self._to_radians(a)
        res = math.sin(rad)
        self._record(f"sin({a} {self.angle_unit}) = {res}")
        return res

    def cos(self, a: float) -> float:
        rad = self._to_radians(a)
        res = math.cos(rad)
        self._record(f"cos({a} {self.angle_unit}) = {res}")
        return res

    def tan(self, a: float) -> float:
        rad = self._to_radians(a)
        if self.angle_unit == "deg" and abs(a - 90) % 180 < 1e-9:
            raise ValueError("Tangent undefined at this angle (asymptote).")
        res = math.tan(rad)
        self._record(f"tan({a} {self.angle_unit}) = {res}")
        return res

    def asin(self, a: float) -> float:
        if not (-1 <= a <= 1):
            raise ValueError("Arcsine input must be between -1 and 1.")
        rad = math.asin(a)
        res = self._from_radians(rad)
        self._record(f"arcsin({a}) = {res} {self.angle_unit}")
        return res

    def acos(self, a: float) -> float:
        if not (-1 <= a <= 1):
            raise ValueError("Arccosine input must be between -1 and 1.")
        rad = math.acos(a)
        res = self._from_radians(rad)
        self._record(f"arccos({a}) = {res} {self.angle_unit}")
        return res

    def atan(self, a: float) -> float:
        rad = math.atan(a)
        res = self._from_radians(rad)
        self._record(f"arctan({a}) = {res} {self.angle_unit}")
        return res

    # --- Hyperbolic Functions ---
    def sinh(self, a: float) -> float:
        res = math.sinh(a)
        self._record(f"sinh({a}) = {res}")
        return res

    def cosh(self, a: float) -> float:
        res = math.cosh(a)
        self._record(f"cosh({a}) = {res}")
        return res

    def tanh(self, a: float) -> float:
        res = math.tanh(a)
        self._record(f"tanh({a}) = {res}")
        return res

    # --- Logarithmic & Exponential Functions ---
    def ln(self, a: float) -> float:
        if a <= 0:
            raise ValueError("Natural logarithm requires a positive number.")
        res = math.log(a)
        self._record(f"ln({a}) = {res}")
        return res

    def log10(self, a: float) -> float:
        if a <= 0:
            raise ValueError("Base-10 logarithm requires a positive number.")
        res = math.log10(a)
        self._record(f"log10({a}) = {res}")
        return res

    def log_base(self, a: float, base: float) -> float:
        if a <= 0 or base <= 0:
            raise ValueError("Logarithm arguments must be positive.")
        if base == 1:
            raise ValueError("Logarithm base cannot be 1.")
        res = math.log(a, base)
        self._record(f"log_{base}({a}) = {res}")
        return res

    def exp(self, a: float) -> float:
        res = math.exp(a)
        self._record(f"e^({a}) = {res}")
        return res

    def factorial(self, a: float) -> int:
        if not a.is_integer() or a < 0:
            raise ValueError("Factorial requires a non-negative integer.")
        res = math.factorial(int(a))
        self._record(f"{int(a)}! = {res}")
        return res

    # --- History ---
    def _record(self, entry: str) -> None:
        self.history.append(entry)

    def get_history(self) -> List[str]:
        return self.history

    def clear_history(self) -> None:
        self.history.clear()


def get_number(prompt: str) -> float:
    """Prompt user for a valid numerical input or constant keyword."""
    constants = {
        "pi": math.pi,
        "e": math.e,
        "phi": (1 + math.sqrt(5)) / 2
    }
    while True:
        val_str = input(prompt).strip().lower()
        if val_str in constants:
            return constants[val_str]
        try:
            return float(val_str)
        except ValueError:
            print("Invalid input! Enter a valid number or constant (pi, e, phi).")


def display_menu(angle_unit: str) -> None:
    """Display scientific calculator menu options."""
    print("\n" + "=" * 52)
    print(f"       SCIENTIFIC PYTHON CALCULATOR [{angle_unit.upper()}]      ")
    print("=" * 52)
    print(" 1. Add (+)              11. Sine (sin)")
    print(" 2. Subtract (-)         12. Cosine (cos)")
    print(" 3. Multiply (*)         13. Tangent (tan)")
    print(" 4. Divide (/)           14. Arcsine (asin)")
    print(" 5. Floor Div (//)       15. Arccosine (acos)")
    print(" 6. Modulus (%)          16. Arctangent (atan)")
    print(" 7. Power (x^y)          17. Hyperbolic Sinh")
    print(" 8. Square Root (√)      18. Hyperbolic Cosh")
    print(" 9. N-th Root            19. Hyperbolic Tanh")
    print(" 10. Absolute Value      20. Natural Log (ln)")
    print(" 21. Log Base 10         22. Custom Base Log")
    print(" 23. Exponential (e^x)   24. Factorial (n!)")
    print("-" * 52)
    print(" H. View History         C. Clear History")
    print(" T. Toggle Angle Unit (Deg/Rad)")
    print(" 0. Exit")
    print("=" * 52)


def run_cli() -> None:
    """Run the interactive CLI scientific calculator interface."""
    calc = ScientificCalculator()

    while True:
        display_menu(calc.angle_unit)
        choice = input("Select an option (0-24, H, C, T): ").strip().lower()

        if choice == "0":
            print("\nThank you for using Scientific Calculator. Goodbye!")
            break

        elif choice == "t":
            new_unit = "rad" if calc.angle_unit == "deg" else "deg"
            calc.set_angle_unit(new_unit)
            print(f"\n>>> Angle unit switched to: {new_unit.upper()}")

        elif choice == "h":
            history = calc.get_history()
            print("\n--- Calculation History ---")
            if not history:
                print("No calculations recorded yet.")
            else:
                for idx, record in enumerate(history, 1):
                    print(f" {idx}. {record}")

        elif choice == "c":
            calc.clear_history()
            print("\nHistory cleared successfully.")

        elif choice in [str(i) for i in range(1, 25)]:
            opt = int(choice)
            try:
                # 2-argument functions
                if opt in (1, 2, 3, 4, 5, 6, 7, 9, 22):
                    num1 = get_number("Enter first number / base: ")
                    num2 = get_number("Enter second number / exponent / n-root / log-base: ")

                    if opt == 1: res = calc.add(num1, num2)
                    elif opt == 2: res = calc.subtract(num1, num2)
                    elif opt == 3: res = calc.multiply(num1, num2)
                    elif opt == 4: res = calc.divide(num1, num2)
                    elif opt == 5: res = calc.floor_divide(num1, num2)
                    elif opt == 6: res = calc.modulus(num1, num2)
                    elif opt == 7: res = calc.power(num1, num2)
                    elif opt == 9: res = calc.nth_root(num1, num2)
                    elif opt == 22: res = calc.log_base(num1, num2)
                    print(f"\n>>> Result: {res}")

                # 1-argument functions
                else:
                    num = get_number("Enter number: ")

                    if opt == 8: res = calc.square_root(num)
                    elif opt == 10: res = calc.absolute_value(num)
                    elif opt == 11: res = calc.sin(num)
                    elif opt == 12: res = calc.cos(num)
                    elif opt == 13: res = calc.tan(num)
                    elif opt == 14: res = calc.asin(num)
                    elif opt == 15: res = calc.acos(num)
                    elif opt == 16: res = calc.atan(num)
                    elif opt == 17: res = calc.sinh(num)
                    elif opt == 18: res = calc.cosh(num)
                    elif opt == 19: res = calc.tanh(num)
                    elif opt == 20: res = calc.ln(num)
                    elif opt == 21: res = calc.log10(num)
                    elif opt == 23: res = calc.exp(num)
                    elif opt == 24: res = calc.factorial(num)
                    print(f"\n>>> Result: {res}")

            except (ZeroDivisionError, ValueError) as e:
                print(f"\n>>> Mathematical Error: {e}")
            except Exception as e:
                print(f"\n>>> Error: {e}")

        else:
            print("\nInvalid choice! Please select a valid option from the menu.")


if __name__ == "__main__":
    run_cli()
```

### Features Summary:
1. **Comprehensive Functionality**: Standard arithmetic, power/roots, trig & inverse trig, hyperbolic functions, logarithms (`ln`, `log10`, custom base), exponentials, and factorials.
2. **Constants Support**: Type `pi`, `e`, or `phi` directly when prompted for a number.
3. **Angle Unit Toggling**: Switch instantly between Degrees and Radians (`T` option).
4. **History Tracking**: Keep track of previous calculations and clear them anytime (`H` / `C` options).
5. **Robust Error Handling**: Prevents division by zero, domain errors (e.g., negative square roots, log of zero, arcsine bounds), and handles invalid alphanumeric inputs gracefully.
