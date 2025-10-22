# =========================
# stack.py
# =========================
class Stack:
    """Adapter around Python list exposing only stack operations (LIFO)."""
    __slots__ = ("_data",)

    def __init__(self):
        self._data = []

    # --- ADT operations ---
    def push(self, item):
        self._data.append(item)

    def pop(self):
        if self.is_empty():
            raise IndexError("pop from empty stack")
        return self._data.pop()

    def peek(self):
        if self.is_empty():
            raise IndexError("peek from empty stack")
        return self._data[-1]

    def is_empty(self):
        return len(self._data) == 0

    def size(self):
        return len(self._data)

    def clear(self):
        self._data.clear()

    # --- niceties (not part of the public ADT surface to users of the adapter) ---
    def __repr__(self):
        return f"Stack(top->bottom={list(reversed(self._data))})"


# =========================
# postfix_evaluator.py
# =========================
from typing import Union

Number = Union[int, float]

class PostfixEvaluator:
    """Evaluates whitespace-tokenized postfix expressions using a Stack."""

    def __init__(self):
        self.stack = Stack()

    def _apply_op(self, a: Number, b: Number, op: str) -> Number:
        if op == '+':
            return a + b
        if op == '-':
            return a - b
        if op == '*':
            return a * b
        if op == '/':
            # Always do floating division as typical in evaluators
            return a / b
        raise ValueError(f"Unsupported operator: {op}")

    def evaluate(self, expr: str) -> Number:
        """Evaluate a single postfix expression like '5 3 +'."""
        self.stack.clear()
        tokens = expr.split()
        for t in tokens:
            if t in {"+", "-", "*", "/"}:
                # Note: b is the right operand, a is the left.
                b = self.stack.pop()
                a = self.stack.pop()
                self.stack.push(self._apply_op(a, b, t))
            else:
                # number (supports ints; extend here if you want floats)
                if t.isdigit() or (t.startswith('-') and t[1:].isdigit()):
                    self.stack.push(int(t))
                else:
                    # Allow floats if present
                    try:
                        self.stack.push(float(t))
                    except ValueError as e:
                        raise ValueError(f"Invalid operand token: {t}") from e
        if self.stack.size() != 1:
            raise ValueError("Invalid postfix expression (stack not size 1 at end).")
        return self.stack.pop()


# =========================
# infix_converter.py
# =========================
from typing import List

class InfixToPostfixConverter:
    """Converts whitespace-tokenized infix to postfix using the Shunting-Yard algorithm."""

    # Only + - * / and parentheses as required.
    _precedence = {'+': 1, '-': 1, '*': 2, '/': 2}
    _left_assoc = {'+': True, '-': True, '*': True, '/': True}

    def __init__(self):
        self.opstack = Stack()

    def convert(self, expr: str) -> str:
        """Convert an infix expression like 'A + B * C' to 'A B C * +'."""
        self.opstack.clear()
        output: List[str] = []
        tokens = expr.split()

        for t in tokens:
            if t.isalnum():  # operand (letters/numbers)
                output.append(t)
            elif t in self._precedence:
                while (not self.opstack.is_empty()
                       and (top := self.opstack.peek()) in self._precedence
                       and ((self._left_assoc[t] and self._precedence[t] <= self._precedence[top])
                            or (not self._left_assoc[t] and self._precedence[t] < self._precedence[top]))):
                    output.append(self.opstack.pop())
                self.opstack.push(t)
            elif t == '(':
                self.opstack.push(t)
            elif t == ')':
                while not self.opstack.is_empty() and self.opstack.peek() != '(':
                    output.append(self.opstack.pop())
                if self.opstack.is_empty():
                    raise ValueError("Mismatched parentheses.")
                self.opstack.pop()  # discard '('
            else:
                raise ValueError(f"Unknown token: {t}")

        while not self.opstack.is_empty():
            top = self.opstack.pop()
            if top in ('(', ')'):
                raise ValueError("Mismatched parentheses at end.")
            output.append(top)

        return " ".join(output)


# =========================
# main.py (tests)
# =========================

if __name__ == "__main__":
    postfix_cases = [
        "5 3 +",
        "8 2 - 3 +",
        "5 3 8 * +",
        "6 2 / 3 +",
        "5 8 + 3 -",
        "5 3 + 8 *",
        "8 2 3 * + 6 -",
        "5 3 8 * + 2 /",
        "8 2 + 3 6 * -",
        "5 3 + 8 2 / -",
    ]
    print("----- Postfix Evaluator -----")
    pe = PostfixEvaluator()
    for expr in postfix_cases:
        val = pe.evaluate(expr)
        # Match the sample: show ints as ints (e.g., 8) and divisions as floats when needed
        if isinstance(val, float) and val.is_integer():
            val = float(val)  # still prints with .0
        print(f"[{expr}] = {val}")

    infix_cases = [
        "A + B",
        "A + B * C",
        "( A + B ) * C",
        "A * B + C / D",
        "( A + B ) * ( C - D )",
        "A + B * C - D / E",
        "A * ( B + C ) / D",
        "( A + B * C ) / ( D - E )",
        "A + ( B - C ) * D",
        "( A + B * ( C - D ) ) / E",
    ]
    print("----- Infix to Postfix Converter -----")
    conv = InfixToPostfixConverter()
    for expr in infix_cases:
        out = conv.convert(expr)
        print(f"[{expr}] -> [{out}]")
