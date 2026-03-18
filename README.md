# Image Reducer

A Python CLI tool that reduces image file sizes by resizing and lowering quality. Original images are preserved; reduced copies are saved to a timestamped output folder.

## Features

- **Target max file size** – Specify a limit in megabytes; images are reduced until they fit
- **Quality & resize** – Automatically lowers JPEG quality and scales down dimensions as needed
- **Original preservation** – Source images are never modified; outputs go to `reduced_YYYYMMDD_HHMMSS/`
- **Optional filter** – Use regex to process only matching filenames
- **Formats** – Supports JPG, PNG, WebP, BMP, TIFF (output is always JPEG)

## Requirements

- Python 3.10+
- Pillow

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/image_reducer.git
cd image_reducer
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Or install as a package (adds `reduce-images` command):

```bash
pip install .
```

## Usage

```bash
python reduce_images.py <folder> <max_filesize_mb> [--filter REGEX]
# or, if installed: reduce-images <folder> <max_filesize_mb> [--filter REGEX]
```

| Argument | Description |
|----------|-------------|
| `folder` | Directory containing images to reduce |
| `max_filesize` | Maximum file size in megabytes (e.g. `0.5` for 500 KB) |
| `--filter`, `-f` | Optional regex to filter filenames |

### Examples

```bash
# Reduce all images to max 1 MB
python reduce_images.py ./photos 1

# Max 500 KB, only .jpg files
python reduce_images.py ./photos 0.5 --filter ".*\.jpg$"

# Only files with "screenshot" in the name
python reduce_images.py ./photos 0.25 -f "screenshot"
```

## Output

Reduced images are saved to a subfolder inside the source directory:

```
photos/
├── original1.png
├── original2.jpg
└── reduced_20250318_143022/
    ├── original1.jpg
    └── original2.jpg
```

## License

MIT
