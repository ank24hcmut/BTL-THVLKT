from __future__ import annotations

import io
import zipfile

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy.io import loadmat

from spo2_core import analyze_spo2

st.set_page_config(page_title="Phân tích SpO2", page_icon="🫁", layout="wide")
st.title("🫁 HỆ THỐNG PHÂN TÍCH TÍN HIỆU SpO₂")
st.caption("Đọc dữ liệu .mat • Phát hiện SpO₂ giảm • Cảnh báo • Thống kê • Xuất kết quả")

with st.sidebar:
    st.header("Thiết lập phân tích")
    threshold = st.number_input("Ngưỡng SpO₂ (%)", min_value=50.0, max_value=100.0, value=95.0, step=0.5)
    min_duration = st.number_input("Thời gian giảm liên tục tối thiểu (giây)", min_value=0.1, max_value=600.0, value=5.0, step=0.5)
    st.info("Theo đề bài, giá trị mặc định là SpO₂ < 95% liên tục ít nhất 5 giây.")

uploaded_file = st.file_uploader("Chọn file dữ liệu MATLAB (.mat)", type=["mat"])

if st.button("ĐỌC VÀ PHÂN TÍCH DỮ LIỆU", type="primary", disabled=(uploaded_file is None)):
    try:
        mat_content = io.BytesIO(uploaded_file.getvalue())
        mat_data = loadmat(mat_content)
        if "SpO2" not in mat_data:
            available = [k for k in mat_data.keys() if not k.startswith("__")]
            raise ValueError(f"Không tìm thấy biến 'SpO2'. Các biến hiện có: {available}")

        result = analyze_spo2(
            np.asarray(mat_data["SpO2"], dtype=float),
            threshold=float(threshold),
            min_duration_s=float(min_duration),
        )
        st.session_state["spo2_result"] = result
        st.session_state["spo2_filename"] = uploaded_file.name
        st.session_state["spo2_threshold"] = float(threshold)
        st.session_state["spo2_min_duration"] = float(min_duration)
    except Exception as exc:
        st.error(f"Không thể phân tích file: {exc}")

