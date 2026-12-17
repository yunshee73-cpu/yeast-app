"""효모 생장 측정 도구 — 공통 함수"""
import io, json, os, sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy.optimize import curve_fit

BASE = Path(__file__).parent
DATA_DIR = BASE / "data"
TRASH_DIR = DATA_DIR / "trash"
MODEL_FILE = BASE / "yeast_model.json"

# ── 화면에 쓰는 말 ────────────────────────────────────────
GAS_LABEL = "발효 가스 지표 (센서값)"
GAS_AXIS = "발효 가스 지표 (처음 대비 증가량)"
GAS_NOTE = "CO₂ 농도가 아니라, 발효로 생긴 기체에 센서가 반응한 정도예요"
TARGET_TEMP = 30.0
GAS_MAX = 1023          # 센서가 낼 수 있는 가장 큰 값
TEMP_OK = (5.0, 45.0)   # 이 밖이면 불가능한 값

GREEN, TEAL, GREY, WARN = "#0F6B5C", "#2f9e8a", "#9aa5a0", "#b3471a"
GLU_COLOR = {0: GREY, 1: "#5fb8a4", 2: TEAL, 4: GREEN}

CAN_EDIT = True


# ── 공통 화면 설정 ────────────────────────────────────────
def page_style():
    st.markdown("""<style>
      .block-container{padding-top:2.2rem;max-width:960px}
      [data-testid="stMetricValue"]{font-size:1.5rem;color:#0F6B5C}
      h3{margin-top:.4rem}
    </style>""", unsafe_allow_html=True)


# ── 데이터 읽기·쓰기 ──────────────────────────────────────
def _read_csv(path):
    for enc in ("utf-8-sig", "cp949"):
        try:
            return pd.read_csv(path, encoding=enc)
        except UnicodeDecodeError:
            continue
    return pd.read_csv(path)


@st.cache_data(show_spinner=False)
def _load_exp(mtime):
    f = DATA_DIR / "experiments.csv"
    if not f.exists():
        return pd.DataFrame(columns=["id", "date", "glucose_g", "yeast_g", "target_temp", "memo"])
    return _read_csv(f)


def load_experiments():
    f = DATA_DIR / "experiments.csv"
    return _load_exp(f.stat().st_mtime if f.exists() else 0).copy()


def load_run(exp_id):
    f = DATA_DIR / f"{exp_id}.csv"
    return _read_csv(f) if f.exists() else None


def save_run(exp_id, df):
    DATA_DIR.mkdir(exist_ok=True)
    df.to_csv(DATA_DIR / f"{exp_id}.csv", index=False)
    st.cache_data.clear()


def _save_experiments(df):
    df.to_csv(DATA_DIR / "experiments.csv", index=False, encoding="utf-8-sig")
    st.cache_data.clear()


def next_exp_id():
    ex = load_experiments()
    n = 0
    for v in ex["id"].astype(str):
        if v.startswith("EXP-"):
            try:
                n = max(n, int(v[4:]))
            except ValueError:
                pass
    return f"EXP-{n + 1:02d}"


def upsert_experiment(meta):
    ex = load_experiments()
    ex = ex[ex["id"] != meta["id"]]
    ex = pd.concat([ex, pd.DataFrame([meta])], ignore_index=True).sort_values("id")
    _save_experiments(ex)


def delete_experiment(exp_id):
    TRASH_DIR.mkdir(parents=True, exist_ok=True)
    f = DATA_DIR / f"{exp_id}.csv"
    if f.exists():
        f.rename(TRASH_DIR / f"{exp_id}.csv")
    ex = load_experiments()
    row = ex[ex["id"] == exp_id]
    if not row.empty:
        old = _read_csv(TRASH_DIR / "experiments.csv") if (TRASH_DIR / "experiments.csv").exists() else pd.DataFrame()
        pd.concat([old, row], ignore_index=True).to_csv(
            TRASH_DIR / "experiments.csv", index=False, encoding="utf-8-sig")
        _save_experiments(ex[ex["id"] != exp_id])


def load_trash():
    f = TRASH_DIR / "experiments.csv"
    return _read_csv(f) if f.exists() else pd.DataFrame()


def restore_experiment(exp_id):
    f = TRASH_DIR / f"{exp_id}.csv"
    if f.exists():
        f.rename(DATA_DIR / f"{exp_id}.csv")
    t = load_trash()
    row = t[t["id"] == exp_id]
    if not row.empty:
        ex = pd.concat([load_experiments(), row], ignore_index=True).sort_values("id")
        _save_experiments(ex)
        t[t["id"] != exp_id].to_csv(TRASH_DIR / "experiments.csv", index=False, encoding="utf-8-sig")


