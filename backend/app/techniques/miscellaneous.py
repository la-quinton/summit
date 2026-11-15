import random

from .base import BaseTechnique


class TwoDigitSquares(BaseTechnique):
    def __init__(self, min_value: int = 10, max_value: int = 99) -> None:
        self.min_value = min_value
        self.max_value = max_value

    def generate_problem(self) -> dict:
        n = random.randint(self.min_value, self.max_value)
        return {
            "question": f"{n}²",
            "answer": n * n,
            "explanation": "A square is the number multiplied by itself.",
            "solution_steps": [f"{n} × {n} = {n*n}."],
        }


class ThreeDigitSquares(BaseTechnique):
    def __init__(self, min_value: int = 100, max_value: int = 999) -> None:
        self.min_value = min_value
        self.max_value = max_value

    def generate_problem(self) -> dict:
        n = random.randint(self.min_value, self.max_value)
        return {
            "question": f"{n}²",
            "answer": n * n,
            "explanation": "A square is the number multiplied by itself.",
            "solution_steps": [f"{n} × {n} = {n*n}."],
        }


class CubeNumber(BaseTechnique):
    def __init__(self, min_value: int = 2, max_value: int = 20) -> None:
        self.min_value = min_value
        self.max_value = max_value

    def generate_problem(self) -> dict:
        n = random.randint(self.min_value, self.max_value)
        return {
            "question": f"{n}³",
            "answer": n * n * n,
            "explanation": "A cube is the number multiplied by itself three times.",
            "solution_steps": [f"{n} × {n} = {n*n}.", f"{n*n} × {n} = {n*n*n}."],
        }