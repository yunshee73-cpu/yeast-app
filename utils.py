"""여러 화면에서 같이 쓰는 도구 모음 (계산, 파일 읽기, 그래프 모양)"""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from scipy.optimize import curve_fit

BASE = Path(__file__).parent
DATA_DIR = BASE / "data"
MU_MAX = 1.5   # 최대 생장 속도의 상한 (OD/h)
COLORS = ["#0F6B5C", "#E0952A", "#5A57D1", "#C4553D", "#2F8FBF", "#8C6BB1"]


# ── 1. 성장곡선 공식 (Gompertz 모델) ───────────────────────
def gompertz(t, A, mu, lam):
    """A: 최대 생장량, mu: 최대 생장 속도, lam: 지연기"""
    return A * np.exp(-np.exp(mu * np.e / A * (lam - t) + 1))


def fit_gompertz(t, y):
    """측정한 점들에 성장곡선을 가장 잘 맞추고, A·mu·lam·R²를 돌려줘요."""
    t = np.asarray(t, float)
    y = np.asarray(y, float)
    slope = np.max(np.gradient(y, t)) if len(t) > 2 else 0.1
    p0 = [max(y.max(), 1e-3), max(slope, 1e-3), max(t[np.argmax(np.gradient(y, t))] / 2, 0.1)]
    # mu(최대 생장 속도)에 상한을 둬요. 측정 간격이 1시간이라 그보다 빠른 변화는 알 수 없는데,
    # 상한이 없으면 공식이 "순간적으로 다 자랐다"는 비현실적인 곡선으로 맞춰져요.
    popt, _ = curve_fit(gompertz, t, y, p0=p0,
                        bounds=([1e-6, 1e-6, 0], [np.inf, MU_MAX, t.max()]), maxfev=40000)
    pred = gompertz(t, *popt)
    ss_res = ((y - pred) ** 2).sum()
    ss_tot = ((y - y.mean()) ** 2).sum()
    return {"A": popt[0], "mu": popt[1], "lam": popt[2], "r2": 1 - ss_res / ss_tot if ss_tot > 0 else np.nan}


# ── 2. 그래프 공통 모양 ───────────────────────────────────
def style_fig(fig, height=360, ytitle="", xtitle="시간 (h)"):
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FFFFFF",
        font=dict(family="Pretendard, Malgun Gothic, sans-serif", color="#15201C"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        xaxis=dict(title=xtitle, gridcolor="#ECEFEB"), yaxis=dict(title=ytitle, gridcolor="#ECEFEB"),
    )
    return fig


# ── 3. 화면 공통 모양 ─────────────────────────────────────
def page_style():
    """화면 공통 글자 모양 (배포용: 사용자가 데이터를 올리는 기능은 쓰지 않아요)"""
    st.markdown("""
    <style>
    .crumb { font-size: 13px; color: #8C9792; }
    .explain { background: #FFFFFF; border: 1px solid #E2E6E1; border-radius: 14px; padding: 18px 20px; font-size: 14.8px; color: #2C3833; }
    .explain b { color: #15201C; }
    </style>
    """, unsafe_allow_html=True)


# ── 4. 본실험 데이터 (2026-12-16) ─────────────────────────
MAIN_FILE = DATA_DIR / "main_experiment.csv"
GLUCOSE_COLORS = {0.0: "#8C9792", 2.0: "#E0952A", 4.0: "#0F6B5C"}


@st.cache_data
def load_main():
    """본실험 측정값을 읽어요. 효모를 넣은 12:30을 0시간으로 한 경과시간(h)이 들어 있어요."""
    return pd.read_csv(MAIN_FILE, encoding="utf-8-sig")


@st.cache_data
def main_points():
    """포도당 양마다 측정한 OD를 '첫 측정 이후 시간'과 '첫 측정 대비 늘어난 OD'로 정리해요.
    AI 모델도 첫 측정(13:00)을 0시간으로 삼았기 때문에 시간 기준을 맞춰요."""
    d = load_main().dropna(subset=["OD"])
    od = d.groupby(["포도당_g", "경과시간_h"], as_index=False)["OD"].first()
    out = []
    for g, x in od.groupby("포도당_g"):
        x = x.sort_values("경과시간_h")
        t = x["경과시간_h"].to_numpy()
        out.append({"포도당_g": g, "t": t - t[0], "dOD": x["OD"].to_numpy() - x["OD"].to_numpy()[0]})
    return out


@st.cache_data
def main_curves():
    """측정한 OD에 성장곡선을 맞춰 A·mu·lam을 구해요 (③ 성장곡선 분석 화면에서 써요)."""
    rows = []
    for p in main_points():
        rows.append({"포도당_g": p["포도당_g"], "t": p["t"], "dOD": p["dOD"], **fit_gompertz(p["t"], p["dOD"])})
    return rows
