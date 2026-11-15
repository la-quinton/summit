from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

from app.db_models import ProblemModel, SessionModel
from app.services.sessions import create_session, get_next_problem, get_session_by_id, submit_answer

TECHNIQUES = ["2-digit Addition"]


class TestCreateSession:
    def test_creates_session_with_correct_duration(self, db):
        session = create_session(db, duration=60, techniques=TECHNIQUES, user_id=None)
        assert session.duration == 60

    def test_creates_session_with_correct_techniques(self, db):
        session = create_session(db, duration=60, techniques=TECHNIQUES, user_id=None)
        assert session.techniques == TECHNIQUES

    def test_creates_guest_session_without_user(self, db):
        session = create_session(db, duration=60, techniques=TECHNIQUES, user_id=None)
        assert session.id is not None

    def test_unknown_technique_raises(self, db):
        with pytest.raises(ValueError, match="Unknown technique"):
            create_session(db, duration=60, techniques=["Not A Technique"], user_id=None)

    def test_multi_technique_session(self, db):
        techniques = ["2-digit Addition", "2-digit Subtraction", "2-by-1 Multiplication"]
        session = create_session(db, duration=120, techniques=techniques, user_id=None)
        assert session.techniques == techniques

    def test_accepts_curriculum_technique_id(self, db):
        session = create_session(db, 60, ["addition.make_next_ten"], None)
        problem = get_next_problem(db, session.id)
        assert problem.technique_id == "addition.make_next_ten"

    def test_rejects_duration_outside_product_limits(self, db):
        with pytest.raises(ValueError, match="duration"):
            create_session(db, 9, TECHNIQUES, None)


class TestGetNextProblem:
    def test_returns_problem_without_leaking_answer(self, db):
        session = create_session(db, 60, TECHNIQUES, None)
        problem = get_next_problem(db, session.id)
        assert problem.question
        assert problem.answer is None
        assert problem.user_answer is None

    def test_repeated_fetch_returns_same_unanswered_problem(self, db):
        session = create_session(db, 60, TECHNIQUES, None)
        first = get_next_problem(db, session.id)
        second = get_next_problem(db, session.id)
        assert first.id == second.id

    def test_problem_has_curriculum_difficulty_and_skill_tags(self, db):
        session = create_session(db, 60, ["addition.make_next_ten"], None)
        problem = get_next_problem(db, session.id)
        assert problem.difficulty == "beginner"
        assert "number_bonds" in problem.skill_tags

    def test_session_does_not_repeat_questions(self, db):
        session = create_session(db, 120, ["addition.make_next_ten"], None)
        questions = set()
        for _ in range(20):
            problem = get_next_problem(db, session.id)
            assert problem.question not in questions
            questions.add(problem.question)
            stored = db.get(ProblemModel, problem.id)
            submit_answer(db, session.id, stored.answer)

    def test_unknown_session_raises(self, db):
        with pytest.raises(ValueError, match="not found"):
            get_next_problem(db, uuid4())


class TestSubmitAnswer:
    def test_correct_answer_returns_true_and_explanation(self, db):
        session = create_session(db, 60, ["addition.make_next_ten"], None)
        problem = get_next_problem(db, session.id)
        stored = db.get(ProblemModel, problem.id)
        result = submit_answer(db, session.id, stored.answer)
        assert result.correct is True
        assert result.correct_answer == stored.answer
        assert result.solution_steps

    def test_wrong_answer_does_not_increment_score(self, db):
        session = create_session(db, 60, TECHNIQUES, None)
        get_next_problem(db, session.id)
        result = submit_answer(db, session.id, -99999)
        assert result.correct is False
        assert result.current_score == 0

    def test_rejects_second_submission_without_new_problem(self, db):
        session = create_session(db, 60, TECHNIQUES, None)
        get_next_problem(db, session.id)
        submit_answer(db, session.id, -99999)
        with pytest.raises(ValueError, match="No unanswered"):
            submit_answer(db, session.id, -99999)

    def test_expired_session_raises(self, db):
        session = create_session(db, 60, TECHNIQUES, None)
        row = db.get(SessionModel, session.id)
        row.end_time = datetime.now(timezone.utc) - timedelta(seconds=1)
        db.add(row)
        db.commit()
        with pytest.raises(ValueError, match="expired"):
            get_next_problem(db, session.id)


class TestGetSessionById:
    def test_returns_answer_only_after_submission(self, db):
        session = create_session(db, 60, ["addition.make_next_ten"], None)
        pending = get_next_problem(db, session.id)
        before = get_session_by_id(db, session.id)
        assert before.problems[0].answer is None
        stored = db.get(ProblemModel, pending.id)
        submit_answer(db, session.id, stored.answer)
        after = get_session_by_id(db, session.id)
        assert after.problems[0].answer == stored.answer
        assert after.problems[0].explanation

    def test_unknown_session_raises(self, db):
        with pytest.raises(ValueError, match="not found"):
            get_session_by_id(db, uuid4())