if "spo2_result" in st.session_state:
    result = st.session_state["spo2_result"]
    summary = result["summary"]
    raw_df = result["raw"]
    events_df = result["events"]
    per_second_df = result["per_second"]

    st.success(f"Đã phân tích file: {st.session_state.get('spo2_filename', 'MAT file')}")
    st.caption("Trục thời gian trên đồ thị được đưa về 0 giây tại mẫu đầu tiên. Code hiện giả định cột Time có đơn vị giây.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Số mẫu", f"{summary['sample_count']:,}")
    c2.metric("SpO₂ trung bình", f"{summary['spo2_mean']:.2f}%")
    c3.metric("Số đợt giảm đủ điều kiện", f"{summary['event_count']}")
    c4.metric("Số đợt giảm / giờ", f"{summary['events_per_hour']:.2f}")

    if summary["event_count"] > 0:
        st.error(f"CẢNH BÁO: Phát hiện {summary['event_count']} đợt SpO₂ dưới {summary['threshold_percent']:g}% kéo dài ít nhất {summary['minimum_event_duration_s']:g} giây.")
    else:
        st.success(f"Không phát hiện đợt SpO₂ dưới {summary['threshold_percent']:g}% kéo dài liên tục ít nhất {summary['minimum_event_duration_s']:g} giây trong dữ liệu này.")

    st.subheader("1. Đồ thị SpO₂ theo thời gian")
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=raw_df["time_from_start_s"],
            y=raw_df["SpO2_percent"],
            mode="lines",
            name="SpO₂",
            line=dict(width=1.5),
            connectgaps=False,
        )
    )
    fig.add_hline(
        y=summary["threshold_percent"],
        line_dash="dash",
        line_width=2,
        annotation_text=f"Ngưỡng {summary['threshold_percent']:g}%",
        annotation_position="top left",
    )

    for _, event in events_df.iterrows():
        start_idx = int(event["start_index"])
        end_idx = int(event["end_index"])
        segment = raw_df.iloc[start_idx : end_idx + 1]
        fig.add_vrect(
            x0=float(event["start_time_s"]),
            x1=float(event["end_time_s"] + result["dt"]),
            fillcolor="red",
            opacity=0.16,
            line_width=0,
        )
        fig.add_trace(
            go.Scatter(
                x=segment["time_from_start_s"],
                y=segment["SpO2_percent"],
                mode="markers",
                name=f"Đợt giảm {int(event['event_id'])}",
                marker=dict(color="red", size=5),
            )
        )

    fig.update_layout(
        xaxis_title="Thời gian kể từ lúc bắt đầu (giây)",
        yaxis_title="SpO₂ (%)",
        hovermode="x unified",
        legend_title="Chú thích",
        height=470,
        margin=dict(l=20, r=20, t=35, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("2. Thống kê tín hiệu")
    stats_table = pd.DataFrame(
        [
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
    st.dataframe(stats_table, use_container_width=True, hide_index=True)

    st.subheader("3. Các vị trí sụt giảm oxy")
    if events_df.empty:
        st.info("Không có đợt nào thỏa đồng thời hai điều kiện: SpO₂ dưới ngưỡng và kéo dài đủ thời gian tối thiểu.")
    else:
        view_events = events_df.drop(columns=["start_index", "end_index"])
        st.dataframe(view_events, use_container_width=True, hide_index=True)

    st.subheader("4. Giá trị SpO₂ tổng hợp theo từng giây")
    st.caption("Mỗi hàng là trung bình, nhỏ nhất và lớn nhất của các mẫu trong một khoảng 1 giây.")
    st.dataframe(per_second_df, use_container_width=True, height=300, hide_index=True)

    st.subheader("5. Lưu kết quả phân tích")
    summary_df = pd.DataFrame([summary])

    def csv_bytes(frame: pd.DataFrame) -> bytes:
        return frame.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        "Tải bảng tổng hợp (CSV)", csv_bytes(summary_df),
        file_name="tong_hop_phan_tich_spo2.csv", mime="text/csv",
    )
    st.download_button(
        "Tải các đợt sụt giảm (CSV)", csv_bytes(events_df.drop(columns=["start_index", "end_index"])),
        file_name="cac_dot_sut_giam_spo2.csv", mime="text/csv",
    )
    st.download_button(
        "Tải dữ liệu tổng hợp từng giây (CSV)", csv_bytes(per_second_df),
        file_name="spo2_theo_tung_giay.csv", mime="text/csv",
    )
    st.download_button(
        "Tải toàn bộ mẫu và cờ phát hiện (CSV)", csv_bytes(raw_df.drop(columns=[])),
        file_name="du_lieu_spo2_va_co_bat_thuong.csv", mime="text/csv",
    )

    # One-click package containing all analysis outputs and an HTML copy of the chart.
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("tong_hop_phan_tich_spo2.csv", csv_bytes(summary_df))
        zf.writestr("cac_dot_sut_giam_spo2.csv", csv_bytes(events_df.drop(columns=["start_index", "end_index"])))
        zf.writestr("spo2_theo_tung_giay.csv", csv_bytes(per_second_df))
        zf.writestr("du_lieu_spo2_va_co_bat_thuong.csv", csv_bytes(raw_df))
        zf.writestr("do_thi_spo2.html", fig.to_html(include_plotlyjs="cdn"))
    st.download_button(
        "📦 Tải toàn bộ kết quả (ZIP)", zip_buffer.getvalue(),
        file_name="ket_qua_phan_tich_spo2.zip", mime="application/zip",
        type="primary",
    )

st.divider()
st.caption("Lưu ý: Công cụ phục vụ bài tập học thuật, không thay thế thiết bị y tế hoặc đánh giá chẩn đoán lâm sàng.")
