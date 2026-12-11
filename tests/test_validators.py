"""Tests for validators.py."""

import pytest

from validators import (
    ValidationError,
    require_json_object,
    validate_body,
    validate_password,
    validate_title,
    validate_username,
)


def test_require_json_object_accepts_dict():
    assert require_json_object({"a": 1}) == {"a": 1}


@pytest.mark.parametrize("data", [None, [], "text", 5])
def test_require_json_object_rejects_other_types(data):
    with pytest.raises(ValidationError):
        require_json_object(data)


@pytest.mark.parametrize("value", ["abc", "alice", "a.b-c_1", "x" * 32])
def test_validate_username_accepts_valid(value):
    assert validate_username(value) == value


@pytest.mark.parametrize(
    "value", [123, "", "ab", "x" * 33, "has space", "ünïcode", "alice\n", "a;b"]
)
def test_validate_username_rejects_invalid(value):
    with pytest.raises(ValidationError):
        validate_username(value)


def test_missing_field_message_names_the_field():
    with pytest.raises(ValidationError, match="username is required"):
        validate_username(None)


@pytest.mark.parametrize("length", [8, 128])
def test_validate_password_accepts_allowed_lengths(length):
    assert validate_password("p" * length) == "p" * length


@pytest.mark.parametrize("value", [None, 12345678, "p" * 7, "p" * 129])
def test_validate_password_rejects_invalid(value):
    with pytest.raises(ValidationError):
        validate_password(value)


def test_validate_title_strips_whitespace():
    assert validate_title("  Shopping  ") == "Shopping"
    assert validate_title("t" * 200) == "t" * 200


@pytest.mark.parametrize("value", [None, 5, "", "   ", "t" * 201])
def test_validate_title_rejects_invalid(value):
    with pytest.raises(ValidationError):
        validate_title(value)


@pytest.mark.parametrize("value", ["", "milk and eggs", "b" * 10_000])
def test_validate_body_accepts_valid(value):
    assert validate_body(value) == value


@pytest.mark.parametrize("value", [None, 5, ["list"], "b" * 10_001])
def test_validate_body_rejects_invalid(value):
    with pytest.raises(ValidationError):
        validate_body(value)
