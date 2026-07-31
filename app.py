# from flask import Flask, render_template, request, jsonify, url_for, send_from_directory
# import base64, os, cv2, urllib.parse, hashlib, re, json
# from io import BytesIO
# from ultralytics import YOLO
# from PIL import Image
# from google import genai

# app = Flask(__name__)

# UPLOAD_FOLDER = "frames"
# STATIC_FOLDER = "static"
# THUMBNAIL_FOLDER = "thumbnails"
# VIDEO_EXTENSIONS = {".mp4", ".webm", ".mov", ".mkv"}
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)
# os.makedirs(THUMBNAIL_FOLDER, exist_ok=True)

# model = YOLO("yolov8x.pt")

# GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
# GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3-flash-preview").strip()
# if GEMINI_API_KEY:
#     os.environ.pop("GOOGLE_API_KEY", None)
# client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


# def get_video_thumbnail(name):
#     source_path = os.path.join(STATIC_FOLDER, name)
#     thumbnail_name = f"{os.path.splitext(name)[0]}.jpg"
#     thumbnail_path = os.path.join(THUMBNAIL_FOLDER, thumbnail_name)

#     if os.path.exists(thumbnail_path) and os.path.getmtime(thumbnail_path) >= os.path.getmtime(source_path):
#         return thumbnail_name

#     capture = cv2.VideoCapture(source_path)
#     if not capture.isOpened():
#         return None

#     frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
#     fps = capture.get(cv2.CAP_PROP_FPS)
#     preview_frame = max(0, min(frame_count - 1, int(fps * 1.5))) if frame_count > 0 and fps > 0 else 0
#     capture.set(cv2.CAP_PROP_POS_FRAMES, preview_frame)
#     success, frame = capture.read()
#     capture.release()

#     if not success:
#         return None

#     cv2.imwrite(thumbnail_path, frame, [cv2.IMWRITE_JPEG_QUALITY, 88])
#     return thumbnail_name


# def list_videos():
#     videos = []
#     if not os.path.isdir(STATIC_FOLDER):
#         return videos
#     for name in sorted(os.listdir(STATIC_FOLDER)):
#         ext = os.path.splitext(name)[1].lower()
#         if ext in VIDEO_EXTENSIONS:
#             label = os.path.splitext(name)[0].replace("_", " ").replace("-", " ").title()
#             videos.append({
#                 "filename": name,
#                 "label": label,
#                 "thumbnail": get_video_thumbnail(name),
#             })
#     return videos


# def crop_image_bytes(image_bytes, box):
#     pil = Image.open(BytesIO(image_bytes)).convert("RGB")
#     x1, y1, x2, y2 = map(int, box)
#     x1, y1 = max(0, x1), max(0, y1)
#     x2, y2 = min(pil.width, x2), min(pil.height, y2)
#     if x2 <= x1 or y2 <= y1:
#         return None
#     cropped = pil.crop((x1, y1, x2, y2))
#     buf = BytesIO()
#     cropped.save(buf, format="PNG")
#     return buf.getvalue()


# def crop_to_data_url(image_bytes, box):
#     cropped = crop_image_bytes(image_bytes, box)
#     if not cropped:
#         return None
#     b64 = base64.b64encode(cropped).decode("ascii")
#     return f"data:image/png;base64,{b64}"


# def normalize_text(value):
#     value = (value or "").strip().lower()
#     value = re.sub(r"[^\w\s-]", "", value)
#     value = re.sub(r"\s+", " ", value)
#     return value


# def derive_category(product_name):
#     words = normalize_text(product_name).split()
#     if not words:
#         return "product"
#     generic_types = {
#         "smartphone", "phone", "laptop", "notebook", "tablet", "watch", "headphones",
#         "earbuds", "speaker", "camera", "television", "tv", "monitor", "keyboard",
#         "mouse", "chair", "sofa", "table", "bottle", "bag", "shoe", "jacket",
#         "shirt", "dress", "refrigerator", "microwave", "book", "backpack", "handbag",
#     }
#     for word in reversed(words):
#         if word in generic_types:
#             return "smartphone" if word == "phone" else word
#     return words[-1]


# def parse_gemini_product_response(text, fallback="product"):
#     text = (text or "").strip()
#     if not text:
#         return {"product_name": fallback, "category": derive_category(fallback)}

#     cleaned = text
#     if cleaned.startswith("```"):
#         cleaned = re.sub(r"^```(?:json)?", "", cleaned, flags=re.IGNORECASE).strip()
#         cleaned = re.sub(r"```$", "", cleaned).strip()

