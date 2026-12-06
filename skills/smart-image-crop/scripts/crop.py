"""Apply visually selected crop plans to static images."""
import json
import sys
from math import ceil, floor
from pathlib import Path

from PIL import Image, ImageOps


def usable_box(mask):
    """Find a centered rectangle inside the rotated source footprint."""
    width, height = mask.size
    limit = max(width, height)
    low, high = 0, limit
    while low < high:
        step = (low + high + 1) // 2
        box_width = max(1, width * step // limit)
        box_height = max(1, height * step // limit)
        left = (width - box_width) // 2
        top = (height - box_height) // 2
        box = (left, top, left + box_width, top + box_height)
        if mask.crop(box).getextrema()[0] == 255:
            low = step
        else:
            high = step - 1
    box_width = max(1, width * low // limit)
    box_height = max(1, height * low // limit)
    left = (width - box_width) // 2
    top = (height - box_height) // 2
    return left, top, left + box_width, top + box_height


def crop_start(start, end, size, desired, protect_start, protect_end):
    low, high = start, end - size
    keep_low = max(low, protect_end - size)
    keep_high = min(high, protect_start)
    if keep_low <= keep_high:
        return min(max(desired, keep_low), keep_high)
    return min(max(desired, low), high)


def apply(plan):
    source, output = Path(plan["source"]), Path(plan["output"])
    if output.suffix.lower() != ".png" or source.resolve() == output.resolve():
        raise ValueError("Choose a distinct .png output path")
    ratio_x, ratio_y = plan["ratio"]
    if (ratio_x, ratio_y) not in {(16, 9), (9, 16)}:
        raise ValueError("Ratio must be [16, 9] or [9, 16]")
    angle = plan.get("angle", 0)
    with Image.open(source) as original:
        if getattr(original, "n_frames", 1) > 1:
            raise ValueError("Multi-frame image")
        image = ImageOps.exif_transpose(original)
        profile = image.info.get("icc_profile")
        mode = "RGBA" if "A" in image.getbands() or "transparency" in image.info else "RGB"
        image = image.convert(mode)
    mask = Image.new("L", image.size, 255).rotate(angle, expand=True)
    image = image.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    left, top, right, bottom = usable_box(mask)
    scale = min((right - left) // ratio_x, (bottom - top) // ratio_y)
    if scale < 1:
        raise ValueError("Image too small for the chosen ratio")
    crop_width, crop_height = scale * ratio_x, scale * ratio_y
    focus_x, focus_y = plan.get("focus", (0.5, 0.5))
    place_x, place_y = plan.get("placement", (0.5, 0.5))
    width, height = image.size
    protect = plan.get("protect")
    x1, y1, x2, y2 = protect or (1, 1, 0, 0)
    x = crop_start(left, right, crop_width, round(focus_x * width - place_x * crop_width),
                   floor(x1 * width), ceil(x2 * width))
    y = crop_start(top, bottom, crop_height, round(focus_y * height - place_y * crop_height),
                   floor(y1 * height), ceil(y2 * height))
    if protect and not (x <= x1 * width and y <= y1 * height
                        and x + crop_width >= x2 * width and y + crop_height >= y2 * height):
        print(f"REVIEW {source}: crop clips the protected area")
    result = image.crop((x, y, x + crop_width, y + crop_height))
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        try:
            result.save(stream, format="PNG", icc_profile=profile)
        except Exception:
            stream.close()
            output.unlink()
            raise
    print(f"OK {output} {crop_width}x{crop_height}")


def main():
    plans = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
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

