from __future__ import annotations

import hashlib
import html
import io
import zipfile
from typing import Any

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy.io import loadmat

from spo2_core import analyze_spo2


# -----------------------------------------------------------------------------
# Page setup and visual theme
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="SpO₂ Analyzer | BTL Tin học Vật lý kỹ thuật",
    page_icon="🫁",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap');

    :root {
        --ink: #172b4d;
        --muted: #70819b;
        --blue: #2478e5;
        --blue-dark: #155fc5;
        --blue-soft: #eaf3ff;
        --line: #dce7f5;
        --surface: #ffffff;
        --canvas: #f4f8fe;
        --green: #15966b;
        --red: #df4d58;
        --amber: #dc941f;
    }

    html, body, [class*="css"] {
        font-family: 'Be Vietnam Pro', sans-serif;
    }

    [data-testid="stAppViewContainer"] {
        background: var(--canvas);
        color: var(--ink);
    }

    [data-testid="stHeader"] {
        background: rgba(244, 248, 254, 0.92);
    }

    .block-container {
        max-width: 1500px;
        padding-top: 1.45rem;
        padding-bottom: 2.8rem;
    }

    [data-testid="stSidebar"] {
        background: #edf4ff;
        border-right: 1px solid #dbe7f7;
    }

    [data-testid="stSidebar"] .block-container {
        padding-top: 1.35rem;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #405574;
    }

    h1, h2, h3, h4 {
        color: var(--ink) !important;
        letter-spacing: -0.025em;
    }

    .brand-lockup {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 4px 2px 18px 2px;
        border-bottom: 1px solid #d8e5f6;
        margin-bottom: 18px;
    }

    .brand-mark {
        width: 46px;
        height: 46px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 14px;
        color: white;
        font-size: 25px;
        background: linear-gradient(145deg, #4b9cff, #1767d1);
        box-shadow: 0 7px 18px rgba(36, 120, 229, .22);
    }

    .brand-title {
        color: #17345e;
        font-weight: 800;
        font-size: 17px;
        line-height: 1.25;
    }

    .brand-subtitle {
        color: #70819b;
        font-size: 10px;
        letter-spacing: .09em;
        font-weight: 700;
        margin-top: 3px;
    }

    .section-kicker {
        color: #2478e5;
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: .13em;
        font-weight: 800;
        margin-bottom: 5px;
    }

    .page-title {
        font-size: clamp(25px, 3vw, 35px);
        font-weight: 800;
        color: #172b4d;
        line-height: 1.2;
        margin: 0;
    }

    .page-subtitle {
        color: #74849d;
        font-size: 13px;
        margin-top: 7px;
    }

    .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 8px 12px;
        border: 1px solid #cceadd;
        background: #effaf5;
        color: #147b58;
        border-radius: 999px;
        font-size: 11px;
        font-weight: 700;
        white-space: nowrap;
    }

    .status-dot {
        width: 7px;
        height: 7px;
        background: #18a875;
        border-radius: 50%;
        display: inline-block;
    }

    .metric-card {
        position: relative;
        min-height: 116px;
        padding: 17px 17px 15px 17px;
        border-radius: 16px;
        background: #ffffff;
        border: 1px solid #e0eaf7;
        box-shadow: 0 5px 18px rgba(32, 75, 130, .045);
        overflow: hidden;
    }

    .metric-card:before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 4px;
        height: 100%;
        background: var(--accent, #2478e5);
    }

    .metric-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
    }

    .metric-label {
        color: #71829b;
        font-size: 11px;
        font-weight: 600;
    }

    .metric-icon {
        width: 31px;
        height: 31px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: var(--icon-bg, #eaf3ff);
        font-size: 16px;
    }

    .metric-value {
        color: #1b3152;
        font-size: clamp(23px, 2.2vw, 29px);
        line-height: 1.2;
        font-weight: 800;
        margin-top: 8px;
        letter-spacing: -.04em;
    }

    .metric-note {
        color: #8a99ad;
        font-size: 10px;
        margin-top: 3px;
    }

    .panel {
        background: #ffffff;
        border: 1px solid #e0eaf7;
        border-radius: 17px;
        padding: 17px 18px;
        box-shadow: 0 5px 18px rgba(32, 75, 130, .04);
    }

    .panel-heading {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        color: #1d3558;
        font-size: 15px;
        font-weight: 800;
        margin-bottom: 3px;
    }

    .panel-caption {
        color: #8291a7;
        font-size: 11px;
        margin-bottom: 10px;
    }

    .tiny-chip {
        color: #316eBD;
        background: #edf5ff;
        border: 1px solid #dbeaff;
        border-radius: 999px;
        padding: 5px 9px;
        font-size: 10px;
        font-weight: 700;
        white-space: nowrap;
    }

    .alert-ok {
        display: flex;
        align-items: center;
        gap: 10px;
        border: 1px solid #cdebdc;
        background: #effaf4;
        color: #16734f;
        padding: 12px 15px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 700;
    }

    .alert-warning {
        display: flex;
        align-items: center;
        gap: 10px;
        border: 1px solid #f3d6d6;
        background: #fff3f3;
        color: #a8323b;
        padding: 12px 15px;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 700;
    }

    .empty-state {
        border: 1.5px dashed #bfd4ef;
        background: linear-gradient(135deg, #f7fbff, #edf5ff);
        border-radius: 16px;
        padding: 36px 20px;
        text-align: center;
    }

    .empty-icon {
        font-size: 34px;
        margin-bottom: 8px;
    }

    .empty-title {
        color: #25466f;
        font-size: 16px;
        font-weight: 800;
    }

    .empty-copy {
        color: #7c8da5;
        font-size: 12px;
        margin-top: 5px;
    }

    div.stButton > button, div.stDownloadButton > button {
        border-radius: 10px;
        font-weight: 700;
        min-height: 42px;
        border: 1px solid #cdddf2;
    }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #2478e5, #398cf2);
        border: 0;
        color: #ffffff;
        box-shadow: 0 6px 15px rgba(36, 120, 229, .18);
    }

    div.stDownloadButton > button[kind="primary"] {
        background: linear-gradient(90deg, #2478e5, #398cf2);
        border: 0;
        color: #ffffff;
    }

    div[data-testid="stFileUploader"] section {
        background: #f9fcff;
        border: 1.5px dashed #b9d2f2;
        border-radius: 12px;
    }

    div[data-testid="stFileUploader"] section > button {
        border-radius: 8px;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #e2ebf6;
        border-radius: 12px;
        overflow: hidden;
    }

    hr {
        border-color: #e1eaf5;
    }

    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Reusable UI helpers
# -----------------------------------------------------------------------------
def render_metric(
    label: str,
    value: str,
    icon: str,
    accent: str = "#2478e5",
    icon_bg: str = "#eaf3ff",
    note: str = "",
) -> None:
    st.markdown(
        f"""
        <div class="metric-card" style="--accent:{accent}; --icon-bg:{icon_bg};">
            <div class="metric-top">
                <div class="metric-label">{html.escape(label)}</div>
                <div class="metric-icon">{icon}</div>
            </div>
            <div class="metric-value">{html.escape(value)}</div>
            <div class="metric-note">{html.escape(note)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def csv_bytes(frame: pd.DataFrame) -> bytes:
    return frame.to_csv(index=False).encode("utf-8-sig")


def build_spo2_chart(result: dict[str, Any]) -> go.Figure:
    raw_df = result["raw"]
    events_df = result["events"]
    summary = result["summary"]

    fig = go.Figure()

    # Shade qualifying episodes behind the signal trace.
    for _, event in events_df.iterrows():
        fig.add_vrect(
            x0=float(event["start_time_s"]),
            x1=float(event["end_time_s"] + result["dt"]),
            fillcolor="rgba(230, 76, 86, 0.17)",
            line_width=0,
            layer="below",
        )

    fig.add_trace(
        go.Scatter(
            x=raw_df["time_from_start_s"],
            y=raw_df["SpO2_percent"],
            mode="lines",
            name="SpO₂",
            line=dict(color="#277de3", width=2.2),
            connectgaps=False,
            hovertemplate="Thời gian: %{x:.1f} giây<br>SpO₂: %{y:.2f}%<extra></extra>",
        )
    )

    # Threshold line.
    fig.add_hline(
        y=summary["threshold_percent"],
        line_color="#e34f5b",
        line_dash="dash",
        line_width=1.8,
        annotation_text=f"Ngưỡng {summary['threshold_percent']:g}%",
        annotation_position="top left",
        annotation_font=dict(size=10, color="#d94852"),
    )

    # Red markers show samples that belong to a qualifying event.
    for _, event in events_df.iterrows():
        start_idx = int(event["start_index"])
        end_idx = int(event["end_index"])
        segment = raw_df.iloc[start_idx : end_idx + 1]
        fig.add_trace(
            go.Scatter(
                x=segment["time_from_start_s"],
                y=segment["SpO2_percent"],
                mode="markers",
                name=f"Đợt giảm {int(event['event_id'])}",
                marker=dict(color="#df4d58", size=6, line=dict(color="#ffffff", width=0.7)),
                hovertemplate="Thời gian: %{x:.1f} giây<br>SpO₂: %{y:.2f}%<extra>Vùng bất thường</extra>",
            )
        )

    fig.update_layout(
        template="plotly_white",
        height=425,
        margin=dict(l=16, r=18, t=32, b=18),
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="#fbfdff",
        hovermode="x unified",
        font=dict(family="Be Vietnam Pro, sans-serif", color="#425875", size=11),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(
            title="Thời gian kể từ lúc bắt đầu (giây)",
            showgrid=True,
            gridcolor="#e8eef7",
            zeroline=False,
            linecolor="#cbd8e8",
        ),
        yaxis=dict(
            title="SpO₂ (%)",
            showgrid=True,
            gridcolor="#e8eef7",
            zeroline=False,
            linecolor="#cbd8e8",
            rangemode="normal",
        ),
    )
    return fig


# -----------------------------------------------------------------------------
# Sidebar: app identity, file input, and analysis settings
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div class="brand-lockup">
            <div class="brand-mark">〰</div>
            <div>
                <div class="brand-title">SpO₂ Analyzer</div>
                <div class="brand-subtitle">BIOMEDICAL SIGNAL ANALYSIS</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-kicker">01 / Dữ liệu đầu vào</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Tải dữ liệu SpO₂ (.mat)",
        type=["mat"],
        help="Chọn file MATLAB có chứa biến SpO2 dạng ma trận [Time, SpO2].",
    )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    st.markdown('<div class="section-kicker">02 / Cài đặt phát hiện</div>', unsafe_allow_html=True)
    threshold = st.number_input(
        "Ngưỡng SpO₂ (%)",
        min_value=50.0,
        max_value=100.0,
        value=95.0,
        step=0.5,
        help="Đề bài yêu cầu phát hiện SpO₂ nhỏ hơn 95%.",
    )
    min_duration = st.number_input(
        "Thời gian giảm tối thiểu (giây)",
        min_value=0.1,
        max_value=600.0,
        value=5.0,
        step=0.5,
        help="Đề bài yêu cầu thời gian liên tục tối thiểu 5 giây.",
    )
    analyze_clicked = st.button(
        "▶  PHÂN TÍCH DỮ LIỆU",
        type="primary",
        use_container_width=True,
        disabled=uploaded_file is None,
    )

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    with st.expander("Hướng dẫn sử dụng", expanded=False):
        st.markdown(
            """
            1. **Chọn dữ liệu:** Tải lên tệp MATLAB `.mat` có chứa biến số `SpO2`.
               Biến này cần có dạng ma trận với ít nhất hai cột: cột thứ nhất là
               thời gian, cột thứ hai là giá trị SpO₂.
            2. **Thiết lập thông số:** Chọn ngưỡng SpO₂ và thời gian giảm liên tục
               tối thiểu cần phát hiện. Để thực hiện đúng yêu cầu bài tập, sử dụng
               ngưỡng **95%** và thời gian **5 giây**.
            3. **Phân tích:** Nhấn **PHÂN TÍCH DỮ LIỆU** để chương trình xử lý tín hiệu.
            4. **Xem kết quả:** Theo dõi đồ thị, các vùng bất thường và bảng thống kê.
            5. **Xuất dữ liệu:** Tải các bảng kết quả dưới dạng CSV hoặc gói ZIP.

            **Lưu ý về dữ liệu:** Cột thời gian cần tăng dần và hiện được chương trình
            hiểu là giây. Tệp `.mat` phải có tên biến đúng là `SpO2` và đúng cấu trúc
            nêu trên để chương trình đọc được.
            """
        )
    with st.expander("Thông tin hệ thống", expanded=False):
        st.markdown(
            "**BTL Tin học Vật lý kỹ thuật – Câu 3B**\n\n"
            "Phân tích tín hiệu bão hòa oxy ngoại vi (SpO₂)."
        )

    st.markdown(
        "<div style='margin-top:22px;padding-top:14px;border-top:1px solid #d8e5f6;color:#54708f;font-size:10px;font-weight:600;'>"
        "ĐH Bách Khoa – ĐHQG TP.HCM</div>",
        unsafe_allow_html=True,
    )


# -----------------------------------------------------------------------------
# Main header
# -----------------------------------------------------------------------------
header_left, header_right = st.columns([5, 1.3], vertical_alignment="center")
with header_left:
    st.markdown('<div class="section-kicker">BIOMEDICAL · SIGNAL PROCESSING</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-title">Hệ thống phân tích tín hiệu SpO₂</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="page-subtitle">Theo dõi tín hiệu · Phát hiện sụt giảm oxy · Thống kê và xuất kết quả</div>',
        unsafe_allow_html=True,
    )
with header_right:
    st.markdown(
        '<div style="text-align:right;"><span class="status-pill"><span class="status-dot"></span> SẴN SÀNG PHÂN TÍCH</span></div>',
        unsafe_allow_html=True,
    )

st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Run analysis and retain result in session state
# -----------------------------------------------------------------------------
if analyze_clicked and uploaded_file is not None:
    try:
        mat_data = loadmat(io.BytesIO(uploaded_file.getvalue()))
        if "SpO2" not in mat_data:
            available = [key for key in mat_data if not key.startswith("__")]
            raise ValueError(
                "Không tìm thấy biến 'SpO2'. Các biến có trong tệp: "
                + ", ".join(available)
            )

        result = analyze_spo2(
            np.asarray(mat_data["SpO2"], dtype=float),
            threshold=float(threshold),
            min_duration_s=float(min_duration),
        )
        st.session_state["spo2_result"] = result
        st.session_state["spo2_filename"] = uploaded_file.name
        st.session_state["spo2_threshold"] = float(threshold)
        st.session_state["spo2_min_duration"] = float(min_duration)
        st.session_state["spo2_file_hash"] = hashlib.sha256(uploaded_file.getvalue()).hexdigest()
    except Exception as exc:
        st.error(f"Không thể phân tích tệp dữ liệu: {exc}")


# Determine whether the displayed result matches the current controls/file.
result_is_available = "spo2_result" in st.session_state
if result_is_available:
    previous_filename = st.session_state.get("spo2_filename")
    previous_threshold = st.session_state.get("spo2_threshold")
    previous_duration = st.session_state.get("spo2_min_duration")
    current_file_hash = (
        hashlib.sha256(uploaded_file.getvalue()).hexdigest()
        if uploaded_file is not None else None
    )
    current_matches = (
        uploaded_file is not None
        and uploaded_file.name == previous_filename
        and current_file_hash == st.session_state.get("spo2_file_hash")
        and float(threshold) == previous_threshold
        and float(min_duration) == previous_duration
    )
    if not current_matches:
        st.info("Bạn đã thay đổi tệp hoặc thông số. Nhấn **PHÂN TÍCH DỮ LIỆU** để cập nhật kết quả.")
        result_is_available = False


if not result_is_available:
    if uploaded_file is None:
        st.markdown(
            """
            <div class="empty-state">
                <div class="empty-icon">📈</div>
                <div class="empty-title">Bắt đầu phân tích tín hiệu SpO₂</div>
                <div class="empty-copy">Tải tệp MATLAB (.mat) ở thanh bên trái, sau đó nhấn “Phân tích dữ liệu”.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="empty-state">
                <div class="empty-icon">🧪</div>
                <div class="empty-title">Tệp dữ liệu đã sẵn sàng</div>
                <div class="empty-copy">Kiểm tra thông số ở thanh bên và nhấn “Phân tích dữ liệu” để xem kết quả.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
else:
    result = st.session_state["spo2_result"]
    summary = result["summary"]
    raw_df = result["raw"]
    events_df = result["events"]
    per_second_df = result["per_second"]
    filename = html.escape(str(st.session_state.get("spo2_filename", "MAT file")))

    st.markdown(
        f"<div style='margin-bottom:13px;color:#71829b;font-size:11px;'>"
        f"TỆP ĐANG PHÂN TÍCH: <b style='color:#375577;'>{filename}</b>"
        f"<span style='padding-left:12px;'>· {summary['sample_count']:,} mẫu dữ liệu</span></div>",
        unsafe_allow_html=True,
    )

    # Four KPI cards, as in the selected light-blue mockup.
    k1, k2, k3, k4 = st.columns(4, gap="medium")
    with k1:
        render_metric(
            "SpO₂ trung bình",
            f"{summary['spo2_mean']:.2f}%",
            "♥",
            accent="#3288ed",
            icon_bg="#eaf3ff",
            note="Trên toàn bộ bản ghi",
        )
    with k2:
        render_metric(
            "SpO₂ thấp nhất",
            f"{summary['spo2_min']:.2f}%",
            "↓",
            accent="#e45b64",
            icon_bg="#fff0f1",
            note="Giá trị nhỏ nhất ghi nhận",
        )
    with k3:
        render_metric(
            "Số đợt sụt giảm",
            f"{summary['event_count']}",
            "▥",
            accent="#e3a23b",
            icon_bg="#fff7e8",
            note="Đợt đạt điều kiện ≥ thời gian tối thiểu",
        )
    with k4:
        render_metric(
            "Tần suất sụt giảm",
            f"{summary['events_per_hour']:.2f}/giờ",
            "◷",
            accent="#7b72db",
            icon_bg="#f1efff",
            note="Số đợt trên một giờ ghi nhận",
        )

    st.markdown("<div style='height:17px'></div>", unsafe_allow_html=True)

    # Signal chart panel.
    st.markdown(
        "<div class='panel'>"
        "<div class='panel-heading'><span>▥ &nbsp; Đồ thị SpO₂ theo thời gian</span>"
        "<span class='tiny-chip'>BIỂU ĐỒ TƯƠNG TÁC</span></div>"
        "<div class='panel-caption'>Đường xanh: tín hiệu SpO₂ · Đường đỏ nét đứt: ngưỡng phát hiện · Vùng đỏ nhạt: đợt giảm đủ điều kiện</div>"
        "</div>",
        unsafe_allow_html=True,
    )
    fig = build_spo2_chart(result)
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False, "scrollZoom": True})

    if summary["event_count"] > 0:
        st.markdown(
            f"<div class='alert-warning'>⚠ &nbsp; Phát hiện {summary['event_count']} đợt SpO₂ "
            f"dưới {summary['threshold_percent']:g}% kéo dài liên tục ít nhất "
            f"{summary['minimum_event_duration_s']:g} giây.</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"<div class='alert-ok'>✓ &nbsp; Không phát hiện đợt SpO₂ dưới "
            f"{summary['threshold_percent']:g}% kéo dài liên tục ít nhất "
            f"{summary['minimum_event_duration_s']:g} giây trong bản ghi này.</div>",
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # Recording information and detected events.
    left_col, right_col = st.columns([1, 1.25], gap="large")
    with left_col:
        st.markdown("<div class='panel-heading'>▤ &nbsp; Thông tin tín hiệu</div>", unsafe_allow_html=True)
        stats_table = pd.DataFrame(
            [
                ("Số lượng mẫu", f"{summary['sample_count']:,}"),
                ("Giá trị nhỏ nhất", f"{summary['spo2_min']:.3f}%"),
                ("Giá trị lớn nhất", f"{summary['spo2_max']:.3f}%"),
                ("Giá trị trung bình", f"{summary['spo2_mean']:.3f}%"),
                ("Trung vị", f"{summary['spo2_median']:.3f}%"),
                ("Khoảng lấy mẫu trung vị", f"{summary['sampling_interval_s']:.3f} giây"),
                ("Tần số lấy mẫu suy ra", f"{summary['sampling_frequency_hz']:.2f} Hz"),
                ("Thời lượng ghi nhận", f"{summary['recording_duration_s']:.2f} giây"),
            ],
            columns=["Thông số", "Giá trị"],
        )
        st.dataframe(stats_table, use_container_width=True, hide_index=True, height=340)

    with right_col:
        st.markdown("<div class='panel-heading'>⚑ &nbsp; Chi tiết các đợt sụt giảm</div>", unsafe_allow_html=True)
        if events_df.empty:
            st.info("Không có đợt nào thỏa đồng thời điều kiện SpO₂ dưới ngưỡng và thời lượng tối thiểu.")
        else:
            event_view = events_df.drop(columns=["start_index", "end_index"]).rename(
                columns={
                    "event_id": "Đợt",
                    "start_time_s": "Bắt đầu (giây)",
                    "end_time_s": "Kết thúc (giây)",
                    "duration_s": "Thời lượng (giây)",
                    "min_spo2": "SpO₂ thấp nhất (%)",
                    "mean_spo2": "SpO₂ trung bình (%)",
                    "start_sample": "Mẫu bắt đầu",
                    "end_sample": "Mẫu kết thúc",
                }
            )
            st.dataframe(event_view, use_container_width=True, hide_index=True, height=340)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # Per-second values (bonus requirement).
    with st.expander("Xem giá trị SpO₂ tổng hợp theo từng giây", expanded=False):
        st.caption("Mỗi hàng tổng hợp các mẫu trong một khoảng một giây: trung bình, nhỏ nhất và lớn nhất.")
        per_second_view = per_second_df.rename(
            columns={
                "second": "Giây",
                "time_start_s": "Thời điểm đầu (giây)",
                "time_end_s": "Thời điểm cuối (giây)",
                "SpO2_mean": "SpO₂ trung bình (%)",
                "SpO2_min": "SpO₂ nhỏ nhất (%)",
                "SpO2_max": "SpO₂ lớn nhất (%)",
                "sample_count": "Số mẫu",
            }
        )
        st.dataframe(per_second_view, use_container_width=True, height=320, hide_index=True)

    # Downloads and ZIP report.
    st.markdown("<div style='height:7px'></div>", unsafe_allow_html=True)
    st.markdown("<div class='panel-heading'>⇩ &nbsp; Xuất kết quả phân tích</div>", unsafe_allow_html=True)
    summary_df = pd.DataFrame([summary])
    events_export = events_df.drop(columns=["start_index", "end_index"])

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("tong_hop_phan_tich_spo2.csv", csv_bytes(summary_df))
        zf.writestr("cac_dot_sut_giam_spo2.csv", csv_bytes(events_export))
        zf.writestr("spo2_theo_tung_giay.csv", csv_bytes(per_second_df))
        zf.writestr("du_lieu_spo2_va_co_bat_thuong.csv", csv_bytes(raw_df))
        zf.writestr("do_thi_spo2.html", fig.to_html(include_plotlyjs="cdn"))

    d1, d2, d3, d4 = st.columns([1, 1, 1, 1.25], gap="small")
    with d1:
        st.download_button(
            "Tải tổng hợp CSV",
            csv_bytes(summary_df),
            file_name="tong_hop_phan_tich_spo2.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            "Tải đợt giảm CSV",
            csv_bytes(events_export),
            file_name="cac_dot_sut_giam_spo2.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with d3:
        st.download_button(
            "Tải dữ liệu CSV",
            csv_bytes(raw_df),
            file_name="du_lieu_spo2_va_co_bat_thuong.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with d4:
        st.download_button(
            "📦 Tải toàn bộ kết quả (ZIP)",
            zip_buffer.getvalue(),
            file_name="ket_qua_phan_tich_spo2.zip",
            mime="application/zip",
            type="primary",
            use_container_width=True,
        )

    st.caption(
        "Thời gian được quy đổi về mốc 0 tại mẫu đầu tiên. Chương trình hiện giả định cột Time trong biến SpO2 có đơn vị giây; cần xác nhận với tài liệu dữ liệu gốc."
    )


st.markdown("<div style='height:25px'></div>", unsafe_allow_html=True)
st.markdown(
    "<div style='border-top:1px solid #e1eaf5;padding-top:14px;color:#8a99ad;font-size:10px;text-align:center;'>"
    "SpO₂ ANALYZER · BTL TIN HỌC VẬT LÝ KỸ THUẬT · ĐH BÁCH KHOA – ĐHQG TP.HCM<br>"
    "Công cụ phục vụ mục đích học thuật, không thay thế thiết bị y tế hoặc đánh giá chẩn đoán lâm sàng."
    "</div>",
    unsafe_allow_html=True,
)
