# Blender Rotation Toolkit

A dependency-free Python library for converting Blender-friendly WXYZ quaternions and intrinsic XYZ Euler angles, plus an optional Blender UI adapter.

The math core runs outside Blender, which makes rotation behavior testable in CI and reusable in animation-cleanup scripts.

## Why this exists

Animation and retargeting tools often disagree about rotation representation and component order. A raw tuple may mean WXYZ in Blender but XYZW in another tool, while Euler angles introduce wrapping and gimbal-lock ambiguity. This project makes those assumptions explicit and validates inputs before conversion.

## Features

- Immutable `Quaternion` and `EulerXYZ` value types.
- Euler-to-quaternion and quaternion-to-Euler conversion.
- Normalization and rejection of zero or non-finite rotations.
- Vector rotation and shortest-path spherical interpolation (`slerp`).
- JSON command-line output for pipeline automation.
- Optional Blender sidebar actions that preserve object orientation while switching representation.
- Pytest and Ruff checks across supported Python versions.

## Install and use

```bash
python -m pip install -e ".[dev]"
rotation-convert to-quaternion 0 0 90 --degrees
rotation-convert to-euler 0.70710678 0 0 0.70710678 --degrees
pytest -q
```

Library example:

```python
from math import radians
from rotation_toolkit import EulerXYZ, euler_xyz_to_quaternion

orientation = euler_xyz_to_quaternion(EulerXYZ(0, 0, radians(90)))
print(orientation.as_tuple())  # WXYZ ordering
```

## Blender adapter

1. Install the Python package into Blender's bundled Python environment.
2. Zip or select the `blender_addon` folder in Blender's add-on preferences.
3. Open **View3D → Sidebar → Rotation**.

The two operators use Blender's own `mathutils` conversion for scene objects. The dependency-free core is used for external pipelines and automated tests.

## Rotation conventions

- Quaternion component order: **WXYZ**.
- Euler rotation order: intrinsic **XYZ**.
- Angle unit: radians unless `--degrees` is supplied.
- `q` and `-q` represent the same orientation; tests account for this equivalence.
- Near gimbal lock, the returned Euler triple is deterministic but not necessarily identical to the input triple.

## My contributions

- Implemented and documented the conversion primitives and input invariants.
- Separated Blender integration from the testable math core.
- Added a pipeline-friendly CLI, interpolation/vector helpers, and edge-case tests.
- Documented ordering, units, quaternion sign equivalence, and gimbal-lock limitations.

## Scope

The current version intentionally supports one clearly documented Euler order. Additional orders should be added only with Blender reference fixtures, because silently applying the wrong convention is worse than rejecting unsupported input.
