import time
from uuid import uuid4

import pytest

from app.services.sessions import (
    create_session,
    get_next_problem,
    get_session_by_id,
    submit_answer,
)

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


class TestGetNextProblem:
    def test_returns_problem_with_question(self, db):
        session = create_session(db, duration=60, techniques=TECHNIQUES, user_id=None)
        problem = get_next_problem(db, session.id)
        assert problem.question
        assert isinstance(problem.answer, int)

    def test_user_answer_is_none_initially(self, db):
        session = create_session(db, duration=60, techniques=TECHNIQUES, user_id=None)
        problem = get_next_problem(db, session.id)
        assert problem.user_answer is None

    def test_unknown_session_raises(self, db):
        with pytest.raises(ValueError, match="not found"):
            get_next_problem(db, uuid4())


class TestSubmitAnswer:
    def test_correct_answer_returns_true(self, db):
        session = create_session(db, duration=60, techniques=TECHNIQUES, user_id=None)
        problem = get_next_problem(db, session.id)
        result = submit_answer(db, session.id, problem.answer)
        assert result.correct is True

    def test_correct_answer_increments_score(self, db):
        session = create_session(db, duration=60, techniques=TECHNIQUES, user_id=None)
        problem = get_next_problem(db, session.id)
        result = submit_answer(db, session.id, problem.answer)
        assert result.current_score == 1

    def test_wrong_answer_returns_false(self, db):
        session = create_session(db, duration=60, techniques=TECHNIQUES, user_id=None)
        get_next_problem(db, session.id)
        result = submit_answer(db, session.id, -99999)
        assert result.correct is False

    def test_wrong_answer_does_not_increment_score(self, db):
        session = create_session(db, duration=60, techniques=TECHNIQUES, user_id=None)
        get_next_problem(db, session.id)
        result = submit_answer(db, session.id, -99999)
        assert result.current_score == 0

    def test_multiple_correct_answers_accumulate_score(self, db):
        session = create_session(db, duration=60, techniques=TECHNIQUES, user_id=None)
        for _ in range(3):
            problem = get_next_problem(db, session.id)
            submit_answer(db, session.id, problem.answer)
        # Fetch next problem and check score on the response
        get_next_problem(db, session.id)
        result = submit_answer(db, session.id, -99999)
        assert result.current_score == 3

    def test_expired_session_raises(self, db):
        session = create_session(db, duration=1, techniques=TECHNIQUES, user_id=None)
        get_next_problem(db, session.id)
        time.sleep(2)
        with pytest.raises(ValueError, match="expired"):
            submit_answer(db, session.id, 42)


class TestGetSessionById:
    def test_returns_session_with_problems(self, db):
        session = create_session(db, duration=60, techniques=TECHNIQUES, user_id=None)
        problem = get_next_problem(db, session.id)
        submit_answer(db, session.id, problem.answer)

        fetched = get_session_by_id(db, session.id)
        assert fetched.id == session.id
        assert len(fetched.problems) == 1

    def test_unknown_session_raises(self, db):
        with pytest.raises(ValueError, match="not found"):
            get_session_by_id(db, uuid4())