#     try:
#         data = json.loads(cleaned)
#         product_name = normalize_text(data.get("product") or data.get("product_name") or fallback) or fallback
#         category = normalize_text(data.get("category") or derive_category(product_name)) or derive_category(product_name)
#         return {"product_name": product_name, "category": category}
#     except json.JSONDecodeError:
#         pass

#     lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
#     if len(lines) >= 2:
#         product_name = normalize_text(lines[0]) or fallback
#         category = normalize_text(lines[1]) or derive_category(product_name)
#         return {"product_name": product_name, "category": category}

#     product_name = normalize_text(cleaned) or fallback
#     return {"product_name": product_name, "category": derive_category(product_name)}


# def get_product_from_ai(image_bytes, fallback="product"):
#     if client is None:
#         raise RuntimeError("GEMINI_API_KEY is not configured")

#     response = client.models.generate_content(
#         model=GEMINI_MODEL,
#         contents=[
#             {
#                 "role": "user",
#                 "parts": [
#                     {
#                         "text": (
#                             "Identify the product in this image. "
#                             "Return JSON only with this exact shape: "
#                             '{"product":"iphone smartphone","category":"smartphone"}. '
#                             "product must be a short shopping search query. "
#                             "category must be a single generic product type word only, "
#                             "with brand names (example: smartphone, laptop, bottle)."
#                         )
#                     },
#                     {
#                         "inline_data": {
#                             "mime_type": "image/png",
#                             "data": image_bytes,
#                         }
#                     },
#                 ],
#             }
#         ],
#     )
#     return parse_gemini_product_response(response.text, fallback=fallback)


# def fake_price(seed_str, min_p=799, max_p=79999):
#     h = hashlib.md5(seed_str.encode("utf-8")).hexdigest()
#     num = int(h[:8], 16)
#     return min_p + (num % (max_p - min_p + 1))


# def build_platform_links(query):
#     return [
#         {
#             "site": "amazon",
#             "link": f"https://www.amazon.in/s?k={urllib.parse.quote(query)}",
#             "price": fake_price(query + "::amazon"),
#         },
#         {
#             "site": "flipkart",
#             "link": f"https://www.flipkart.com/search?q={urllib.parse.quote(query)}",
#             "price": fake_price(query + "::flipkart"),
#         },
#         {
#             "site": "ebay",
#             "link": f"https://www.ebay.com/sch/i.html?_nkw={urllib.parse.quote(query)}",
#             "price": fake_price(query + "::ebay"),
#         },
#     ]


# @app.route("/")
# def home():
#     videos = list_videos()
#     default_video = videos[0]["filename"] if videos else "electronics.mp4"
#     return render_template("index.html", videos=videos, default_video=default_video)


# @app.route("/api/videos")
# def api_videos():
#     return jsonify(list_videos())


# @app.route("/thumbnails/<path:filename>")
# def thumbnails(filename):
#     return send_from_directory(THUMBNAIL_FOLDER, filename)


# @app.route("/pause-event", methods=["POST"])
# def pause_event():
#     print("\n>>> PAUSE EVENT CALLED <<<", flush=True)
#     if client is None:
#         return jsonify({"error": "GEMINI_API_KEY is not configured on the server"}), 503

#     data = request.get_json(silent=True) or {}
#     frames = data.get("frames") or []
#     if not frames:
#         return jsonify({"error": "No video frames were provided"}), 400

#     print(f"Received {len(frames)} frames", flush=True)
#     results_summary = []
#     gemini_errors = []

#     for i, image_data in enumerate(frames):
#         header, encoded = image_data.split(",", 1)
#         image_bytes = base64.b64decode(encoded)

#         file_path = os.path.join(UPLOAD_FOLDER, f"frame_{i}.png")
#         with open(file_path, "wb") as f:
#             f.write(image_bytes)

#         results = model(file_path)
#         frame_objects = []
#         seen_products = set()
#         total_boxes = len(results[0].boxes) if results and len(results) > 0 else 0
#         print(f"\n=== Frame {i} ===", flush=True)
#         print(f"YOLOv8 detected {total_boxes} objects total", flush=True)
        
#         filtered_count = 0
#         for r in results:
#             for box in r.boxes:
#                 conf = box.conf[0].item() if hasattr(box.conf[0], 'item') else float(box.conf[0])
#                 print(f"  Box confidence: {conf:.4f}", flush=True)
#                 if conf < 0.5:
#                     print(f"    → Filtered out (confidence < 0.3)", flush=True)
#                     filtered_count += 1
#                     continue
#                 print(f"    → Keeping this box", flush=True)

