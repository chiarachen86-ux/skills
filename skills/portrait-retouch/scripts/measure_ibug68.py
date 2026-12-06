#!/usr/bin/env python3
"""Measure identity-neutral geometry from an iBUG/Dlib 68-point .pts file."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Iterable, Sequence


Point = tuple[float, float]


def distance(a: Point, b: Point) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def mean_point(points: Iterable[Point]) -> Point:
    values = list(points)
    return (
        sum(point[0] for point in values) / len(values),
        sum(point[1] for point in values) / len(values),
    )


def polygon_area(points: Sequence[Point]) -> float:
    return abs(
        sum(
            points[index][0] * points[(index + 1) % len(points)][1]
            - points[(index + 1) % len(points)][0] * points[index][1]
            for index in range(len(points))
        )
    ) / 2.0


def percent_delta(first: float, second: float) -> float:
    """Return first relative to second; positive means first is larger."""
    if second == 0:
        return 0.0
    return (first / second - 1.0) * 100.0


def read_pts(path: Path) -> list[Point]:
    points: list[Point] = []
    declared_count: int | None = None
    inside = False

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if line.startswith("n_points"):
            declared_count = int(line.split(":", 1)[1].strip())
        elif line == "{":
            inside = True
        elif line == "}":
            inside = False
        elif inside and line:
            pieces = line.replace(",", " ").split()
            if len(pieces) >= 2:
                points.append((float(pieces[0]), float(pieces[1])))

    if declared_count is not None and declared_count != len(points):
        raise ValueError(
            f"Declared {declared_count} points but parsed {len(points)} from {path}"
        )
    if len(points) != 68:
        raise ValueError(f"Expected 68 landmarks, found {len(points)} in {path}")
    return points


def eye_metrics(points: Sequence[Point], indices: Sequence[int]) -> dict[str, float | list[float]]:
    eye = [points[index] for index in indices]
    width = distance(eye[0], eye[3])
    height = (distance(eye[1], eye[5]) + distance(eye[2], eye[4])) / 2.0
    axis_degrees = math.degrees(
        math.atan2(eye[3][1] - eye[0][1], eye[3][0] - eye[0][0])
    )
    centre = mean_point(eye)
    return {
        "width_px": width,
        "height_px": height,
        "height_width_ratio": height / width if width else 0.0,
        "aperture_area_px2": polygon_area(eye),
        "axis_degrees": axis_degrees,
        "centre": [centre[0], centre[1]],
    }


def build_report(
    points: Sequence[Point], image_width: int | None, image_height: int | None
) -> dict[str, object]:
    image_left_eye = eye_metrics(points, [36, 37, 38, 39, 40, 41])
    image_right_eye = eye_metrics(points, [42, 43, 44, 45, 46, 47])

    left_centre = tuple(image_left_eye["centre"])
    right_centre = tuple(image_right_eye["centre"])
    face_width = distance(points[0], points[16])

    midline_indices = [8, 27, 30, 33, 51, 57]
    centre_x = sum(points[index][0] for index in midline_indices) / len(midline_indices)

    jaw_pairs = []
    for image_left_index, image_right_index in zip(range(0, 8), range(16, 8, -1)):
        left_radius = centre_x - points[image_left_index][0]
        right_radius = points[image_right_index][0] - centre_x
        mean_radius = (left_radius + right_radius) / 2.0
        jaw_pairs.append(
            {
                "indices": [image_left_index, image_right_index],
                "image_left_radius_px": left_radius,
                "image_right_radius_px": right_radius,
                "right_minus_left_px": right_radius - left_radius,
                "right_minus_left_percent_of_mean": (
                    (right_radius - left_radius) / mean_radius * 100.0
                    if mean_radius
                    else 0.0
                ),
                "halfway_correction_px_each_side": abs(right_radius - left_radius) / 2.0,
            }
        )

    eye_comparison = {
        "image_left_vs_image_right_width_percent": percent_delta(
            float(image_left_eye["width_px"]), float(image_right_eye["width_px"])
        ),
        "image_left_vs_image_right_height_percent": percent_delta(
            float(image_left_eye["height_px"]), float(image_right_eye["height_px"])
        ),
        "image_left_vs_image_right_ratio_percent": percent_delta(
            float(image_left_eye["height_width_ratio"]),
            float(image_right_eye["height_width_ratio"]),
        ),
        "image_left_vs_image_right_area_percent": percent_delta(
            float(image_left_eye["aperture_area_px2"]),
            float(image_right_eye["aperture_area_px2"]),
        ),
    }

    report: dict[str, object] = {
        "coordinate_convention": {
            "image_left_eye": "subject's right eye",
            "image_right_eye": "subject's left eye",
        },
        "image": {"width": image_width, "height": image_height},
        "face": {
            "bbox": {
                "x_min": min(point[0] for point in points),
                "y_min": min(point[1] for point in points),
                "x_max": max(point[0] for point in points),
                "y_max": max(point[1] for point in points),
            },
            "outer_jaw_width_px": face_width,
            "estimated_midline_x": centre_x,
            "jaw_pair_symmetry": jaw_pairs,
        },
        "eyes": {
            "image_left_subject_right": image_left_eye,
            "image_right_subject_left": image_right_eye,
            "interocular_centre_distance_px": distance(left_centre, right_centre),
            "comparison": eye_comparison,
        },
        "nose": {
            "width_31_to_35_px": distance(points[31], points[35]),
            "length_27_to_33_px": distance(points[27], points[33]),
            "tip_x": points[30][0],
            "base_centre_x": points[33][0],
        },
        "mouth": {
            "width_48_to_54_px": distance(points[48], points[54]),
            "corner_height_image_right_minus_left_px": points[54][1] - points[48][1],
            "upper_centre_x": points[51][0],
            "lower_centre_x": points[57][0],
        },
        "chin": {"centre_x": points[8][0], "nose_base_to_chin_px": distance(points[33], points[8])},
        "notes": [
            "Measurements describe this image, not permanent anatomy or attractiveness.",
            "Pose, expression, perspective, landmark error, and lighting can affect the result.",
            "Correct only part of an asymmetry and preserve identity anchors.",
        ],
    }

    if image_width:
        report["face"]["outer_jaw_width_percent_of_image"] = face_width / image_width * 100.0
    return report


def print_text_report(report: dict[str, object]) -> None:
    eyes = report["eyes"]
    left = eyes["image_left_subject_right"]
    right = eyes["image_right_subject_left"]
    comparison = eyes["comparison"]
    face = report["face"]

    print("Coordinate convention: image-left = subject's right")
    print(f"Outer jaw width: {face['outer_jaw_width_px']:.2f} px")
    print(
        "Image-left eye: "
        f"width {left['width_px']:.2f}, height {left['height_px']:.2f}, "
        f"area {left['aperture_area_px2']:.2f}, axis {left['axis_degrees']:.2f}°"
    )
    print(
        "Image-right eye: "
        f"width {right['width_px']:.2f}, height {right['height_px']:.2f}, "
        f"area {right['aperture_area_px2']:.2f}, axis {right['axis_degrees']:.2f}°"
    )
    print(
        "Image-left vs image-right: "
        f"width {comparison['image_left_vs_image_right_width_percent']:+.2f}%, "
        f"height {comparison['image_left_vs_image_right_height_percent']:+.2f}%, "
        f"area {comparison['image_left_vs_image_right_area_percent']:+.2f}%"
    )
    print("Jaw pairs (image-left index, image-right index, right-left px, halfway px):")
    for pair in face["jaw_pair_symmetry"]:
        print(
            f"  {tuple(pair['indices'])}: {pair['right_minus_left_px']:+.2f} px, "
            f"halfway {pair['halfway_correction_px_each_side']:.2f} px"
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Measure geometry from an iBUG/Dlib 68-point .pts landmark file."
    )
    parser.add_argument("pts", type=Path, help="Path to a 68-point .pts file")
    parser.add_argument("--image-width", type=int, default=None)
    parser.add_argument("--image-height", type=int, default=None)
    parser.add_argument("--json", action="store_true", help="Print JSON instead of text")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    report = build_report(read_pts(args.pts), args.image_width, args.image_height)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_text_report(report)


if __name__ == "__main__":
    main()
