import random

from .base import BaseTechnique

class OperationTechnique(BaseTechnique):
    def __init__(self, a_min=2, a_max=10, b_min=2, b_max=10, operator='+'):
        self.a_min = a_min
        self.a_max = a_max
        self.b_min = b_min
        self.b_max = b_max
        self.operator = operator

    def generate_problem(self):
        a = random.randint(self.a_min, self.a_max)
        b = random.randint(self.b_min, self.b_max)

        match self.operator:
            case '+':
                answer = a + b
            case '-':
                a, b = max(a, b), min(a, b)
                answer = a - b
            case 'x':
                answer = a * b
            case '/':
                dividend = a * b
                answer = a
                
                return {
                    "question": f"{dividend} / {b}",
                    "answer": answer
                }
            case _:
                raise ValueError(f"Unknown operator: {self.operator}")

        return {
            "question": f"{a} {self.operator} {b}",
            "answer": answer
        }