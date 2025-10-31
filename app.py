import os
from flask import Flask, request, render_template, jsonify
import numpy as np
# Defer TensorFlow / Keras imports until model load to avoid heavy imports at module import time
from PIL import Image

# Config
MODEL_PATH = os.path.join(os.getcwd(), 'model.keras')
IMAGE_SIZE = (192, 192)  # must match training size
DEFAULT_CLASS_NAMES = ["class0", "class1", "class2", "class3", "class4"]  # fallback
CLASS_NAMES = DEFAULT_CLASS_NAMES.copy()  # will try to auto-detect below


def _detect_class_names():
    """Try a few strategies to discover class names (folder names) automatically.
    Priority:
      1) class_names.txt in project root (one name per line)
      2) a folder named 'pathogen' in the workspace (use its immediate subfolders)
      3) any top-level folder that contains subfolders with images
      4) fallback to DEFAULT_CLASS_NAMES
    """
    import glob
    # 1) class_names.txt
    txt = os.path.join(os.getcwd(), 'class_names.txt')
    if os.path.exists(txt):
        try:
            with open(txt, 'r', encoding='utf-8') as f:
                names = [line.strip() for line in f if line.strip()]
                if names:
                    return names
        except Exception:
            pass

    # 2) search for a folder named 'pathogen'
    try:
        matches = glob.glob(os.path.join(os.getcwd(), '**', 'pathogen'), recursive=True)
        for m in matches:
            try:
                entries = [e for e in os.listdir(m) if os.path.isdir(os.path.join(m, e))]
                if entries:
                    return sorted(entries)
            except Exception:
                continue
    except Exception:
        pass

    # 3) look for top-level folders with subfolders (likely class dirs)
    try:
        # Case A: top-level directories that themselves contain subfolders (e.g., a dataset folder)
        for entry in os.listdir(os.getcwd()):
            p = os.path.join(os.getcwd(), entry)
            if os.path.isdir(p):
                subs = [d for d in os.listdir(p) if os.path.isdir(os.path.join(p, d))]
                if len(subs) >= 2:
                    return sorted(subs)

        # Case B (common): the project root directly contains class folders such as
        # `Bacteria`, `Fungi`, `Healthy`, etc. Detect that by finding several
        # sibling directories that contain image files.
        image_exts = {'.jpg', '.jpeg', '.png', '.bmp', '.tif', '.tiff'}
        dirs = [d for d in os.listdir(os.getcwd()) if os.path.isdir(os.path.join(os.getcwd(), d))]
        candidate_dirs = []
        for d in dirs:
            p = os.path.join(os.getcwd(), d)
            try:
                files = os.listdir(p)
                has_image = any(os.path.splitext(f)[1].lower() in image_exts for f in files)
                if has_image:
                    candidate_dirs.append(d)
            except Exception:
                continue
        if len(candidate_dirs) >= 2:
            return sorted(candidate_dirs)
    except Exception:
        pass

    return DEFAULT_CLASS_NAMES


# Attempt auto-detection and print mapping for user clarity
try:
    detected = _detect_class_names()
    if detected and detected != DEFAULT_CLASS_NAMES:
        CLASS_NAMES = detected
        print('Auto-detected class names:', CLASS_NAMES)
        # Persist detected class names so the mapping is stable and visible to the user
        try:
            txt = os.path.join(os.getcwd(), 'class_names.txt')
            if not os.path.exists(txt):
                with open(txt, 'w', encoding='utf-8') as f:
                    for name in CLASS_NAMES:
                        f.write(name + '\n')
                print(f'Wrote detected class names to {txt}')
        except Exception as _e:
            print('Could not write class_names.txt:', _e)
    else:
        print('Using default CLASS_NAMES. To set labels, either update app.py or place a class_names.txt file in the project root with one class name per line.')
except Exception as _err:
    print('Could not auto-detect class names:', _err)

# Create app
app = Flask(__name__)

# Load model lazily to avoid double-loading when Flask's reloader runs.
model = None

