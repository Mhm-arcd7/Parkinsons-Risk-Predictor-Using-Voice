from flask import Flask, request, jsonify
from flask_cors import CORS
from pydub import AudioSegment

import librosa
import joblib
import numpy as np
import pandas as pd
import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from datetime import datetime

app = Flask(__name__)
CORS(app)

# ============================
# Load trained model
# ============================

model = joblib.load("neurovoz_model.pkl")
scaler = joblib.load("neurovoz_scaler.pkl")

print("Model loaded")


# ============================
# Feature extraction function
# ============================

def extract_features(audio, sr):

    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=sr,
        n_mfcc=13
    )

    delta = librosa.feature.delta(mfcc)
    delta2 = librosa.feature.delta(mfcc, order=2)

    feature_vector = np.concatenate([
        np.mean(mfcc, axis=1),
        np.mean(delta, axis=1),
        np.mean(delta2, axis=1)
    ])

    return feature_vector

def generate_report(probability, risk_score, risk_level):

    report_path = "parkinson_report.pdf"

    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("Parkinson Voice Analysis Report", styles['Title']))
    elements.append(Spacer(1,20))

    test_id = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    date = datetime.now().strftime("%d %B %Y")

    elements.append(Paragraph(f"<b>Test ID:</b> {test_id}", styles['Normal']))
    elements.append(Paragraph(f"<b>Date:</b> {date}", styles['Normal']))
    elements.append(Paragraph("<b>Recording Duration:</b> 7 seconds", styles['Normal']))
    elements.append(Spacer(1,20))

    elements.append(Paragraph("<b>Model Prediction</b>", styles['Heading2']))
    elements.append(Spacer(1,10))

    elements.append(Paragraph(f"Probability of Parkinson's : {probability:.2f}", styles['Normal']))
    elements.append(Paragraph(f"Risk Score : {risk_score:.2f} %", styles['Normal']))
    elements.append(Paragraph(f"Risk Category : {risk_level.upper()}", styles['Normal']))
    elements.append(Spacer(1,20))

    interpretation = ""

    if risk_level == "Low Risk":
        interpretation = "Voice characteristics show minimal similarity with Parkinson's speech patterns."
    elif risk_level == "Moderate Risk":
        interpretation = "Voice patterns show moderate similarity to Parkinson's disease speech characteristics."
    else:
        interpretation = "Voice patterns show significant similarity to Parkinson's disease speech characteristics."

    elements.append(Paragraph("<b>Interpretation</b>", styles['Heading2']))
    elements.append(Paragraph(interpretation, styles['Normal']))
    elements.append(Spacer(1,20))

    elements.append(Paragraph("<b>Technical Details</b>", styles['Heading2']))
    elements.append(Paragraph("Model Used : Random Forest", styles['Normal']))
    elements.append(Paragraph("Features : MFCC + Delta + Delta²", styles['Normal']))
    elements.append(Paragraph("Dataset : NeuroVoz Speech Dataset", styles['Normal']))
    elements.append(Paragraph("Accuracy : ~85 %", styles['Normal']))

    pdf = SimpleDocTemplate(report_path, pagesize=A4)
    pdf.build(elements)

    return report_path


# ============================
# Prediction endpoint
# ============================

@app.route("/predict", methods=["POST"])
def predict():

    try:

        if "audio" not in request.files:
            return jsonify({"error": "No audio file"}), 400

        file = request.files["audio"]

        webm_path = "temp.webm"
        wav_path = "temp.wav"

        # Save recorded audio
        file.save(webm_path)

        # Convert WEBM → WAV
        audio = AudioSegment.from_file(webm_path, format="webm")
        audio = audio.set_channels(1)
        audio = audio.set_frame_rate(22050)
        audio.export(wav_path, format="wav")

        # ============================
        # Load audio
        # ============================

        signal, sr = librosa.load(wav_path, sr=22050)

        # ============================
        # Sliding window settings
        # ============================

        window_duration = 2   # seconds
        step_duration = 1     # seconds

        window_size = sr * window_duration
        step_size = sr * step_duration

        probabilities = []

        # ============================
        # Sliding window predictions
        # ============================

        for start in range(0, len(signal) - window_size, step_size):

            segment = signal[start:start + window_size]

            feature_vector = extract_features(segment, sr)

            feature_names = scaler.feature_names_in_

            feature_df = pd.DataFrame([feature_vector], columns=feature_names)

            scaled = scaler.transform(feature_df)

            prob = model.predict_proba(scaled)[0][1]

            probabilities.append(prob)

        # ============================
        # Final prediction
        # ============================

        if len(probabilities) == 0:
            raise Exception("Voice too short or not detected")

        final_probability = np.mean(probabilities)

        risk_score = final_probability * 100

        report_path = generate_report(final_probability, risk_score, risk)

        if risk_score <= 30:
            risk = "Low Risk"
        elif risk_score <= 60:
            risk = "Moderate Risk"
        else:
            risk = "High Risk"

        # ============================
        # Cleanup temp files
        # ============================

        os.remove(webm_path)
        os.remove(wav_path)

        # ============================
        # Send result to frontend
        # ============================

        return jsonify({
            "probability": float(final_probability),
            "risk_score": float(risk_score),
            "risk_level": risk
        })

    except Exception as e:

        print("ERROR:", e)

        return jsonify({
            "error": str(e)
        }), 500


# ============================
# Run server
# ============================

if __name__ == "__main__":
    app.run(port=5000, debug=True)