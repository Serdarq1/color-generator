import cv2
import numpy as np
import os
from flask import Flask, render_template, request, flash, redirect
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["SECRET_KEY"] = "şwlmefsgdptme4r23pqo"
UPLOAD_FOLDER = os.path.join(app.root_path, "static", "uploads")
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSION = {"png", "jpg", "jpeg"}

@app.route('/', methods=["POST", "GET"])
def index():
    if request.method == "GET":
        return render_template('./index.html')
    else:
        if 'file' not in request.files:
            flash('No file part.')
            return redirect('/')
        file = request.files['file']
        if file.filename == '':
            flash('No file selected.')
            return redirect('/')
        if file:
            filename = secure_filename(file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(save_path)

            img = cv2.imread(save_path)
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

            pixels = img_rgb.reshape(-1, 3)

            step = 32 
            pixels_q = (pixels // step) * step

            uniq, counts = np.unique(pixels_q, axis=0, return_counts=True)

            sorted_idx = np.argsort(-counts)
            uniq = uniq[sorted_idx]
            counts = counts[sorted_idx]

            top_colors = []
            total = pixels.shape[0]
            for color, cnt in zip(uniq[:5], counts[:5]):
                hex_val = '#%02x%02x%02x' % tuple(color)
                pct = round((cnt / total) * 100, 2)
                top_colors.append({"hex": hex_val, "percent": pct})

            return render_template(
                './index.html',
                uploaded_img=filename,
                colors=top_colors
            )

if __name__ == "__main__":
    app.run(debug=True)
