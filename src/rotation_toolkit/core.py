"""Dependency-free rotation math.

Euler angles are intrinsic XYZ rotations in radians. Quaternions use Blender's
public WXYZ ordering. Conversion near gimbal lock is deterministic, although
multiple Euler triples can describe the same orientation.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import acos, asin, atan2, cos, copysign, isfinite, sin, sqrt
from typing import Iterable


_EPSILON = 1e-12


@dataclass(frozen=True, slots=True)
class EulerXYZ:
    x: float
    y: float
    z: float

    def __post_init__(self) -> None:
        _require_finite((self.x, self.y, self.z))

    def as_tuple(self) -> tuple[float, float, float]:
        return (self.x, self.y, self.z)


@dataclass(frozen=True, slots=True)
class Quaternion:
    w: float
    x: float
    y: float
    z: float

    def __post_init__(self) -> None:
        _require_finite((self.w, self.x, self.y, self.z))

    def as_tuple(self) -> tuple[float, float, float, float]:
        return (self.w, self.x, self.y, self.z)

    def magnitude(self) -> float:
        return sqrt(self.w * self.w + self.x * self.x + self.y * self.y + self.z * self.z)

    def normalized(self) -> Quaternion:
        magnitude = self.magnitude()
        if magnitude < _EPSILON:
            raise ValueError("A zero-length quaternion has no orientation.")
        return Quaternion(self.w / magnitude, self.x / magnitude, self.y / magnitude, self.z / magnitude)

    def conjugate(self) -> Quaternion:
        return Quaternion(self.w, -self.x, -self.y, -self.z)

    def __mul__(self, other: Quaternion) -> Quaternion:
        return Quaternion(
            self.w * other.w - self.x * other.x - self.y * other.y - self.z * other.z,
            self.w * other.x + self.x * other.w + self.y * other.z - self.z * other.y,
            self.w * other.y - self.x * other.z + self.y * other.w + self.z * other.x,
            self.w * other.z + self.x * other.y - self.y * other.x + self.z * other.w,
        )


def _require_finite(values: Iterable[float]) -> None:
    if not all(isfinite(value) for value in values):
        raise ValueError("Rotation values must be finite numbers.")


def euler_xyz_to_quaternion(euler: EulerXYZ) -> Quaternion:
    """Convert intrinsic XYZ Euler radians to a normalized WXYZ quaternion."""

    cx, sx = cos(euler.x / 2.0), sin(euler.x / 2.0)
    cy, sy = cos(euler.y / 2.0), sin(euler.y / 2.0)
    cz, sz = cos(euler.z / 2.0), sin(euler.z / 2.0)
    return Quaternion(
        cx * cy * cz + sx * sy * sz,
        sx * cy * cz - cx * sy * sz,
        cx * sy * cz + sx * cy * sz,
        cx * cy * sz - sx * sy * cz,
    ).normalized()


def quaternion_to_euler_xyz(quaternion: Quaternion) -> EulerXYZ:
    """Convert a WXYZ quaternion to one deterministic intrinsic XYZ Euler triple."""

    q = quaternion.normalized()

    x_numerator = 2.0 * (q.w * q.x + q.y * q.z)
    x_denominator = 1.0 - 2.0 * (q.x * q.x + q.y * q.y)
    x = atan2(x_numerator, x_denominator)

    y_sine = 2.0 * (q.w * q.y - q.z * q.x)
    y = copysign(1.5707963267948966, y_sine) if abs(y_sine) >= 1.0 else asin(y_sine)

    z_numerator = 2.0 * (q.w * q.z + q.x * q.y)
    z_denominator = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)
    z = atan2(z_numerator, z_denominator)

    return EulerXYZ(x, y, z)


def rotate_vector(quaternion: Quaternion, vector: tuple[float, float, float]) -> tuple[float, float, float]:
    """Rotate a 3D vector without constructing a matrix."""

    _require_finite(vector)
    q = quaternion.normalized()
    rotated = q * Quaternion(0.0, *vector) * q.conjugate()
    return (rotated.x, rotated.y, rotated.z)


def slerp(start: Quaternion, end: Quaternion, amount: float) -> Quaternion:
    """Shortest-path spherical interpolation with amount clamped to [0, 1]."""

    amount = max(0.0, min(1.0, amount))
    left = start.normalized()
    right = end.normalized()
    dot = sum(a * b for a, b in zip(left.as_tuple(), right.as_tuple(), strict=True))

    if dot < 0.0:
        right = Quaternion(-right.w, -right.x, -right.y, -right.z)
        dot = -dot

    if dot > 0.9995:
        values = tuple(a + amount * (b - a) for a, b in zip(left.as_tuple(), right.as_tuple(), strict=True))
        return Quaternion(*values).normalized()

    angle = acos(max(-1.0, min(1.0, dot)))
    weight_start = sin((1.0 - amount) * angle) / sin(angle)
    weight_end = sin(amount * angle) / sin(angle)
    values = tuple(
        weight_start * a + weight_end * b
        for a, b in zip(left.as_tuple(), right.as_tuple(), strict=True)
    )
    return Quaternion(*values).normalized()
