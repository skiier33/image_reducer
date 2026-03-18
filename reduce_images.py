"""Reduce image file sizes to meet a target max filesize."""

import argparse
import logging
import re
from datetime import datetime
from pathlib import Path

from PIL import Image

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}
DEFAULT_QUALITY = 85
MIN_QUALITY = 10
MIN_SCALE = 0.1


def get_image_files(folder: Path, pattern: str | None) -> list[Path]:
    """Collect image paths from folder, optionally filtered by regex.

    Args:
        folder: Directory to scan.
        pattern: Optional regex string to match filenames.

    Returns:
        List of paths to image files.
    """
    regex = re.compile(pattern) if pattern else None
    files: list[Path] = []
    for p in folder.iterdir():
        if not p.is_file() or p.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        if regex is not None and not regex.search(p.name):
            continue
        files.append(p)
    return files


def _ensure_rgb(img: Image.Image) -> Image.Image:
    """Convert image to RGB, handling transparency with white background."""
    if img.mode == "RGB":
        return img
    if img.mode in ("RGBA", "LA", "P"):
        background = Image.new("RGB", img.size, (255, 255, 255))
        if img.mode == "P":
            img = img.convert("RGBA")
        alpha = img.split()[-1] if img.mode in ("RGBA", "LA") else None
        background.paste(img, mask=alpha)
        return background
    return img.convert("RGB")


def reduce_image(
    path: Path,
    out_folder: Path,
    max_bytes: int,
    quality: int = DEFAULT_QUALITY,
    scale: float = 1.0,
) -> bool:
    """Reduce image file size by resizing and/or lowering quality.

    Args:
        path: Path to image file.
        out_folder: Folder to save reduced image.
        max_bytes: Target max file size in bytes.
        quality: JPEG/WebP quality (1-95).
        scale: Scale factor for dimensions (0.1-1.0).

    Returns:
        True if file was reduced and saved, False otherwise.
    """
    try:
        img = Image.open(path).copy()
    except OSError as e:
        logger.warning(f"Could not open {path}: {e}")
        return False

    img = _ensure_rgb(img)
    orig_size = path.stat().st_size
    if orig_size <= max_bytes:
        logger.info(f"Skipping {path.name} (already {orig_size} bytes <= {max_bytes})")
        return False

    w, h = img.size
    new_w = max(1, int(w * scale))
    new_h = max(1, int(h * scale))
    img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

    out_path = out_folder / path.with_suffix(".jpg").name
    q = quality
    while q >= MIN_QUALITY:
        img.save(out_path, "JPEG", quality=q, optimize=True)
        size = out_path.stat().st_size
        if size <= max_bytes:
            break
        q -= 10

    final_size = out_path.stat().st_size
    if final_size > max_bytes and scale > MIN_SCALE:
        new_scale = scale * 0.7
        return reduce_image(path, out_folder, max_bytes, quality=quality, scale=new_scale)

    if final_size > max_bytes:
        logger.warning(f"Could not reduce {path.name} below {max_bytes} bytes")
        return False

    logger.info(f"Reduced {path.name}: {orig_size} -> {final_size} bytes -> {out_path}")
    return True


def main() -> None:
    """Entry point for image reduction script."""
    parser = argparse.ArgumentParser(
        description="Reduce image file sizes to meet a target max filesize."
    )
    parser.add_argument(
        "folder",
        type=Path,
        help="Folder containing image files to reduce.",
    )
    parser.add_argument(
        "max_filesize",
        type=float,
        metavar="MB",
        help="Maximum file size in megabytes.",
    )
    parser.add_argument(
        "--filter",
        "-f",
        type=str,
        default=None,
        metavar="REGEX",
        help="Optional regex to filter filenames (e.g. '.*\\.jpg$').",
    )
    args = parser.parse_args()

    folder = args.folder.resolve()
    if not folder.is_dir():
        logger.error(f"Not a directory: {folder}")
        return

    max_bytes = int(args.max_filesize * 1024 * 1024)
    files = get_image_files(folder, args.filter)
    if not files:
        logger.warning(f"No matching images found in {folder}")
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_folder = folder / f"reduced_{timestamp}"
    out_folder.mkdir(parents=True, exist_ok=True)
    logger.info(f"Saving reduced images to {out_folder}")

    for p in files:
        reduce_image(p, out_folder, max_bytes)


if __name__ == "__main__":
    main()
