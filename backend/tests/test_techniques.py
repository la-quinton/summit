"""
Tests for all 12 technique classes.
Each technique must:
- Generate a problem with a non-empty question string
- Generate a problem with a correct integer answer
- Be consistent: the answer must actually equal the result of the operation
"""

from app.techniques import techniques_registry
from app.techniques.addition import ThreeDigitAddition, TwoDigitAddition
from app.techniques.division import OneDigitDivision, TwoDigitDivision
from app.techniques.miscellaneous import CubeNumber, ThreeDigitSquares, TwoDigitSquares
from app.techniques.multiplication import (
    ThreeByOneMultiplication,
    TwoByOneMultiplication,
    TwoByTwoMultipliation,
)
from app.techniques.subtraction import ThreeDigitSubtraction, TwoDigitSubtraction


def assert_valid_problem(problem: dict) -> None:
    """Shared assertions for any generated problem."""
    assert "question" in problem
    assert "answer" in problem
    assert isinstance(problem["question"], str)
    assert len(problem["question"]) > 0
    assert isinstance(problem["answer"], int)
    assert problem.get("explanation")
    assert problem.get("solution_steps")


class TestAddition:
    def test_two_digit_generates_valid_problem(self):
        problem = TwoDigitAddition().generate_problem()
        assert_valid_problem(problem)

    def test_two_digit_answer_is_correct(self):
        # Run many times to cover random variation
        for _ in range(20):
            p = TwoDigitAddition().generate_problem()
            parts = p["question"].split(" + ")
            assert int(parts[0]) + int(parts[1]) == p["answer"]

    def test_two_digit_operands_in_range(self):
        for _ in range(20):
            p = TwoDigitAddition().generate_problem()
            parts = p["question"].split(" + ")
            assert 10 <= int(parts[0]) <= 99
            assert 10 <= int(parts[1]) <= 99

    def test_three_digit_generates_valid_problem(self):
        problem = ThreeDigitAddition().generate_problem()
        assert_valid_problem(problem)

    def test_three_digit_answer_is_correct(self):
        for _ in range(20):
            p = ThreeDigitAddition().generate_problem()
            parts = p["question"].split(" + ")
            assert int(parts[0]) + int(parts[1]) == p["answer"]


class TestSubtraction:
    def test_two_digit_answer_is_correct(self):
        for _ in range(20):
            p = TwoDigitSubtraction().generate_problem()
            parts = p["question"].split(" - ")
            assert int(parts[0]) - int(parts[1]) == p["answer"]

    def test_answer_is_never_negative(self):
        # The service swaps a and b so the larger is always first
        for _ in range(50):
            p = TwoDigitSubtraction().generate_problem()
            assert p["answer"] >= 0

    def test_three_digit_answer_is_correct(self):
        for _ in range(20):
            p = ThreeDigitSubtraction().generate_problem()
            parts = p["question"].split(" - ")
            assert int(parts[0]) - int(parts[1]) == p["answer"]


class TestMultiplication:
    def test_two_by_one_answer_is_correct(self):
        for _ in range(20):
            p = TwoByOneMultiplication().generate_problem()
            parts = p["question"].split(" x ")
            assert int(parts[0]) * int(parts[1]) == p["answer"]

    def test_two_by_two_answer_is_correct(self):
        for _ in range(20):
            p = TwoByTwoMultipliation().generate_problem()
            parts = p["question"].split(" x ")
            assert int(parts[0]) * int(parts[1]) == p["answer"]

    def test_three_by_one_answer_is_correct(self):
        for _ in range(20):
            p = ThreeByOneMultiplication().generate_problem()
            parts = p["question"].split(" x ")
            assert int(parts[0]) * int(parts[1]) == p["answer"]


class TestDivision:
    def test_one_digit_answer_is_correct(self):
        for _ in range(20):
            p = OneDigitDivision().generate_problem()
            parts = p["question"].split(" / ")
            assert int(parts[0]) / int(parts[1]) == p["answer"]

    def test_division_is_always_exact(self):
        # Division problems must have integer answers (no remainders)
        for _ in range(50):
            p = OneDigitDivision().generate_problem()
            parts = p["question"].split(" / ")
            assert int(parts[0]) % int(parts[1]) == 0

    def test_two_digit_answer_is_correct(self):
        for _ in range(20):
            p = TwoDigitDivision().generate_problem()
            parts = p["question"].split(" / ")
            assert int(parts[0]) / int(parts[1]) == p["answer"]


class TestMiscellaneous:
    def test_two_digit_squares_answer_is_correct(self):
        for _ in range(20):
            p = TwoDigitSquares().generate_problem()
            n = int(p["question"].replace("²", ""))
            assert n * n == p["answer"]

    def test_three_digit_squares_answer_is_correct(self):
        for _ in range(20):
            p = ThreeDigitSquares().generate_problem()
            n = int(p["question"].replace("²", ""))
            assert n * n == p["answer"]

    def test_cube_answer_is_correct(self):
        for _ in range(20):
            p = CubeNumber().generate_problem()
            n = int(p["question"].replace("³", ""))
            assert n * n * n == p["answer"]


class TestTechniquesRegistry:
    def test_all_twelve_techniques_registered(self):
        assert len(techniques_registry) == 12

    def test_all_registered_techniques_generate_problems(self):
        for name, cls in techniques_registry.items():
            problem = cls().generate_problem()
            assert_valid_problem(problem), f"Technique '{name}' generated invalid problem"

class TestMentalStrategyGenerators:
    def test_all_curriculum_generators_produce_valid_explanations(self):
        from app.techniques.mental_strategies import MENTAL_STRATEGY_REGISTRY

        for technique_id, generator_class in MENTAL_STRATEGY_REGISTRY.items():
            for _ in range(25):
                problem = generator_class().generate_problem()
                assert isinstance(problem["question"], str) and problem["question"]
                assert isinstance(problem["answer"], int)
                assert problem["explanation"]
                assert problem["solution_steps"]
                assert problem["technique_id"] == technique_id

    def test_curriculum_generators_match_their_arithmetic(self):
        from app.techniques.mental_strategies import MENTAL_STRATEGY_REGISTRY

        for technique_id, generator_class in MENTAL_STRATEGY_REGISTRY.items():
            for _ in range(100):
                problem = generator_class().generate_problem()
                question = problem["question"]
                if technique_id in {"addition.make_next_ten", "addition.left_to_right"}:
                    a, b = map(int, question.split(" + "))
                    assert a + b == problem["answer"]
                elif technique_id == "subtraction.compensation":
                    a, b = map(int, question.split(" - "))
                    assert a - b == problem["answer"]
                elif technique_id in {
                    "multiplication.distributive", "multiplication.by_eleven",
                    "multiplication.near_base", "multiplication.double_half",
                    "multiplication.multiply_by_five",
                }:
                    a, b = map(int, question.split(" × "))
                    assert a * b == problem["answer"]
                elif technique_id in {"squares.ending_five", "squares.near_fifty"}:
                    n = int(question.replace("²", ""))
                    assert n * n == problem["answer"]
                elif technique_id == "division.factorisation":
                    a, b = map(int, question.split(" ÷ "))
                    assert a // b == problem["answer"] and a % b == 0
                elif technique_id == "magic.digital_sum":
                    n = int(question.removeprefix("Digit sum of "))
                    assert sum(map(int, str(n))) == problem["answer"]
