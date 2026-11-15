import random

from .base import BaseTechnique


class OperationTechnique(BaseTechnique):
    def __init__(
        self,
        a_min: int = 2,
        a_max: int = 10,
        b_min: int = 2,
        b_max: int = 10,
        operator: str = "+",
    ) -> None:
        self.a_min = a_min
        self.a_max = a_max
        self.b_min = b_min
        self.b_max = b_max
        self.operator = operator

    def generate_problem(self) -> dict:
        a = random.randint(self.a_min, self.a_max)
        b = random.randint(self.b_min, self.b_max)
        if self.operator == "+":
            answer = a + b
            question = f"{a} + {b}"
            explanation = "Combine the two addends while keeping their place values aligned."
            steps = [f"Add {a} and {b}: {answer}."]
        elif self.operator == "-":
            a, b = max(a, b), min(a, b)
            answer = a - b
            question = f"{a} - {b}"
            explanation = "Subtract the smaller value from the larger value."
            steps = [f"Subtract {b} from {a}: {answer}."]
        elif self.operator == "x":
            answer = a * b
            question = f"{a} x {b}"
            explanation = "Use a known multiplication fact or split one factor into easier parts."
            steps = [f"Multiply {a} by {b}: {answer}."]
        elif self.operator == "/":
            dividend = a * b
            answer = a
            question = f"{dividend} / {b}"
            explanation = "Use the inverse relationship between multiplication and division."
            steps = [f"Check the related multiplication: {b} x {answer} = {dividend}.", f"Therefore {dividend} / {b} = {answer}."]
        else:
            raise ValueError(f"Unknown operator: {self.operator}")
        return {
            "question": question,
            "answer": answer,
            "explanation": explanation,
            "solution_steps": steps,
        }
