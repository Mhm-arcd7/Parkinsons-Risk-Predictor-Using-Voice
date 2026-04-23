import { useState, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Mic, Info } from "lucide-react";
import Wavebg from "./Wavebg";
import "../styles.css";

export default function ParkUI() {
  const [recording, setRecording] = useState(false);
  const [showInstructions, setShowInstructions] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [countdown, setCountdown] = useState(null);
  const [recordingMessage, setRecordingMessage] = useState("");

  const resetUI = () => {
    setResult(null);
    setAnalyzing(false);
    setRecording(false);
    setRecordingMessage("");
    setCountdown(null);
  };

  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

  // STEP 1 — start countdown
  const startRecording = async () => {

    setShowInstructions(false);
    setRecordingMessage("");
    setResult(null);

    let counter = 3;
    setCountdown(counter);

    const countdownInterval = setInterval(() => {

      counter--;

      if (counter === 0) {
        clearInterval(countdownInterval);
        setCountdown(null);
        beginRecording();
      } else {
        setCountdown(counter);
      }

    }, 1000);
  };

  // STEP 2 — actual recording
  const beginRecording = async () => {

    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

    const recorder = new MediaRecorder(stream);

    mediaRecorderRef.current = recorder;
    audioChunksRef.current = [];

    recorder.ondataavailable = (e) => {
      audioChunksRef.current.push(e.data);
    };

    recorder.onstop = async () => {

      const blob = new Blob(audioChunksRef.current, { type: "audio/wav" });

      const formData = new FormData();
      formData.append("audio", blob, "recording.wav");

      setRecording(false);
      setRecordingMessage("Recording complete");
      setAnalyzing(true);

      try {

        const response = await fetch("http://127.0.0.1:5000/predict", {
          method: "POST",
          body: formData
        });

        const data = await response.json();
        if (!response.ok) {
            setAnalyzing(false);
            setResult(data.error || "Prediction failed");
            return;
        }
        setAnalyzing(false);
        setResult(
             `Risk Level: ${data.risk_level} (${data.risk_score.toFixed(2)}%)`
            );

        setAnalyzing(false);

        setResult(
          `Risk Level: ${data.risk_level} (${data.risk_score.toFixed(2)}%)`
        );

      } catch (error) {

        setAnalyzing(false);
        setResult("Prediction failed");

      }
    };

    recorder.start();
    setRecording(true);

    // automatically stop after 5 seconds
    setTimeout(() => {
      recorder.stop();
    }, 7000);

  };

  return (
    <div className="page">
      <Wavebg />

      <div className="card">
        <h1>Parkinson’s Voice Analysis</h1>
        <p className="subtitle">
          AI-based screening using sustained vowel phonation
        </p>

        {/* Record Button */}
        {!recording && (
          <button
            className="record-btn"
            onClick={() => setShowInstructions(true)}
          >
            <Mic /> Record Voice
          </button>
        )}

        {/* Countdown display */}
        {countdown && (
          <div className="countdown">
            Recording starts in {countdown}
          </div>
        )}

        {/* Recording message */}
        {recordingMessage && (
          <div className="record-message">
            {recordingMessage}
          </div>
        )}

        {/* Analyzing */}
        {analyzing && (
          <div className="progress-box">
            <p>Analyzing voice patterns...</p>
            <div className="progress-bar">
              <motion.div
                className="progress-fill"
                initial={{ width: "0%" }}
                animate={{ width: "100%" }}
                transition={{ duration: 3 }}
              />
            </div>
          </div>
        )}

        {/* Result */}
 {/* Result */}
{result && !analyzing && (
  <div className="result-section">

    <div className="result neutral">
      {result}
    </div>

    <div className="report-buttons">

      <button
        className="download-btn"
        onClick={() =>
          window.open("http://127.0.0.1:5000/download-report", "_blank")
        }
      >
        Download Report
      </button>

      <button
        className="back-btn"
        onClick={resetUI}
      >
        ← Back
      </button>

    </div>

  </div>
)}
      </div>

      {/* Instruction Modal */}
      <AnimatePresence>
        {showInstructions && (
          <motion.div
            className="modal-bg"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
          >
            <motion.div
              className="modal"
              initial={{ scale: 0.8 }}
              animate={{ scale: 1 }}
            >
              <h2>
                <Info /> Instructions
              </h2>
              <ul>
                <li>Drink a small amount of water.</li>
                <li>Ensure a quiet environment.</li>
                <li>
                  Sustain vowel sound <b>AAAA</b> for 7 seconds.
                </li>
              </ul>
              <div className="modal-actions">
                <button onClick={() => setShowInstructions(false)}>
                  Cancel
                </button>
                <button className="start" onClick={startRecording}>
                  Start
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}