from __future__ import annotations
from datetime import datetime
import streamlit as st

def complete_subject_measurement(subject_num: int, metrics: dict, stimulus: str):
    valid = bool(metrics.get("is_valid"))
    record = {
        "Denek": f"Denek {subject_num}", "Uyaran": stimulus,
        "Ölçüm Geçerliliği": "Geçerli" if valid else "Geçersiz",
        "BPM": metrics.get("bpm") if valid else None,
        "SDNN (ms)": metrics.get("sdnn_ms") if valid else None,
        "RMSSD (ms)": metrics.get("rmssd_ms") if valid else None,
        "Sinyal Kalitesi": metrics.get("quality"),
        "R Tepe Sayısı": int(len(metrics.get("peaks", []))),
        "Kayıt Zamanı": datetime.now().isoformat(timespec="seconds"),
        "Bilimsel Not": metrics.get("measurement_note", "")
    }
    records = st.session_state.setdefault("subject_records", [])
    records[:] = [r for r in records if r["Denek"] != f"Denek {subject_num}"]
    records.append(record)
    st.session_state.subject_index = subject_num + 1
    return record

def reset_subjects():
    st.session_state.subject_records = []
    st.session_state.subject_index = 1
    st.session_state.stream_buffer = []
    st.session_state.last_seq_seen = None
