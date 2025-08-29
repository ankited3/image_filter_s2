from flask import Flask, render_template, request, jsonify, send_file
from PIL import Image
import io
import numpy as np

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

def convolve_image(img: Image.Image, kernel: np.ndarray) -> Image.Image:
    """
    Apply a 3x3 kernel to an image, channel-wise, with 'same' output size.
    Zero padding on borders. Kernel is expected shape (3,3).
    """
    if img.mode not in ["RGB", "RGBA", "L", "LA"]:
        img = img.convert("RGB")

    arr = np.array(img).astype(np.float32)
    # Handle grayscale and color images
    if arr.ndim == 2:
        arr = arr[:, :, None]  # H, W, 1

    H, W, C = arr.shape
    out = np.zeros_like(arr, dtype=np.float32)

    # Pad
    pad_h, pad_w = 1, 1
    padded = np.pad(arr, ((pad_h, pad_h), (pad_w, pad_w), (0, 0)), mode="constant", constant_values=0.0)

    # Flip kernel for true convolution (vs correlation)
    k = np.flipud(np.fliplr(kernel.astype(np.float32)))

    # Convolve
    for y in range(H):
        for x in range(W):
            region = padded[y:y+3, x:x+3, :]  # 3x3xC
            # Sum over spatial dims, keep channels
            out[y, x, :] = np.tensordot(region[:, :, :], k, axes=([0, 1], [0, 1]))

    # Clip & cast
    out = np.clip(out, 0, 255).astype(np.uint8)

    if out.shape[2] == 1:
        out = out[:, :, 0]  # back to 2D for grayscale

    # Preserve alpha if present by recombining
    if img.mode in ["RGBA", "LA"]:
        # Extract original alpha (without filtering)
        alpha = np.array(img.split()[-1])
        if out.ndim == 2:
            out_img = Image.fromarray(out, mode=img.mode[0])  # L
            out_img.putalpha(Image.fromarray(alpha))
        else:
            out_img = Image.fromarray(out, mode="RGB")
            out_img.putalpha(Image.fromarray(alpha))
        return out_img
    else:
        mode = "L" if out.ndim == 2 else "RGB"
        return Image.fromarray(out, mode=mode)

@app.post("/api/convolve")
def api_convolve():
    """
    Expects multipart/form-data with fields:
      - image: file
      - kernel: comma-separated 9 numbers (row-major), e.g. "0,-1,0,-1,5,-1,0,-1,0"
      - normalize (optional): "true" to normalize kernel to sum=1 (if sum != 0)
    Returns: processed image (PNG).
    """
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400
    image_file = request.files["image"]

    kernel_str = request.form.get("kernel", "")
    normalize = request.form.get("normalize", "false").lower() == "true"

    try:
        parts = [float(x.strip()) for x in kernel_str.split(",")]
        if len(parts) != 9:
            raise ValueError
    except Exception:
        return jsonify({"error": "Kernel must be 9 comma-separated numbers"}), 400

    kernel = np.array(parts, dtype=np.float32).reshape(3, 3)
    if normalize:
        s = kernel.sum()
        if abs(s) > 1e-9:
            kernel = kernel / s

    try:
        img = Image.open(image_file.stream)
        img.thumbnail((512, 512))
    except Exception:
        return jsonify({"error": "Invalid image file"}), 400

    out_img = convolve_image(img, kernel)

    buf = io.BytesIO()
    out_img.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png")
    
if __name__ == "__main__":
    # For development only
    app.run(host="0.0.0.0", port=5000, debug=True)
