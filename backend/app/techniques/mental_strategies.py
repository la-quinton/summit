"""Technique-specific problem generators with original worked feedback."""

import random

from .base import BaseTechnique


def _problem(question: str, answer: int, explanation: str, steps: list[str], technique_id: str) -> dict:
    return {
        "question": question,
        "answer": answer,
        "explanation": explanation,
        "solution_steps": steps,
        "technique_id": technique_id,
    }


class MakeNextTen(BaseTechnique):
    technique_id = "addition.make_next_ten"

    def generate_problem(self) -> dict:
        a = random.choice([n for n in range(21, 90) if n % 10 != 0])
        complement = 10 - a % 10
        b = random.randint(max(2, complement), 19)
        remainder = b - complement
        return _problem(
            f"{a} + {b}", a + b,
            "Make a friendly ten first, then add what remains.",
            [f"{a} needs {complement} to reach {((a // 10) + 1) * 10}.", f"Split {b} into {complement} and {remainder}.", f"{a + complement} + {remainder} = {a + b}."],
            self.technique_id,
        )


class LeftToRightAddition(BaseTechnique):
    technique_id = "addition.left_to_right"

    def generate_problem(self) -> dict:
        a, b = random.randint(100, 999), random.randint(100, 999)
        parts = [((a // 100) * 100 + (b // 100) * 100), ((a // 10 % 10) * 10 + (b // 10 % 10) * 10), (a % 10 + b % 10)]
        running = 0
        steps = []
        for label, value in zip(("hundreds", "tens", "units"), parts):
            running += value
            steps.append(f"Combine the {label}: add {value} to reach {running}.")
        return _problem(f"{a} + {b}", a + b, "Add the place-value parts from left to right.", steps, self.technique_id)


class SubtractionCompensation(BaseTechnique):
    technique_id = "subtraction.compensation"

    def generate_problem(self) -> dict:
        a = random.randint(300, 999)
        b = random.choice([random.randint(91, 99), random.randint(191, 199), random.randint(291, 299)])
        rounded = ((b + 9) // 10) * 10
        correction = rounded - b
        return _problem(f"{a} - {b}", a - b, "Subtract a nearby round number, then add back the amount you subtracted too much.", [f"Round {b} up to {rounded}.", f"{a} - {rounded} = {a-rounded}.", f"Add back {correction}: {a-rounded} + {correction} = {a-b}."], self.technique_id)


class DistributiveMultiplication(BaseTechnique):
    technique_id = "multiplication.distributive"

    def generate_problem(self) -> dict:
        a, b = random.randint(12, 99), random.randint(2, 9)
        tens, units = (a // 10) * 10, a % 10
        return _problem(f"{a} × {b}", a * b, "Split the two-digit factor into tens and units, multiply each part, then combine.", [f"{a} = {tens} + {units}.", f"{tens} × {b} = {tens*b}.", f"{units} × {b} = {units*b}.", f"{tens*b} + {units*b} = {a*b}."], self.technique_id)


class MultiplyByEleven(BaseTechnique):
    technique_id = "multiplication.by_eleven"

    def generate_problem(self) -> dict:
        n = random.randint(12, 98)
        left, right = divmod(n, 10)
        middle = left + right
        answer = n * 11
        steps = [f"Add the digits: {left} + {right} = {middle}."]
        if middle >= 10:
            steps.extend([f"Write {middle % 10} in the middle and carry 1 to the tens digit.", f"The result is {answer}."])
        else:
            steps.append(f"Place {middle} between {left} and {right}: {answer}.")
        return _problem(f"{n} × 11", answer, "Use the sum of the digits as the middle part, carrying when needed.", steps, self.technique_id)


class NearBaseMultiplication(BaseTechnique):
    technique_id = "multiplication.near_base"

    def generate_problem(self) -> dict:
        base = 100
        offset_a = random.randint(-9, -1)
        offset_b = random.randint(-9, -1)
        a, b = base + offset_a, base + offset_b
        left = base + offset_a + offset_b
        right = offset_a * offset_b
        answer = a * b
        return _problem(f"{a} × {b}", answer, "Use 100 as a base and combine the signed offsets.", [f"Offsets from 100: {offset_a} and {offset_b}.", f"Left part: 100 + {offset_a} + ({offset_b}) = {left}.", f"Right part: {offset_a} × {offset_b} = {right:02d}.", f"Join the parts: {left}{right:02d} = {answer}."], self.technique_id)


class DoubleAndHalve(BaseTechnique):
    technique_id = "multiplication.double_half"

    def generate_problem(self) -> dict:
        even = random.choice([8, 12, 16, 20, 24, 32])
        other = random.choice([15, 25, 35, 45, 50, 75])
        answer = even * other
        return _problem(f"{even} × {other}", answer, "Halve the even factor and double the other factor; the product stays unchanged.", [f"Halve {even} to get {even//2}.", f"Double {other} to get {other*2}.", f"{even//2} × {other*2} = {answer}."], self.technique_id)


class SquareEndingFive(BaseTechnique):
    technique_id = "squares.ending_five"

    def generate_problem(self) -> dict:
        n = random.randrange(15, 100, 10)
        leading = n // 10
        product = leading * (leading + 1)
        answer = n * n
        return _problem(f"{n}²", answer, "For a number ending in five, multiply the leading part by the next integer and append 25.", [f"Leading part: {leading}.", f"{leading} × {leading+1} = {product}.", f"Append 25: {product}25 = {answer}."], self.technique_id)


class FactorDivision(BaseTechnique):
    technique_id = "division.factorisation"

    def generate_problem(self) -> dict:
        divisor = random.randint(3, 15)
        quotient = random.randint(4, 30)
        dividend = divisor * quotient
        return _problem(f"{dividend} ÷ {divisor}", quotient, "Use the inverse relationship between multiplication and division.", [f"Find the factor that makes {divisor} × ? = {dividend}.", f"{divisor} × {quotient} = {dividend}.", f"Therefore {dividend} ÷ {divisor} = {quotient}."], self.technique_id)


class RoundingEstimation(BaseTechnique):
    technique_id = "estimation.rounding"

    def generate_problem(self) -> dict:
        a, b = random.randint(41, 59), random.randint(16, 24)
        ra, rb = ((a + 5) // 10) * 10, ((b + 5) // 10) * 10
        answer = ra * rb
        return _problem(f"Estimate {a} × {b}", answer, "Round both factors to nearby tens and multiply the friendly numbers.", [f"Round {a} to {ra}.", f"Round {b} to {rb}.", f"{ra} × {rb} = {answer} (an estimate, not the exact product)."], self.technique_id)


class MultiplyByFive(BaseTechnique):
    technique_id = "multiplication.multiply_by_five"

    def generate_problem(self) -> dict:
        n = random.choice([number for number in range(12, 100, 2)])
        answer = n * 5
        return _problem(f"{n} × 5", answer, "Halve the even factor, then multiply by ten.", [f"Half of {n} is {n//2}.", f"{n//2} × 10 = {answer}."], self.technique_id)


class SquareNearFifty(BaseTechnique):
    technique_id = "squares.near_fifty"

    def generate_problem(self) -> dict:
        n = random.randint(43, 57)
        offset = n - 50
        answer = n * n
        return _problem(f"{n}²", answer, "Use the expansion (50 + a)² = 2500 + 100a + a².", [f"{n} is {offset} from 50.", f"2500 + (100 × {offset}) + ({offset} × {offset}) = {answer}."], self.technique_id)


class DigitalSum(BaseTechnique):
    technique_id = "magic.digital_sum"

    def generate_problem(self) -> dict:
        n = random.randint(1000, 999999)
        digits = [int(char) for char in str(n)]
        answer = sum(digits)
        return _problem(f"Digit sum of {n}", answer, "Add the digits. The digit sum shares the same remainder modulo nine as the original number.", ["Add the digits from left to right: " + " + ".join(map(str, digits)) + f" = {answer}.", f"The digit sum is {answer}."], self.technique_id)


MENTAL_STRATEGY_REGISTRY = {
    cls.technique_id: cls for cls in [MakeNextTen, LeftToRightAddition, SubtractionCompensation,
        DistributiveMultiplication, MultiplyByEleven, NearBaseMultiplication,
        DoubleAndHalve, SquareEndingFive, FactorDivision, RoundingEstimation,
        MultiplyByFive, SquareNearFifty, DigitalSum]
}
