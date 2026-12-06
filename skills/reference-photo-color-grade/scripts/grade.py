"""Apply visually chosen reference-color profiles without changing image geometry."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

LUMA = np.array([0.21, 0.72, 0.07], dtype=np.float32)
HUES = {"red": 0.0, "yellow": 1 / 6, "green": 1 / 3,
        "cyan": 0.5, "blue": 2 / 3, "magenta": 5 / 6}


def hue_of(rgb):
    maximum, minimum = rgb.max(axis=-1), rgb.min(axis=-1)
    delta = maximum - minimum
    safe = np.maximum(delta, 1e-8)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.where(maximum == r, ((g - b) / safe) % 6,
                   np.where(maximum == g, (b - r) / safe + 2,
                            (r - g) / safe + 4)) / 6
    return hue, delta / np.maximum(maximum, 1e-8)


def validate(profile):
    curve = np.asarray(profile.get("tone_curve", [[0, 0], [1, 1]]), dtype=np.float32)
    if (curve.ndim != 2 or curve.shape[1] != 2 or len(curve) < 2
            or not np.isfinite(curve).all()
            or not np.all(np.diff(curve[:, 0]) > 0)
            or not np.all(np.diff(curve[:, 1]) >= 0)
            or not np.all((curve >= 0) & (curve <= 1))
            or curve[0, 0] != 0 or curve[-1, 0] != 1):
        raise ValueError("tone_curve must be ordered, monotone, and cover 0..1")
    if not -3 <= float(profile.get("exposure_ev", 0)) <= 3:
        raise ValueError("exposure_ev must be within -3..3")
    if not 0 <= float(profile.get("saturation", 1)) <= 2:
        raise ValueError("saturation must be within 0..2")
    if not 0 <= float(profile.get("strength", 1)) <= 1:
        raise ValueError("strength must be within 0..1")
    for key in ("shadow_tint", "highlight_tint"):
        tint = np.asarray(profile.get(key, [0, 0, 0]), dtype=np.float32)
        if tint.shape != (3,) or not np.isfinite(tint).all() or np.any(np.abs(tint) > 0.1):
            raise ValueError(key + " must contain three finite offsets within -0.1..0.1")
    for key, value in profile.get("selective_saturation", {}).items():
        if key not in HUES or not -1 <= float(value) <= 1:
            raise ValueError("invalid selective saturation")
    return curve


def transform(rgb, profile, curve):
    original = rgb
    ev = float(profile.get("exposure_ev", 0))
    if ev:
        linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        linear = np.clip(linear * 2 ** ev, 0, 1)
        rgb = np.where(linear <= 0.0031308, linear * 12.92,
                       1.055 * linear ** (1 / 2.4) - 0.055)
    y = rgb @ LUMA
    target = np.interp(y, curve[:, 0], curve[:, 1]).astype(np.float32)
    gain = np.divide(target, y, out=np.ones_like(y), where=y > 1e-8)
    rgb = rgb * gain[..., None]
    rgb = rgb / np.maximum(1, rgb.max(axis=-1, keepdims=True))
    hue, chroma = hue_of(np.clip(rgb, 0, 1))
    saturation = np.full(y.shape, float(profile.get("saturation", 1)), dtype=np.float32)
    for key, amount in profile.get("selective_saturation", {}).items():
        distance = np.abs(hue - HUES[key])
        distance = np.minimum(distance, 1 - distance)
        saturation += float(amount) * np.exp(-0.5 * (distance / 0.075) ** 2) * np.clip(chroma / 0.15, 0, 1)
    y = rgb @ LUMA
    rgb = y[..., None] + (rgb - y[..., None]) * np.clip(saturation, 0, 2)[..., None]
    # Weighting vanishes at pure black and white to preserve neutral endpoints.
    shadows = 4 * y * (1 - y) ** 3
    highlights = 4 * y ** 3 * (1 - y)
    rgb += shadows[..., None] * np.asarray(profile.get("shadow_tint", [0, 0, 0]), dtype=np.float32)
    rgb += highlights[..., None] * np.asarray(profile.get("highlight_tint", [0, 0, 0]), dtype=np.float32)
    strength = float(profile.get("strength", 1))
    return np.clip(original * (1 - strength) + np.clip(rgb, 0, 1) * strength, 0, 1)


def apply(plan):
    source, output = Path(plan["source"]), Path(plan["output"])
    if not source.is_absolute() or not output.is_absolute():
        raise ValueError("Use absolute paths")
    if source.resolve() == output.resolve() or output.exists():
        raise ValueError("Choose a new output file, never overwrite")
    if output.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        raise ValueError("Output must be PNG or JPEG")
    profile = plan.get("profile", {})
    curve = validate(profile)
    with Image.open(source) as raw:
        if getattr(raw, "n_frames", 1) > 1:
            raise ValueError("Animated images are not supported")
        icc = raw.info.get("icc_profile")
        image = ImageOps.exif_transpose(raw)
        alpha = image.convert("RGBA").getchannel("A") if "A" in image.getbands() or "transparency" in image.info else None
        image = image.convert("RGB")
    width, height = image.size
    result = Image.new("RGB", image.size)
    for top in range(0, height, 256):
        box = (0, top, width, min(top + 256, height))
        rgb = np.asarray(image.crop(box), dtype=np.float32) / 255
        rgb = transform(rgb, profile, curve)
        result.paste(Image.fromarray(np.rint(rgb * 255).astype(np.uint8)), (0, top))
    if alpha is not None:
        if output.suffix.lower() != ".png":
            raise ValueError("Use PNG to preserve transparency")
        result.putalpha(alpha)
    output.parent.mkdir(parents=True, exist_ok=True)
    options = {"icc_profile": icc} if icc else {}
    with output.open("xb") as stream:
        try:
            if output.suffix.lower() == ".png":
                result.save(stream, format="PNG", compress_level=3, **options)
            else:
                result.save(stream, format="JPEG", quality=97, subsampling=0, **options)
        except Exception:
            stream.close()
            output.unlink()
            raise
    print(f"OK {output} {width}x{height}", flush=True)


def main():
    plans = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
    if not isinstance(plans, list):
        raise ValueError("Plan must be a JSON array")
    failures = 0
    for plan in plans:
        try:
            apply(plan)
        except Exception as error:
            print(f"SKIP {plan.get('source')}: {error}", file=sys.stderr)
            failures += 1
    return bool(failures)


if __name__ == "__main__":
    sys.exit(main())
