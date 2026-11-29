import dataclasses

import pytest

from passsword.evaluate import (
    MIN_LENGTH_MEDIUM,
    MIN_LENGTH_STRONG,
    Assessment,
    PasswordEvaluator,
)
from passsword.levels import Level


@pytest.fixture
def evaluator():
    return PasswordEvaluator()


# --- level by length (layer 1) -------------------------------------------


@pytest.mark.parametrize(
    ("length", "expected"),
    [
        (1, Level.WEAK),
        (MIN_LENGTH_MEDIUM - 1, Level.WEAK),
        (MIN_LENGTH_MEDIUM, Level.MEDIUM),
        (MIN_LENGTH_STRONG - 1, Level.MEDIUM),
        (MIN_LENGTH_STRONG, Level.STRONG),
        (30, Level.STRONG),
    ],
)
def test_level_by_length(evaluator, length, expected):
    assessment = evaluator.evaluate("a" * length)
    assert assessment.level == expected


# --- result shape ---------------------------------------------------------


def test_returns_an_assessment(evaluator):
    assert isinstance(evaluator.evaluate("abcdefgh"), Assessment)


@pytest.mark.parametrize("length", [3, MIN_LENGTH_MEDIUM, MIN_LENGTH_STRONG])
def test_reasons_is_a_non_empty_tuple(evaluator, length):
    assessment = evaluator.evaluate("a" * length)
    assert isinstance(assessment.reasons, tuple)
    assert len(assessment.reasons) >= 1
    assert all(isinstance(reason, str) for reason in assessment.reasons)


@pytest.mark.parametrize("length", [3, MIN_LENGTH_MEDIUM + 1])
def test_weak_and_medium_reasons_mention_the_length(evaluator, length):
    # Assumes the message includes the password length (it does today).
    assessment = evaluator.evaluate("a" * length)
    assert str(length) in " ".join(assessment.reasons)


def test_assessment_is_immutable(evaluator):
    assessment = evaluator.evaluate("abcdefgh")
    with pytest.raises(dataclasses.FrozenInstanceError):
        assessment.level = Level.STRONG


# --- errors ---------------------------------------------------------------


def test_empty_password_raises(evaluator):
    with pytest.raises(ValueError):
        evaluator.evaluate("")


# --- levels and evaluator behavior -----------------------------------------


def test_levels_are_ordered():
    assert Level.WEAK < Level.MEDIUM < Level.STRONG


def test_evaluator_keeps_no_state_between_calls(evaluator):
    first = evaluator.evaluate("a" * MIN_LENGTH_STRONG)
    second = evaluator.evaluate("a")
    assert first.level == Level.STRONG
    assert second.level == Level.WEAK
