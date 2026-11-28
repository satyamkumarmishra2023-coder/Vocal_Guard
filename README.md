<div align="center">

# 🎙️ VocalGuard

### Real-Time Acoustic Forensics & AI Voice Detection (Engine v6.1)

[![Live App](https://img.shields.io/badge/Live%20App-vocal--guard.embarko.app-00C2FF?style=for-the-badge&logo=vercel&logoColor=white)](https://vocal-guard.embarko.app)
[![Demo Video](https://img.shields.io/badge/Demo%20Video-Watch%20on%20YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://youtu.be/oKihUMSVoiE)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-All%20Rights%20Reserved-D92D20?style=for-the-badge)](#license)

*Detecting AI-generated and cloned voices across clean studio audio and heavily compressed WhatsApp or phone-line recordings.*

</div>

---

## Overview

Most AI voice detectors fail the moment a scammer forwards a synthetic clip over **WhatsApp** or plays it across a **cellular phone line**. Lossy audio compression destroys standard neural artifacts, leading to blind guesses and missed detections.

**VocalGuard** is an acoustic forensics web application engineered for real-world voice fraud scenarios — including **Bank Vishing**, **WhatsApp Voice Note Scams**, and **KYC Identity Spoofing**. Instead of wrapping a black-box API, it runs a custom signal-processing engine that adapts automatically to the recording chain and surfaces transparent forensic biomarkers explaining every verdict.

---

## Key Capabilities

- **Custom Dataset & Calibration:** Engineered and tested on a curated dataset of **100+ real and synthetic audio samples** — covering ElevenLabs v2/v3 TTS, speech-to-speech voice clones, genuine human speech, and compressed WhatsApp/noisy edge cases. Engine v6.1 is calibrated across **63 core reference files**, achieving **~95% test accuracy**.
- **Recording-Chain Detection:** Automatically classifies uploaded audio (`MP3`, `WAV`, `OGG`, `OPUS`, `M4A`) into **Direct** (clean/studio), **Chain** (WhatsApp/telephony compressed), or **Overlap** (boundary edge cases), dynamically adjusting detection thresholds before scoring.
- **Forensic Context Profiles:** Sidebar presets tailored for **Voice Note Scams**, **Bank Vishing**, and **KYC Verification**.
- **Explainable Signal Forensics:** Displays AI vs. Human confidence alongside raw vocal biomarkers, closest acoustic profile matching, and explicit signal-level forensic flags.

---

## How It Works

1. **Select Forensic Context:** Choose the target threat scenario from the sidebar (Voice Note Scam, Bank Vishing, or KYC Verification).
2. **Upload Audio:** Drop any audio clip (`MP3`, `WAV`, `OGG`, WhatsApp `OPUS`, or `M4A`).
3. **Recording-Chain Classification:** The engine inspects spectral and compression characteristics to determine whether the clip is *Direct*, *Chain*, or *Overlap*.
4. **Biomarker Extraction & Verdict:** Extracts 6 core acoustic biomarkers, compares them against calibrated reference profiles, and outputs the final verdict with signal-level forensic proof.

---

## Acoustic Biomarkers Analyzed

| Biomarker | Forensic Significance |
| :--- | :--- |
| **HNR (Harmonics-to-Noise Ratio)** | Measures vocal clarity vs. unnatural synthetic smoothness or vocoder artifacts |
| **Jitter** | Captures micro-variations in pitch period — natural human vocal tremor vs. synthetic stability |
| **Shimmer** | Tracks cycle-to-cycle amplitude perturbations across voiced segments |
| **JS Ratio** | Evaluates structural balance between pitch instability (Jitter) and amplitude variance (Shimmer) |
| **Pitch SD** | Quantifies natural intonation spread and prosodic dynamics |
| **Voiced %** | Measures the active voiced-frame proportion across the recording |

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Application & UI** | Streamlit, Custom Dark Forensics CSS |
| **Acoustic Engine & DSP** | Python, Custom Praat-based Forensics Engine (`engine.py`), Librosa, NumPy |
| **Deployment** | Embarko (`#DeployWithEmbarko`) |

---

## Project Links

- **Live Web App:** [https://vocal-guard.embarko.app](https://vocal-guard.embarko.app)
- **3-Minute Demo Video:** [https://youtu.be/oKihUMSVoiE](https://youtu.be/oKihUMSVoiE)
- **Repository:** [https://github.com/satyamkumarmishra2023-coder/Vocal_Guard](https://github.com/satyamkumarmishra2023-coder/Vocal_Guard)

---

## Author

**Satyam Kumar Mishra**  
Built and shipped for the **Deploy With Embarko Student Challenge 2026** (`#DeployWithEmbarko`).

---

## License

**Copyright © 2026 Satyam Kumar Mishra. All Rights Reserved.**

This repository is made publicly visible strictly for viewing, evaluation, and hackathon judging purposes. Copying, modifying, redistributing, reverse-engineering, or using any part of this codebase, acoustic engine, calibration thresholds, or custom dataset without explicit prior written permission from the author is strictly prohibited. See the [LICENSE](./LICENSE) file for complete terms.
