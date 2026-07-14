from math import isclose, pi

import pytest

from rotation_toolkit import (
    EulerXYZ,
    Quaternion,
    euler_xyz_to_quaternion,
    quaternion_to_euler_xyz,
    rotate_vector,
    slerp,
)


def assert_quaternion_equivalent(left: Quaternion, right: Quaternion, tolerance: float = 1e-9) -> None:
    direct = all(isclose(a, b, abs_tol=tolerance) for a, b in zip(left.as_tuple(), right.as_tuple(), strict=True))
    negated = all(isclose(a, -b, abs_tol=tolerance) for a, b in zip(left.as_tuple(), right.as_tuple(), strict=True))
    assert direct or negated


@pytest.mark.parametrize(
    "angles",
    [EulerXYZ(0, 0, 0), EulerXYZ(pi / 2, 0, 0), EulerXYZ(0.4, -0.7, 1.2), EulerXYZ(-1.0, 0.2, -2.4)],
)
def test_round_trip_preserves_orientation(angles: EulerXYZ) -> None:
    original = euler_xyz_to_quaternion(angles)
    recovered = euler_xyz_to_quaternion(quaternion_to_euler_xyz(original))
    assert_quaternion_equivalent(original, recovered)


def test_normalizes_input_quaternion() -> None:
    assert quaternion_to_euler_xyz(Quaternion(2, 0, 0, 0)) == EulerXYZ(0, 0, 0)


def test_rejects_zero_quaternion() -> None:
    with pytest.raises(ValueError, match="zero-length"):
        Quaternion(0, 0, 0, 0).normalized()


def test_rejects_non_finite_values() -> None:
    with pytest.raises(ValueError, match="finite"):
        EulerXYZ(float("nan"), 0, 0)


def test_rotates_vector_around_z() -> None:
    rotated = rotate_vector(euler_xyz_to_quaternion(EulerXYZ(0, 0, pi / 2)), (1, 0, 0))
    assert rotated == pytest.approx((0, 1, 0), abs=1e-9)


def test_slerp_uses_shortest_path_and_clamps() -> None:
    start = Quaternion(1, 0, 0, 0)
    end = euler_xyz_to_quaternion(EulerXYZ(0, 0, pi))
    midpoint = slerp(start, end, 0.5)
    assert rotate_vector(midpoint, (1, 0, 0)) == pytest.approx((0, 1, 0), abs=1e-9)
    assert_quaternion_equivalent(slerp(start, end, -1), start)
    assert_quaternion_equivalent(slerp(start, end, 2), end)