# ── 측정값 가공 ───────────────────────────────────────────
def process_run(raw):
    d = raw.copy()
    if "gas" not in d.columns and "co2_ppm" in d.columns:
        d = d.rename(columns={"co2_ppm": "gas"})
    for c in ("temp_c", "od"):
        if c not in d.columns:
            d[c] = np.nan
    d = d.sort_values("time_min").reset_index(drop=True)
    d["time_h"] = d["time_min"] / 60
    win = 15 if len(d) > 60 else 1
    span = d["time_min"].max() - d["time_min"].min()
    head = d["gas"].head(max(1, win)) if span <= 0 else d.loc[d["time_min"] <= max(5, span * 0.02), "gas"]
    d["gas_change"] = d["gas"] - head.mean()
    smooth = d["gas_change"].rolling(win, center=True, min_periods=1).mean()
    dt = d["time_h"].diff().where(lambda x: x > 0)
    d["gas_rate"] = (smooth.diff() / dt).rolling(win, center=True, min_periods=1).mean().fillna(0)
    return d


def gas_rise_at(d, hours=1.5):
    """정해진 시각까지의 가스 증가량 (모델 입력)"""
    if d.empty:
        return np.nan
    return float(np.interp(hours, d["time_h"], d["gas_change"]))


def find_problems(d):
    """불가능하거나 의심스러운 값 찾기"""
    out = []
    for _, r in d.iterrows():
        t = int(r["time_min"])
        g, c = r.get("gas"), r.get("temp_c")
        if pd.notna(g) and (g > GAS_MAX or g < 0):
            out.append((t, "가스값", f"{g:g}", f"센서는 0~{GAS_MAX}까지만 나옵니다"))
        elif pd.notna(g) and g >= GAS_MAX - 3:
            out.append((t, "가스값", f"{g:g}", "센서가 최대치에 닿았습니다 (포화)"))
        if pd.notna(c) and not (TEMP_OK[0] <= c <= TEMP_OK[1]):
            out.append((t, "온도", f"{c:g} ℃", "물 온도로는 있을 수 없는 값입니다"))
    return out


# ── 성장곡선 ──────────────────────────────────────────────
def gompertz(t, A, mu, lam):
    return A * np.exp(-np.exp(mu * np.e / A * (lam - t) + 1))


def fit_gompertz(t, y):
    t, y = np.asarray(t, float), np.asarray(y, float)
    m = ~np.isnan(y)
    if m.sum() < 4:
        return None
    t, y = t[m], y[m] - y[m][0]
    try:
        p, _ = curve_fit(gompertz, t, y, p0=[max(y.max(), .1), .3, .2],
                         bounds=([1e-3, 1e-3, 0], [5, 1.0, 3]), maxfev=50000)
    except Exception:
        return None
    r2 = 1 - ((y - gompertz(t, *p)) ** 2).sum() / max(((y - y.mean()) ** 2).sum(), 1e-9)
    return {"A": p[0], "mu": p[1], "lam": p[2], "r2": r2}


# ── AI 모델 ───────────────────────────────────────────────
EXAMPLE_MODEL = {
    "is_example": True, "targets": ["A", "mu", "lam"],
    "model1": {"features": ["glucose"],
               "coef": [[0.08975], [0.18125], [0.03425]],
               "intercept": [0.5955, 0.321167, 0.861167]},
    "model2": {"features": ["glucose", "gas_rise_2h"],
               "coef": [[0.021067, 0.000939], [0.138688, 0.000582], [0.026721, 0.000103]],
               "intercept": [0.588064, 0.316559, 0.860352]},
    "range": {"glucose": [0, 4], "gas_rise_2h": [-20, 335]},
    "t_measured": 4,
    "rmse": {"model1": {"A": 0.3871, "mu": 0.2399, "lam": 0.0424},
             "model2": {"A": 0.1731, "mu": 0.1073, "lam": 0.019}},
}


def load_model():
    if MODEL_FILE.exists():
        try:
            m = json.loads(MODEL_FILE.read_text(encoding="utf-8"))
            m.setdefault("is_example", False)
            return m
        except Exception:
            pass
    return dict(EXAMPLE_MODEL)


