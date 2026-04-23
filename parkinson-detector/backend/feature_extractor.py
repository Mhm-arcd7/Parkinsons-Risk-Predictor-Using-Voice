import librosa
import numpy as np

def extract_audio_features(file_path):

    y, sr = librosa.load(file_path, sr=16000)

    features = {}

    # Pitch
    pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
    pitch = pitches[magnitudes > np.median(magnitudes)]

    features["pitch_mean"] = np.mean(pitch) if len(pitch) > 0 else 0
    features["pitch_std"] = np.std(pitch) if len(pitch) > 0 else 0

    # Zero Crossing Rate
    zcr = librosa.feature.zero_crossing_rate(y)
    features["zcr_mean"] = np.mean(zcr)

    # Spectral centroid
    centroid = librosa.feature.spectral_centroid(y=y, sr=sr)
    features["spectral_centroid"] = np.mean(centroid)

    # RMS Energy
    rms = librosa.feature.rms(y=y)
    features["rms_energy"] = np.mean(rms)

    # MFCCs (very important)
    mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)

    for i in range(13):
        features[f"mfcc_{i+1}"] = np.mean(mfcc[i])

    return features