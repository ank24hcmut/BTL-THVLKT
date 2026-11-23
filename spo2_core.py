"""Core functions for the SpO2 coursework project.

Assumption: the first column of the .mat variable `SpO2` is time in seconds.
The supplied DATA_Cau3B.mat has a median time step of 0.1, so its inferred
sampling frequency is 10 Hz under this assumption.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def validate_spo2_array(data: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    """Validate an N x 2 [time, SpO2] matrix and return time, SpO2, median dt."""
    arr = np.asarray(data, dtype=float)
    if arr.ndim != 2 or arr.shape[1] < 2:
        raise ValueError("Biến SpO2 phải là ma trận có ít nhất 2 cột: Time và SpO2.")
    if arr.shape[0] < 2:
        raise ValueError("Dữ liệu cần có ít nhất 2 mẫu để xác định khoảng lấy mẫu.")

    time_s = arr[:, 0]
    spo2 = arr[:, 1]

    if not np.all(np.isfinite(time_s)):
        raise ValueError("Cột Time có giá trị không hợp lệ hoặc bị thiếu.")

    dt_all = np.diff(time_s)
    if np.any(dt_all <= 0):
        raise ValueError("Cột Time phải tăng liên tục, không được trùng hoặc đảo thứ tự.")

    dt = float(np.median(dt_all))
    if not np.isfinite(dt) or dt <= 0:
        raise ValueError("Không xác định được khoảng thời gian lấy mẫu hợp lệ.")

    return time_s, spo2, dt


def analyze_spo2(
    data: np.ndarray,
    threshold: float = 95.0,
    min_duration_s: float = 5.0,
) -> dict:
    """Analyze SpO2 signal and detect continuous low-SpO2 episodes.

    A sample is low when SpO2 < threshold (strictly less than).
    A gap larger than 1.5 * median sample interval breaks continuity.
    Episode duration is estimated as (last sample time - first sample time + dt),
    i.e. each sample represents one sampling interval.
    """
    if min_duration_s <= 0:
        raise ValueError("Thời gian tối thiểu phải lớn hơn 0 giây.")

    time_s, spo2, dt = validate_spo2_array(data)
    relative_time_s = time_s - time_s[0]
    n = len(spo2)

    low_mask = np.isfinite(spo2) & (spo2 < float(threshold))
    events = []
    run_start = None

    def save_run(start_idx: int, end_idx: int) -> None:
        duration = float(time_s[end_idx] - time_s[start_idx] + dt)
        if duration + 1e-9 >= float(min_duration_s):
            segment = spo2[start_idx : end_idx + 1]
            event_id = len(events) + 1
            events.append(
                {
                    "event_id": event_id,
                    "start_time_s": float(relative_time_s[start_idx]),
                    "end_time_s": float(relative_time_s[end_idx]),
                    "duration_s": duration,
                    "min_spo2": float(np.nanmin(segment)),
                    "mean_spo2": float(np.nanmean(segment)),
                    "start_sample": int(start_idx + 1),
                    "end_sample": int(end_idx + 1),
                    "start_index": int(start_idx),
                    "end_index": int(end_idx),
                }
            )

    # Build continuous runs. Missing/non-low samples and long time gaps end a run.
    for i in range(n):
        if not low_mask[i]:
            if run_start is not None:
                save_run(run_start, i - 1)
                run_start = None
            continue

        if run_start is None:
            run_start = i
        elif (time_s[i] - time_s[i - 1]) > 1.5 * dt:
            save_run(run_start, i - 1)
            run_start = i

    if run_start is not None:
        save_run(run_start, n - 1)

    events_df = pd.DataFrame(
        events,
        columns=[
            "event_id", "start_time_s", "end_time_s", "duration_s",
            "min_spo2", "mean_spo2", "start_sample", "end_sample",
            "start_index", "end_index",
        ],
    )

    recording_duration_s = float(time_s[-1] - time_s[0] + dt)
    recording_duration_h = recording_duration_s / 3600.0
    event_count = len(events_df)
    events_per_hour = float(event_count / recording_duration_h) if recording_duration_h > 0 else 0.0

    raw_df = pd.DataFrame(
        {
            "sample": np.arange(1, n + 1),
            "time_original": time_s,
            "time_from_start_s": relative_time_s,
            "SpO2_percent": spo2,
            "below_threshold": low_mask,
        }
    )
    raw_df["qualifying_event_id"] = 0
    for event in events:
        s, e = event["start_index"], event["end_index"]
        raw_df.loc[s:e, "qualifying_event_id"] = event["event_id"]

    # Bonus feature: summarize values in one-second bins (mean/min/max).
    per_second_df = raw_df.copy()
    per_second_df["second"] = np.floor(per_second_df["time_from_start_s"] + 1e-9).astype(int)
    per_second_df = (
        per_second_df.groupby("second", as_index=False)
        .agg(
            time_start_s=("time_from_start_s", "min"),
            time_end_s=("time_from_start_s", "max"),
            SpO2_mean=("SpO2_percent", "mean"),
            SpO2_min=("SpO2_percent", "min"),
            SpO2_max=("SpO2_percent", "max"),
            sample_count=("SpO2_percent", "count"),
        )
    )

    finite_spo2 = spo2[np.isfinite(spo2)]
    if finite_spo2.size == 0:
        raise ValueError("Không có giá trị SpO2 hợp lệ trong dữ liệu.")

    summary = {
        "sample_count": int(n),
        "sampling_interval_s": dt,
        "sampling_frequency_hz": float(1.0 / dt),
        "recording_duration_s": recording_duration_s,
        "spo2_min": float(np.min(finite_spo2)),
        "spo2_max": float(np.max(finite_spo2)),
        "spo2_mean": float(np.mean(finite_spo2)),
        "spo2_median": float(np.median(finite_spo2)),
        "event_count": int(event_count),
        "events_per_hour": events_per_hour,
        "threshold_percent": float(threshold),
        "minimum_event_duration_s": float(min_duration_s),
    }

    return {
        "summary": summary,
        "raw": raw_df,
        "events": events_df,
        "per_second": per_second_df,
        "dt": dt,
    }
