# 3×3 Image Filter (Flask + HTML/CSS/JS)

A minimal starter that lets you upload an image, enter your own 3×3 kernel, and apply it on the server using Flask, NumPy, and Pillow.

## Quickstart

```bash
# 1) Create & activate a virtual environment (recommended)
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# 2) Install dependencies
pip install -r requirements.txt

# 3) Run the app
python app.py
# then open http://127.0.0.1:5000 in your browser
```

## How it works

- Frontend: simple HTML form with 9 number inputs for the 3×3 kernel.
- Backend: Flask endpoint `/api/convolve` accepts the image and the kernel.
- We convolve the kernel with your image channel‑wise (RGB kept), zero padding, and clip to [0,255].
- Optionally, check "Normalize kernel" to scale coefficients so their sum = 1 (if sum ≠ 0). This is handy for blur kernels.

## Example kernels

- **Sharpen**: `0, -1, 0, -1, 5, -1, 0, -1, 0`
- **Edge detect**: `-1, -1, -1, -1, 8, -1, -1, -1, -1`
- **Box blur** (check *Normalize*): `1, 1, 1, 1, 1, 1, 1, 1, 1`
- **Gaussian-ish blur** (check *Normalize*): `1, 2, 1, 2, 4, 2, 1, 2, 1`

## Notes

- Works with RGB and grayscale images; preserves alpha channel if present (alpha is not filtered).
- This is a learning-friendly implementation; for speed, consider SciPy or OpenCV later.
