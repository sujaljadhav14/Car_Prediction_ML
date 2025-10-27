from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import pickle
import os

app = Flask(__name__)
CORS(app)

# Look for the trained model in the repo root (one level up from backend/)
MODEL_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'LinearRegressionModel.pkl'))

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model file not found at {MODEL_PATH}. Please place LinearRegressionModel.pkl at the repository root.")

# Load the pickled pipeline. If unpickling fails it's often caused by a scikit-learn
# version mismatch between the environment that created the pickle and the one
# used to serve it. Provide a clear error message to help debugging.
try:
    with open(MODEL_PATH, 'rb') as f:
        model = pickle.load(f)
except Exception as e:
    # Try to get the runtime scikit-learn version for a clearer error message
    try:
        import sklearn
        skl_ver = sklearn.__version__
    except Exception:
        skl_ver = "unknown"

    err_msg = (
        f"Failed to load pickled model at {MODEL_PATH}\n"
        "This commonly happens when the scikit-learn version used to train the model "
        "differs from the runtime scikit-learn version.\n\n"
        f"Current scikit-learn version in this environment: {skl_ver}\n\n"
        "Recommended fixes:\n"
        " 1) Install the scikit-learn version used when training the model in this venv, e.g.:\n"
        "    pip install scikit-learn==1.6.1\n"
        " 2) Or re-create/re-save the pipeline using the scikit-learn version you have installed.\n"
        " 3) Or export the model to a portable format such as ONNX for cross-version serving.\n\n"
        "Original unpickling error: " + str(e)
    )
    raise RuntimeError(err_msg) from e

# Try to extract known categories for frontend dropdowns if available
def extract_meta(pipe):
    meta = {}
    try:
        # pipeline -> ColumnTransformer -> OneHotEncoder
        col_trans = pipe.steps[0][1]
        # Find onehot transformer
        for name, trans, cols in col_trans.transformers:
            if hasattr(trans, 'categories'):
                # categories is list of arrays in the same order as cols
                for c_name, cats in zip(cols, trans.categories):
                    meta[c_name] = [str(x) for x in cats]
    except Exception:
        pass
    return meta


def load_meta_from_csv():
    """Fallback: load unique values from a cleaned CSV in the repo root.
    Tries several likely filenames and returns dict of lists for keys
    'name', 'company', 'fuel_type' if available.
    """
    filenames = ['Cleaned_Car.csv', '11Cleaned_Car_data.csv', 'quikr_car.csv', 'Cleaned_Car_data.csv']
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    for fn in filenames:
        path = os.path.join(root, fn)
        if os.path.exists(path):
            try:
                df = pd.read_csv(path)
                out = {}
                for col in ['name', 'company', 'fuel_type']:
                    if col in df.columns:
                        vals = df[col].dropna().astype(str).unique().tolist()
                        # sort and return
                        out[col] = sorted(vals)
                return out
            except Exception:
                continue
    return {}


meta = extract_meta(model)

# Validate extracted meta: sometimes encoder.categories can contain unexpected
# values (e.g., single characters) due to versioning or accidental transforms.
def meta_looks_invalid(m):
    if not m:
        return True
    # if most values are single-character strings it's likely corrupted
    for k, vals in m.items():
        if not vals:
            return True
        single_char_frac = sum(1 for v in vals if isinstance(v, str) and len(v) == 1) / max(1, len(vals))
        if single_char_frac > 0.5:
            return True
    return False

if meta_looks_invalid(meta):
    csv_meta = load_meta_from_csv()
    if csv_meta:
        # prefer CSV-derived values when available
        meta = csv_meta

@app.route('/')
def hello():
    return jsonify({"status": "ok", "message": "Car price prediction API"})

@app.route('/meta', methods=['GET'])
def get_meta():
    """Return metadata such as known categories for form dropdowns (optional)."""
    return jsonify(meta)

@app.route('/predict', methods=['POST'])
def predict():
    """Expect JSON with keys: name, company, year, kms_driven, fuel_type
    Example POST body:
    {
      "name": "Maruti Suzuki Swift",
      "company": "Maruti",
      "year": 2019,
      "kms_driven": 100,
      "fuel_type": "Petrol"
    }
    """
    data = request.get_json(force=True)
    required = ['name', 'company', 'year', 'kms_driven', 'fuel_type']
    missing = [k for k in required if k not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    try:
        # Build DataFrame in the same column order used during training
        df = pd.DataFrame([[
            data['name'],
            data['company'],
            int(data['year']),
            int(data['kms_driven']),
            data['fuel_type']
        ]], columns=['name', 'company', 'year', 'kms_driven', 'fuel_type'])

        pred = model.predict(df)
        # Return single value (float) and a rounded integer for convenience
        value = float(pred[0])
        return jsonify({"predicted_price": value, "predicted_price_rounded": int(round(value))})
    except Exception as e:
        return jsonify({"error": "prediction_failed", "details": str(e)}), 500

if __name__ == '__main__':
    # Development server
    app.run(host='0.0.0.0', port=5000, debug=True)
