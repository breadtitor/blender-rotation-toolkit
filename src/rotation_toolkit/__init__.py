"""Rotation conversion primitives using Blender-friendly WXYZ quaternions."""

from .core import (
    EulerXYZ,
    Quaternion,
    euler_xyz_to_quaternion,
    quaternion_to_euler_xyz,
    rotate_vector,
    slerp,
)

__all__ = [
    "EulerXYZ",
    "Quaternion",
    "euler_xyz_to_quaternion",
    "quaternion_to_euler_xyz",
    "rotate_vector",
    "slerp",
]
