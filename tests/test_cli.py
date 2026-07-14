import pytest

from rotation_toolkit.cli import run


def test_cli_converts_degrees_to_wxyz_quaternion() -> None:
    result = run(["to-quaternion", "0", "0", "90", "--degrees"])
    assert result["ordering"] == "wxyz"
    assert result["quaternion"] == pytest.approx((0.70710678, 0, 0, 0.70710678), abs=1e-7)


def test_cli_converts_quaternion_to_degrees() -> None:
    result = run(["to-euler", "0.70710678", "0", "0", "0.70710678", "--degrees"])
    assert result["order"] == "XYZ"
    assert result["euler"] == pytest.approx((0, 0, 90), abs=1e-6)
