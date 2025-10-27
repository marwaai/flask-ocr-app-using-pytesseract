import uuid
import json
import pytesseract
from PIL import Image
import io
import os
from flask import Flask, request, jsonify

# ✅ Configure Tesseract (Arabic + English)
pytesseract.pytesseract.tesseract_cmd = r"/usr/bin/tesseract"
OCR_LANG = "ara+eng"

# ✅ Max file size = 5MB
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

app = Flask(__name__)

@app.route('/ocr', methods=['POST'])
def ocr_api():
    if 'image' not in request.files:
        return jsonify({"error": "No image provided"}), 400
    
    file = request.files['image']

    # ✅ Check file size limit
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    if file_size > MAX_FILE_SIZE:
        return jsonify({"error": "Image too large. Max 5MB allowed"}), 413

    file.seek(0)

    # ✅ Read uploaded image
    try:
        img = Image.open(file.stream)
    except:
        return jsonify({"error": "Invalid image format"}), 400

    # ✅ OCR with bounding boxes
    data = pytesseract.image_to_data(img, lang=OCR_LANG, output_type=pytesseract.Output.DICT)

    od = []
    n_boxes = len(data['text'])

    for i in range(n_boxes):
        word = data['text'][i]
        if word.strip() != "":
            od.append({
                "word": word,
                "x": int(data['left'][i]),
                "y": int(data['top'][i]),
                "w": int(data['width'][i]),
                "h": int(data['height'][i])
            })

    # ✅ Save response JSON using uuid
    filename = f"{uuid.uuid4()}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(od, f, ensure_ascii=False)

    return jsonify({
        "status": "success",
        "results": od,
        "file": filename
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