def get_model():
    """Return the global model, loading it if necessary.
    Loading is deferred so the Flask reloader doesn't cause TensorFlow to import twice
    and to improve stability on development machines.
    """
    global model
    if model is None:
        if os.path.exists(MODEL_PATH):
            try:
                # Import here so TensorFlow isn't imported during module import/startup
                from tensorflow.keras.models import load_model as _load_model
                model = _load_model(MODEL_PATH)
                print('Loaded model from', MODEL_PATH)
            except Exception as e:
                print('Error loading model:', e)
                model = None
        else:
            print('Warning: model.keras not found at', MODEL_PATH)
    return model


def preprocess_image(image: Image.Image):
    """Resize, convert to RGB, normalize and return batch array."""
    if image.mode != 'RGB':
        image = image.convert('RGB')
    image = image.resize(IMAGE_SIZE)
    # Use numpy from the PIL image to avoid importing Keras image utilities at module import
    arr = np.asarray(image).astype('float32') / 255.0
    arr = np.expand_dims(arr, axis=0)
    return arr


@app.route('/')
def index():
    # Render UI with the detected class-name mapping so users see what each index means
    return render_template('index.html', class_names=CLASS_NAMES)


@app.route('/predict', methods=['POST'])
def predict():
    m = get_model()
    if m is None:
        return jsonify({'success': False, 'error': 'Model not loaded on server.'}), 500

    if 'image' not in request.files:
        return jsonify({'success': False, 'error': 'No image file in request.'}), 400

    file = request.files['image']
    try:
        img = Image.open(file.stream)
    except Exception as e:
        return jsonify({'success': False, 'error': 'Cannot open image file.'}), 400

    x = preprocess_image(img)
    preds = m.predict(x)
    class_idx = int(np.argmax(preds, axis=1)[0])
    probs = preds[0].astype(float).tolist()
    # Build a list of dicts with id/name/confidence and sort by confidence desc
    prob_list = []
    for i, p in enumerate(probs):
        name = CLASS_NAMES[i] if i < len(CLASS_NAMES) else str(i)
        prob_list.append({'class_id': i, 'class_name': name, 'confidence': float(p)})
    prob_list_sorted = sorted(prob_list, key=lambda d: d['confidence'], reverse=True)

    top = prob_list_sorted[0]
    # Determine Healthy / Not Healthy outputs
    healthy_label = None
    try:
        # case-insensitive search for 'healthy'
        for idx, name in enumerate(CLASS_NAMES):
            if name.strip().lower() == 'healthy':
                healthy_label = name
                healthy_index = idx
                break
    except Exception:
        healthy_index = None

    healthy_probability = 0.0
    if healthy_index is not None and healthy_index < len(probs):
        healthy_probability = float(probs[healthy_index])

    is_healthy_top = (top['class_name'].strip().lower() == 'healthy')
    # threshold decision (you can tune this threshold)
    threshold = 0.5
    binary_by_threshold = 'Healthy' if healthy_probability >= threshold else 'Not Healthy'
    binary_by_top = 'Healthy' if is_healthy_top else 'Not Healthy'

    return jsonify({
        'success': True,
        'class_id': int(top['class_id']),
        'class_name': top['class_name'],
        'confidence': float(top['confidence']),
        'probabilities': prob_list_sorted,
        'is_healthy_top': bool(is_healthy_top),
        'healthy_probability': float(healthy_probability),
        'binary_label_by_top': binary_by_top,
        'binary_label_by_threshold': binary_by_threshold
    })


if __name__ == '__main__':
    # Reduce TensorFlow stdout chatter (optional) and run the Flask server
    # NOTE: running with the reloader (debug=True) can trigger repeated TensorFlow imports
    # and cause the dev server to repeatedly reload when TensorFlow touches internals.
    # For a stable developer experience, we disable the reloader here.
    os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '2')  # hide INFO logs from TF
    # If you want to disable oneDNN optimizations (may change numerical results),
    # set TF_ENABLE_ONEDNN_OPTS=0 in your environment before starting Python.

    # Run without Flask's automatic reloader to avoid repeated TensorFlow reloads
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