#                 x1, y1, x2, y2 = map(int, box.xyxy[0])
#                 crop_bytes = crop_image_bytes(image_bytes, [x1, y1, x2, y2])
#                 if not crop_bytes:
#                     print(f"    → Crop failed")
#                     continue

#                 try:
#                     print(f"    → Crop size: {len(crop_bytes)} bytes, box: [{x1}, {y1}, {x2}, {y2}]", flush=True)
#                     print(f"    → Calling Gemini...", flush=True)
#                     gemini_result = get_product_from_ai(crop_bytes)
#                     product_name = gemini_result["product_name"]
#                     category = gemini_result["category"]
#                     print(f"    → Gemini result: {product_name} ({category})", flush=True)
#                 except Exception as e:
#                     print(f"    → Gemini failed: {e}", flush=True)
#                     import traceback
#                     traceback.print_exc()
#                     gemini_errors.append(str(e))
#                     continue

#                 dedupe_key = product_name
#                 if dedupe_key in seen_products:
#                     print(f"    → Duplicate, skipping", flush=True)
#                     continue
#                 seen_products.add(dedupe_key)
#                 print(f"    → Added to results", flush=True)

#                 frame_objects.append({
#                     "product_name": product_name,
#                     "category": category,
#                     "box": [x1, y1, x2, y2],
#                     "frame_index": i,
#                 })

#         print(f"Frame {i} final result: {len(frame_objects)} products", flush=True)
#         print(flush=True)

#         results_summary.append({
#             "image": image_data,
#             "objects": frame_objects,
#         })

#     if gemini_errors and not any(frame["objects"] for frame in results_summary):
#         return jsonify({
#             "error": "Gemini could not analyze the detected video objects",
#             "details": gemini_errors[0],
#         }), 502

#     return jsonify(results_summary)


# @app.route("/search-product", methods=["POST"])
# def search_product():
#     data = request.json
#     frame_index = data["frame_index"]
#     box = data["box"]
#     label = data.get("label", "")

#     file_path = os.path.join(UPLOAD_FOLDER, f"frame_{frame_index}.png")
#     img = cv2.imread(file_path)
#     x1, y1, x2, y2 = map(int, box)
#     cropped = img[y1:y2, x1:x2]
#     crop_path = os.path.join(UPLOAD_FOLDER, "clicked.png")
#     cv2.imwrite(crop_path, cropped)

#     try:
#         with open(crop_path, "rb") as f:
#             gemini_result = get_product_from_ai(f.read(), fallback=label or "product")
#         query = gemini_result["product_name"]
#         print("Gemini Query:", query)
#     except Exception as e:
#         print("Gemini failed:", e)
#         query = normalize_text(label) or "product"

#     results = [{
#         "name": query,
#         "image": "https://via.placeholder.com/100",
#         "link": f"https://www.amazon.in/s?k={urllib.parse.quote(query)}",
#     }]
#     return jsonify(results)


# @app.route("/search-category", methods=["POST"])
# def search_category():
#     data = request.json
#     products = data.get("products") or []

#     if not products:
#         label = normalize_text(data.get("label", "product")) or "product"
#         products = [{"name": label, "box": data.get("box"), "image": data.get("image")}]

#     results = []
#     for item in products:
#         query = normalize_text(item.get("name") or item.get("product_name") or "product") or "product"
#         crop_data_url = None

#         try:
#             if item.get("image") and item.get("box"):
#                 img_data = item["image"]
#                 b64 = img_data.split(",", 1)[1] if img_data.startswith("data:") else img_data
#                 crop_data_url = crop_to_data_url(base64.b64decode(b64), item["box"])
#         except Exception as e:
#             print("Crop failed:", e)

#         results.append({
#             "name": query,
#             "image": crop_data_url or f"https://via.placeholder.com/400x300?text={urllib.parse.quote(query)}",
#             "platforms": build_platform_links(query),
#         })

#     return jsonify(results)


# if __name__ == "__main__":
#     app.run(debug=False, use_reloader=False)

from flask import Flask, render_template, request, jsonify, url_for
import base64, os, cv2, urllib.parse, hashlib, re, json
from io import BytesIO
from ultralytics import YOLO
from PIL import Image
from google import genai

app = Flask(__name__)

