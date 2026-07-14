"""Command-line interface for rotation conversion."""

from __future__ import annotations

import argparse
import json
from math import degrees, radians
from typing import Sequence

from .core import EulerXYZ, Quaternion, euler_xyz_to_quaternion, quaternion_to_euler_xyz


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Convert XYZ Euler angles and WXYZ quaternions.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    to_quaternion = subparsers.add_parser("to-quaternion", help="Convert XYZ Euler angles.")
    to_quaternion.add_argument("x", type=float)
    to_quaternion.add_argument("y", type=float)
    to_quaternion.add_argument("z", type=float)
    to_quaternion.add_argument("--degrees", action="store_true", help="Treat input as degrees.")

    to_euler = subparsers.add_parser("to-euler", help="Convert a WXYZ quaternion.")
    to_euler.add_argument("w", type=float)
    to_euler.add_argument("x", type=float)
    to_euler.add_argument("y", type=float)
    to_euler.add_argument("z", type=float)
    to_euler.add_argument("--degrees", action="store_true", help="Print output in degrees.")
    return parser


def run(arguments: Sequence[str] | None = None) -> dict[str, object]:
    options = build_parser().parse_args(arguments)
    if options.command == "to-quaternion":
        values = (options.x, options.y, options.z)
        if options.degrees:
            values = tuple(radians(value) for value in values)
        quaternion = euler_xyz_to_quaternion(EulerXYZ(*values))
        return {"ordering": "wxyz", "quaternion": quaternion.as_tuple()}

    euler = quaternion_to_euler_xyz(Quaternion(options.w, options.x, options.y, options.z))
    values = euler.as_tuple()
    if options.degrees:
        values = tuple(degrees(value) for value in values)
    return {"order": "XYZ", "unit": "degrees" if options.degrees else "radians", "euler": values}


def main() -> None:
    print(json.dumps(run(), indent=2))


if __name__ == "__main__":
    main()
