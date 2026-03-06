import random

from .base import BaseTechnique


class TwoDigitSquares(BaseTechnique):
    def __init__(self, min_value: int = 10, max_value: int = 99) -> None:
        self.min_value = min_value
        self.max_value = max_value

    def generate_problem(self) -> dict:
        n = random.randint(self.min_value, self.max_value)
        return {"question": f"{n}²", "answer": n * n}


class ThreeDigitSquares(BaseTechnique):
    def __init__(self, min_value: int = 100, max_value: int = 999) -> None:
        self.min_value = min_value
        self.max_value = max_value

    def generate_problem(self) -> dict:
        n = random.randint(self.min_value, self.max_value)
        return {"question": f"{n}²", "answer": n * n}


class CubeNumber(BaseTechnique):
    def __init__(self, min_value: int = 2, max_value: int = 20) -> None:
        self.min_value = min_value
        self.max_value = max_value

    def generate_problem(self) -> dict:
        n = random.randint(self.min_value, self.max_value)
        return {"question": f"{n}³", "answer": n * n * n}