UPLOAD_FOLDER = "frames"
STATIC_FOLDER = "static"
VIDEO_EXTENSIONS = {".mp4", ".webm", ".mov", ".mkv"}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

model = YOLO("yolov8x.pt")

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3-flash-preview").strip()
if GEMINI_API_KEY:
    os.environ.pop("GOOGLE_API_KEY", None)
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

def list_videos():
    videos = []
    if not os.path.isdir(STATIC_FOLDER):
        return videos
    for name in sorted(os.listdir(STATIC_FOLDER)):
        ext = os.path.splitext(name)[1].lower()
        if ext in VIDEO_EXTENSIONS:
            label = os.path.splitext(name)[0].replace("_", " ").replace("-", " ").title()
            videos.append({"filename": name, "label": label})
    return videos

def crop_image_bytes(image_bytes, box):
    pil = Image.open(BytesIO(image_bytes)).convert("RGB")
    x1, y1, x2, y2 = map(int, box)
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(pil.width, x2), min(pil.height, y2)
    if x2 <= x1 or y2 <= y1:
        return None
    cropped = pil.crop((x1, y1, x2, y2))
    buf = BytesIO()
    cropped.save(buf, format="PNG")
    return buf.getvalue()

def crop_to_data_url(image_bytes, box):
    cropped = crop_image_bytes(image_bytes, box)
    if not cropped:
        return None
    b64 = base64.b64encode(cropped).decode("ascii")
    return f"data:image/png;base64,{b64}"

def normalize_text(value):
    value = (value or "").strip().lower()
    value = re.sub(r"[^\w\s-]", "", value)
    value = re.sub(r"\s+", " ", value)
    return value

def derive_category(product_name):
    words = normalize_text(product_name).split()
    if not words:
        return "product"
    generic_types = {
        "smartphone", "phone", "laptop", "notebook", "tablet", "watch", "headphones",
        "earbuds", "speaker", "camera", "television", "tv", "monitor", "keyboard",
        "mouse", "chair", "sofa", "table", "bottle", "bag", "shoe", "jacket",
        "shirt", "dress", "refrigerator", "microwave", "book", "backpack", "handbag",
    }
    for word in reversed(words):
        if word in generic_types:
            return "smartphone" if word == "phone" else word
    return words[-1]

def parse_gemini_product_response(text, fallback="product"):
    text = (text or "").strip()
    if not text:
        return {"product_name": fallback, "category": derive_category(fallback)}

    cleaned = text
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?", "", cleaned, flags=re.IGNORECASE).strip()
        cleaned = re.sub(r"```$", "", cleaned).strip()

    try:
        data = json.loads(cleaned)
        product_name = normalize_text(data.get("product") or data.get("product_name") or fallback) or fallback
        category = normalize_text(data.get("category") or derive_category(product_name)) or derive_category(product_name)
        return {"product_name": product_name, "category": category}
    except json.JSONDecodeError:
        pass

    lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
    if len(lines) >= 2:
        product_name = normalize_text(lines[0]) or fallback
        category = normalize_text(lines[1]) or derive_category(product_name)
        return {"product_name": product_name, "category": category}

    product_name = normalize_text(cleaned) or fallback
    return {"product_name": product_name, "category": derive_category(product_name)}

def get_product_from_ai(image_bytes, fallback="product"):
    if client is None:
        raise RuntimeError("GEMINI_API_KEY is not configured")

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=[
            {
                "role": "user",
                "parts": [
                    {
                        "text": (
                            "Identify the product in this image. "
                            "Return JSON only with this exact shape: "
                            '{"product":"iphone smartphone","category":"smartphone"}. '
                            "product must be a short shopping search query. "
                            "category must be a single generic product type word only, "
                            "without brand names (example: smartphone, laptop, bottle)."
                        )
                    },
                    {
                        "inline_data": {
                            "mime_type": "image/png",
                            "data": image_bytes,
                        }
                    },
                ],
            }
        ],
    )
    return parse_gemini_product_response(response.text, fallback=fallback)

def fake_price(seed_str, min_p=799, max_p=79999):
    h = hashlib.md5(seed_str.encode("utf-8")).hexdigest()
    num = int(h[:8], 16)
    return min_p + (num % (max_p - min_p + 1))

