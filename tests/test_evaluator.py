import dataclasses

import pytest

from passsword.evaluate import (
    MIN_LENGTH_MEDIUM,
    MIN_LENGTH_STRONG,
    Assessment,
    PasswordEvaluator,
)
from passsword.levels import Level

# Words the evaluator must use when it mentions a missing kind of character.
MISSING_KIND_WORDS = ("uppercase", "number", "symbol")


@pytest.fixture
def evaluator():
    return PasswordEvaluator()


def make_password(length):
    """Password with exactly `length` characters, mixing letters and digits.

    For length 1 it is just "a" (one kind). That's fine: variety can only
    lower a level, never raise it, so length 1 is WEAK either way.
    """
    return ("a1" * length)[:length]


# --- level by length ------------------------------------------------------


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
    assessment = evaluator.evaluate(make_password(length))
    assert assessment.level == expected


# --- level by variety (layer 2) -------------------------------------------


@pytest.mark.parametrize(
    ("password", "expected"),
    [
        ("abc", Level.WEAK),  # too short
        ("Ab1!", Level.WEAK),  # 4 kinds, but variety never promotes
        ("abcdefgh", Level.MEDIUM),  # length MEDIUM, 1 kind
        ("abcdefghijkl", Level.MEDIUM),  # length STRONG, capped: 1 kind
        ("ABCDEFGHIJKL", Level.MEDIUM),  # same, uppercase only
        ("123456789012", Level.MEDIUM),  # same, digits only
        ("!!!!!!!!!!!!", Level.MEDIUM),  # same, symbols only
        ("açaíaçaíaçaí", Level.MEDIUM),  # accented letters count as lowercase
        ("abcdefghijk1", Level.STRONG),  # 12 chars, 2 kinds
        ("abcdefghijk ", Level.STRONG),  # a space counts as a symbol
    ],
)
def test_level_by_variety(evaluator, password, expected):
    assessment = evaluator.evaluate(password)
    assert assessment.level == expected


@pytest.mark.parametrize("length", [1, 3, MIN_LENGTH_MEDIUM, MIN_LENGTH_STRONG, 30])
def test_variety_never_raises_the_level(evaluator, length):
    one_kind = evaluator.evaluate("a" * length)
    two_kinds = evaluator.evaluate(make_password(length))
    assert one_kind.level <= two_kinds.level


# --- reasons --------------------------------------------------------------


def test_reason_mentions_a_missing_kind_when_variety_limits_the_level(evaluator):
    assessment = evaluator.evaluate("abcdefghijkl")
    text = " ".join(assessment.reasons)
    assert any(word in text for word in MISSING_KIND_WORDS)


def test_no_variety_reason_when_nothing_limits_the_level(evaluator):
    assessment = evaluator.evaluate("abcdefghijk1")
    text = " ".join(assessment.reasons)
    assert not any(word in text for word in MISSING_KIND_WORDS)


@pytest.mark.parametrize("length", [3, MIN_LENGTH_MEDIUM, MIN_LENGTH_STRONG])
def test_reasons_is_a_non_empty_tuple(evaluator, length):
    assessment = evaluator.evaluate(make_password(length))
    assert isinstance(assessment.reasons, tuple)
    assert len(assessment.reasons) >= 1
    assert all(isinstance(reason, str) for reason in assessment.reasons)


@pytest.mark.parametrize("length", [3, MIN_LENGTH_MEDIUM + 1])
def test_weak_and_medium_reasons_mention_the_length(evaluator, length):
    # Assumes the message includes the password length (it does today).
    assessment = evaluator.evaluate(make_password(length))
    assert str(length) in " ".join(assessment.reasons)


# --- result shape ---------------------------------------------------------


def test_returns_an_assessment(evaluator):
    assert isinstance(evaluator.evaluate("abcdefgh"), Assessment)


def test_assessment_is_immutable(evaluator):
    assessment = evaluator.evaluate("abcdefgh")
    with pytest.raises(dataclasses.FrozenInstanceError):
        assessment.level = Level.STRONG


# --- errors ---------------------------------------------------------------


def test_empty_password_raises(evaluator):
    with pytest.raises(ValueError):
        evaluator.evaluate("")


# --- levels and evaluator behavior ----------------------------------------


def test_levels_are_ordered():
    assert Level.WEAK < Level.MEDIUM < Level.STRONG


def test_evaluator_keeps_no_state_between_calls(evaluator):
    first = evaluator.evaluate(make_password(MIN_LENGTH_STRONG))
    second = evaluator.evaluate("a")
    assert first.level == Level.STRONG
    assert second.level == Level.WEAK