def predict(model, glucose, gas_rise=None):
    """생장률 숫자 3개를 돌려줍니다."""
    key = "model2" if (gas_rise is not None and "model2" in model) else "model1"
    m = model[key]
    x = [glucose] if key == "model1" else [glucose, gas_rise]
    vals = [float(np.dot(c, x) + b) for c, b in zip(m["coef"], m["intercept"])]
    A, mu, lam = (max(v, 0.0) for v in vals)
    return {"A": A, "mu": max(mu, 1e-3), "lam": lam, "used": key}


def out_of_range(model, glucose, gas_rise=None):
    msgs, rg = [], model.get("range", {})
    if "glucose" in rg and not (rg["glucose"][0] <= glucose <= rg["glucose"][1]):
        msgs.append(f"포도당 {glucose:g} g 은 배운 범위({rg['glucose'][0]:g}~{rg['glucose'][1]:g} g) 밖이에요")
    if gas_rise is not None and "gas_rise_2h" in rg and not (rg["gas_rise_2h"][0] <= gas_rise <= rg["gas_rise_2h"][1]):
        msgs.append(f"가스 증가량 {gas_rise:.0f} 은 배운 범위({rg['gas_rise_2h'][0]:.0f}~{rg['gas_rise_2h'][1]:.0f}) 밖이에요")
    return msgs


# ── 그래프 ────────────────────────────────────────────────
def style_fig(fig, height=330, ytitle="", xtitle="시간 (h)"):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=30, b=10),
                      plot_bgcolor="white", paper_bgcolor="white",
                      font=dict(size=13), hovermode="x unified",
                      legend=dict(orientation="h", y=1.12, x=0))
    fig.update_xaxes(title=xtitle, gridcolor="#eceee9", zeroline=False)
    fig.update_yaxes(title=ytitle, gridcolor="#eceee9", zeroline=False)
    return fig


def curve_figure(p, t_measured=4.0, t_max=8.0, points=None, name="AI가 추정한 곡선"):
    ts = np.linspace(0, t_max, 160)
    y = gompertz(ts, p["A"], p["mu"], p["lam"])
    fig = go.Figure()
    solid = ts <= t_measured
    fig.add_trace(go.Scatter(x=ts[solid], y=y[solid], mode="lines", name=name,
                             line=dict(color=GREEN, width=3)))
    if t_max > t_measured:
        fig.add_trace(go.Scatter(x=ts[~solid], y=y[~solid], mode="lines",
                                 name="실험으로 확인 안 한 구간",
                                 line=dict(color=GREEN, width=2, dash="dot")))
    if points is not None and len(points):
        fig.add_trace(go.Scatter(x=points[0], y=points[1], mode="markers", name="실측 OD",
                                 marker=dict(color=WARN, size=9)))
    return style_fig(fig, ytitle="OD 증가량 (처음 대비)")


# ── 내려받기 ──────────────────────────────────────────────
def to_excel(sheets):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        for name, df in sheets.items():
            df.to_excel(w, sheet_name=name[:31], index=False)
    return buf.getvalue()


def build_tables(rise_h=1.5):
    """summary: 실험 하나당 한 줄 / long: 모든 측정값 한 줄씩"""
    ex, summary, longs = load_experiments(), [], []
    for _, e in ex.iterrows():
        raw = load_run(e["id"])
        if raw is None or raw.empty:
            continue
        d = process_run(raw)
        row = {"exp_id": e["id"], "date": e.get("date", ""),
               "glucose_g": e.get("glucose_g", np.nan),
               "gas_rise": gas_rise_at(d, rise_h),
               "gas_final": float(d["gas_change"].iloc[-1]),
               "gas_max_rate": float(d["gas_rate"].max()),
               "temp_mean": float(d["temp_c"][d["temp_c"].between(*TEMP_OK)].mean())
               if d["temp_c"].notna().any() else np.nan,
               "hit_max": int((d["gas"] >= GAS_MAX - 3).any()),
               "n_problem": len(find_problems(d))}
        fit = fit_gompertz(d["time_h"], d["od"]) if d["od"].notna().sum() >= 4 else None
        if fit:
            row.update({"od_A": fit["A"], "od_mu": fit["mu"], "od_lam": fit["lam"], "od_r2": fit["r2"]})
        summary.append(row)
        g = d.copy()
        g.insert(0, "glucose_g", e.get("glucose_g", np.nan))
        g.insert(0, "exp_id", e["id"])
        longs.append(g)
    s = pd.DataFrame(summary)
    l = pd.concat(longs, ignore_index=True) if longs else pd.DataFrame()
    return (s.round(4) if not s.empty else s), (l.round(4) if not l.empty else l)
