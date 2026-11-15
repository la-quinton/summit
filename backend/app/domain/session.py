from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from app.models.responses import Problem, SessionResponse
from app.techniques.base import BaseTechnique


class Session:
    def __init__(self, duration_seconds: int, technique_obj: BaseTechnique):
        self.id: UUID = uuid4()
        self.start_time = datetime.now(timezone.utc)
        self.end_time = self.start_time + timedelta(seconds=duration_seconds)

        self.technique_obj: BaseTechnique = technique_obj
        self.technique: str = type(technique_obj).__name__

        self.problems: list[dict] = []
        self.answers: list[dict] = []

    def is_active(self, now: datetime) -> bool:
        return now <= self.end_time

    def next_problem(self) -> dict:
        if not self.is_active(datetime.now(timezone.utc)):
            raise ValueError("Session expired")

        problem = self.technique_obj.generate_problem()
        problem["user_answer"] = None

        self.problems.append(problem)
        return problem

    def submit_answer(
        self,
        answer: int,
        now: datetime,
    ) -> bool:
        if not self.is_active(now):
            raise ValueError("Session has expired")

        if not self.problems:
            raise ValueError("No problem generated yet")

        problem_index = len(self.problems) - 1
        correct_answer = self.problems[problem_index]["answer"]
        is_correct = answer == correct_answer

        self.problems[problem_index]["user_answer"] = answer

        self.answers.append(
            {
                "problem_index": problem_index,
                "answer": answer,
                "correct": is_correct,
                "submitted_at": now,
            }
        )

        return is_correct

    def score(self) -> int:
        return sum(1 for a in self.answers if a["correct"])

    def to_response(self) -> SessionResponse:
        problems_response = [
            Problem(
                question=p["question"],
                answer=p["answer"] if p.get("user_answer") is not None else None,
                user_answer=p.get("user_answer"),
                technique_id=p.get("technique_id"),
                explanation=p.get("explanation") if p.get("user_answer") is not None else None,
                solution_steps=p.get("solution_steps", []) if p.get("user_answer") is not None else [],
            )
            for p in self.problems
        ]

        return SessionResponse(
            id=self.id,
            start_time=self.start_time,
            end_time=self.end_time,
            duration=(self.end_time - self.start_time).seconds,
            techniques=[self.technique],
            problems=problems_response,
            score=self.score(),
        )
