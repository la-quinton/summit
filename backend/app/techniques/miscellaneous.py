import random

from .base import BaseTechnique

class TwoDigitSquares(BaseTechnique):
    def __init__(self, min_value=10, max_value=99):
        self.min_value = min_value
        self.max_value = max_value

    def generate_problem(self):
        n = random.randint(self.min_value, self.max_value)

        return {
            "question": f"{n}²",
            "answer": n * n
        }
    
class ThreeDigitSquares(BaseTechnique):
    def __init__(self, min_value=100, max_value=999):
        self.min_value = min_value
        self.max_value = max_value

    def generate_problem(self):
        n = random.randint(self.min_value, self.max_value)

        return {
            "question": f"{n}²",
            "answer": n * n
        }

class CubeNumber(BaseTechnique):
    def __init__(self, min_value=2, max_value=20):
        self.min_value = min_value
        self.max_value = max_value

    def generate_problem(self):
        n = random.randint(self.min_value, self.max_value)

        return {
            "question": f"{n}³",
            "answer": n * n * n
        }