def build_platform_links(query):
    return [
        {
            "site": "amazon",
            "link": f"https://www.amazon.in/s?k={urllib.parse.quote(query)}",
            "price": fake_price(query + "::amazon"),
        },
        {
            "site": "flipkart",
            "link": f"https://www.flipkart.com/search?q={urllib.parse.quote(query)}",
            "price": fake_price(query + "::flipkart"),
        },
        {
            "site": "ebay",
            "link": f"https://www.ebay.com/sch/i.html?_nkw={urllib.parse.quote(query)}",
            "price": fake_price(query + "::ebay"),
        },
    ]

@app.route("/")
def home():
    videos = list_videos()
    default_video = videos[0]["filename"] if videos else "electronics.mp4"
    return render_template("index.html", videos=videos, default_video=default_video)

@app.route("/api/videos")
def api_videos():
    return jsonify(list_videos())

@app.route("/pause-event", methods=["POST"])
def pause_event():
    if client is None:
        return jsonify({"error": "GEMINI_API_KEY is not configured on the server"}), 503

    data = request.json
    frames = data["frames"]
    results_summary = []
    gemini_errors = []

    for i, image_data in enumerate(frames):
        header, encoded = image_data.split(",", 1)
        image_bytes = base64.b64decode(encoded)

        file_path = os.path.join(UPLOAD_FOLDER, f"frame_{i}.png")
        with open(file_path, "wb") as f:
            f.write(image_bytes)

        results = model(file_path)
        frame_objects = []
        seen_products = set()

        for r in results:
            for box in r.boxes:
                if box.conf[0] < 0.25:
                    continue

                x1, y1, x2, y2 = map(int, box.xyxy[0])
                crop_bytes = crop_image_bytes(image_bytes, [x1, y1, x2, y2])
                if not crop_bytes:
                    continue

                try:
                    gemini_result = get_product_from_ai(crop_bytes)
                    product_name = gemini_result["product_name"]
                    category = gemini_result["category"]
                except Exception as e:
                    print("Gemini failed for crop:", e)
                    gemini_errors.append(str(e))
                    continue

                dedupe_key = product_name
                if dedupe_key in seen_products:
                    continue
                seen_products.add(dedupe_key)

                frame_objects.append({
                    "product_name": product_name,
                    "category": category,
                    "box": [x1, y1, x2, y2],
                    "frame_index": i,
                })

        results_summary.append({
            "image": image_data,
            "objects": frame_objects,
        })

    if gemini_errors and not any(frame["objects"] for frame in results_summary):
        return jsonify({
            "error": "Gemini could not analyze the detected video objects",
            "details": gemini_errors[0],
        }), 502

    return jsonify(results_summary)

@app.route("/search-product", methods=["POST"])
def search_product():
    data = request.json
    frame_index = data["frame_index"]
    box = data["box"]
    label = data.get("label", "")

    file_path = os.path.join(UPLOAD_FOLDER, f"frame_{frame_index}.png")
    img = cv2.imread(file_path)
    x1, y1, x2, y2 = map(int, box)
    cropped = img[y1:y2, x1:x2]
    crop_path = os.path.join(UPLOAD_FOLDER, "clicked.png")
    cv2.imwrite(crop_path, cropped)

    try:
        with open(crop_path, "rb") as f:
            gemini_result = get_product_from_ai(f.read(), fallback=label or "product")
        query = gemini_result["product_name"]
        print("Gemini Query:", query)
    except Exception as e:
        print("Gemini failed:", e)
        query = normalize_text(label) or "product"

    results = [{
        "name": query,
        "image": "https://via.placeholder.com/100",
        "link": f"https://www.amazon.in/s?k={urllib.parse.quote(query)}",
    }]
    return jsonify(results)

@app.route("/search-category", methods=["POST"])
def search_category():
    data = request.json
    products = data.get("products") or []

    if not products:
        label = normalize_text(data.get("label", "product")) or "product"
        products = [{"name": label, "box": data.get("box"), "image": data.get("image")}]

    results = []
    for item in products:
        query = normalize_text(item.get("name") or item.get("product_name") or "product") or "product"
        crop_data_url = None

        try:
            if item.get("image") and item.get("box"):
                img_data = item["image"]
                b64 = img_data.split(",", 1)[1] if img_data.startswith("data:") else img_data
                crop_data_url = crop_to_data_url(base64.b64decode(b64), item["box"])
        except Exception as e:
            print("Crop failed:", e)

        results.append({
            "name": query,
            "image": crop_data_url or f"https://via.placeholder.com/400x300?text={urllib.parse.quote(query)}",
            "platforms": build_platform_links(query),
        })

    return jsonify(results)

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)

