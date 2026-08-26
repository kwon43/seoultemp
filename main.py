import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date

# =========================================================
# 기본 설정
# =========================================================

st.set_page_config(
    page_title="서울 날씨 연도 비교",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# 디자인
# =========================================================

st.markdown("""
<style>
    .main {
        background-color: #f7f9fc;
    }

    .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .title {
        font-size: 2.5rem;
        font-weight: 800;
        color: #172033;
        margin-bottom: 0.2rem;
    }

    .subtitle {
        font-size: 1.05rem;
        color: #667085;
        margin-bottom: 2rem;
    }

    .result-card {
        background: linear-gradient(135deg, #ffffff, #f2f7ff);
        border-radius: 20px;
        padding: 28px;
        border: 1px solid #e5eaf2;
        box-shadow: 0 8px 25px rgba(30, 60, 100, 0.08);
        margin-bottom: 20px;
    }

    .result-label {
        color: #667085;
        font-size: 0.95rem;
        margin-bottom: 5px;
    }

    .result-year {
        font-size: 3.5rem;
        font-weight: 900;
        color: #2563eb;
        line-height: 1.1;
    }

    .result-temp {
        font-size: 2rem;
        font-weight: 800;
        color: #172033;
    }

    .info-card {
        background: white;
        border-radius: 16px;
        padding: 20px;
        border: 1px solid #e5eaf2;
        margin-bottom: 15px;
    }

    .small-text {
        color: #667085;
        font-size: 0.9rem;
    }

    h2, h3 {
        color: #172033;
    }

    [data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 15px;
        border: 1px solid #e5eaf2;
        box-shadow: 0 3px 12px rgba(30, 60, 100, 0.05);
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# 데이터 불러오기
# =========================================================

# GitHub에 올린 파일의 RAW 주소를 넣어주세요.
# 예:
# https://raw.githubusercontent.com/사용자이름/저장소이름/main/seoul(1).csv

GITHUB_CSV_URL = ""

LOCAL_FILE = Path("seoul(1).csv")


@st.cache_data
def load_data():

    # 1순위: GitHub
    if GITHUB_CSV_URL.strip():

        try:
            data = pd.read_csv(GITHUB_CSV_URL)

            return data, "GitHub"

        except Exception:
            pass

    # 2순위: Streamlit Cloud에 같이 올린 CSV
    if LOCAL_FILE.exists():

        data = pd.read_csv(LOCAL_FILE)

        return data, "Streamlit Cloud"

    return None, None


df, data_source = load_data()


# =========================================================
# 데이터가 없을 경우
# =========================================================

if df is None:

    st.error("CSV 데이터를 찾을 수 없습니다.")

    st.markdown("""
    ### CSV 파일을 연결해주세요.

    방법은 두 가지입니다.

    **방법 1 — GitHub 사용**

    `app.py`의 아래 부분에 GitHub Raw 주소를 입력하세요.

    ```python
    GITHUB_CSV_URL = "https://raw.githubusercontent.com/사용자이름/저장소/main/seoul(1).csv"
    ```

    **방법 2 — CSV 직접 업로드**

    `app.py`와 `seoul(1).csv`를 같은 폴더에 넣고 GitHub에 함께 업로드하세요.
    """)

    st.stop()


# =========================================================
# 데이터 전처리
# =========================================================

# 컬럼명 공백 제거
df.columns = df.columns.astype(str).str.strip()

required_columns = [
    "날짜",
    "평균기온",
    "최저기온",
    "최고기온"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:

    st.error(
        f"필수 컬럼이 없습니다: {', '.join(missing_columns)}"
    )

    st.write("현재 컬럼:", list(df.columns))

    st.stop()


# 날짜 처리
df["날짜"] = pd.to_datetime(
    df["날짜"].astype(str).str.strip(),
    errors="coerce"
)

# 숫자형 변환
for col in ["평균기온", "최저기온", "최고기온"]:
    df[col] = pd.to_numeric(
        df[col],
        errors="coerce"
    )

# 날짜가 없는 행 제거
df = df.dropna(subset=["날짜"])

# 연도
df["연도"] = df["날짜"].dt.year

# 월
df["월"] = df["날짜"].dt.month

# 일
df["일"] = df["날짜"].dt.day

# 월-일
df["월일"] = df["날짜"].dt.strftime("%m-%d")


# =========================================================
# 제목
# =========================================================

st.markdown(
    '<div class="title">🌡️ 서울, 어느 해가 가장 더웠을까?</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    '원하는 날짜 범위를 선택하면 같은 기간의 기온을 여러 해에 걸쳐 비교합니다.'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# 사이드바
# =========================================================

st.sidebar.header("📅 비교 기간")

st.sidebar.write(
    "같은 월·일 구간을 여러 해에 걸쳐 비교합니다."
)

start_date = st.sidebar.date_input(
    "시작 날짜",
    value=date(2020, 7, 1)
)

end_date = st.sidebar.date_input(
    "종료 날짜",
    value=date(2020, 7, 31)
)


if start_date > end_date:

    st.error("시작 날짜가 종료 날짜보다 늦을 수 없습니다.")

    st.stop()


# =========================================================
# 선택 날짜를 월-일로 변환
# =========================================================

start_md = start_date.strftime("%m-%d")
end_md = end_date.strftime("%m-%d")


# =========================================================
# 기간 데이터 추출
# =========================================================

# 같은 월/일 범위를 비교하기 위한 함수
def is_between_month_day(month_day, start_md, end_md):

    # 일반적인 범위
    if start_md <= end_md:
        return (
            month_day >= start_md
            and month_day <= end_md
        )

    # 연말 → 연초처럼 범위가 넘어가는 경우
    return (
        month_day >= start_md
        or month_day <= end_md
    )


period_df = df[
    df["월일"].apply(
        lambda x: is_between_month_day(
            x,
            start_md,
            end_md
        )
    )
].copy()


# =========================================================
# 연도별 분석
# =========================================================

yearly = (
    period_df
    .groupby("연도")
    .agg(
        평균기온=("평균기온", "mean"),
        평균최고기온=("최고기온", "mean"),
        평균최저기온=("최저기온", "mean"),
        기간중최고기온=("최고기온", "max"),
        관측일수=("최고기온", "count")
    )
    .reset_index()
)

# 너무 적은 데이터만 존재하는 연도는 제외
# 선택 기간의 절반 이상 관측된 연도만 비교
expected_days = (
    end_date - start_date
).days + 1

minimum_days = max(
    1,
    int(expected_days * 0.5)
)

yearly = yearly[
    yearly["관측일수"] >= minimum_days
].copy()


if yearly.empty:

    st.warning(
        "선택한 기간에 비교할 수 있는 충분한 데이터가 없습니다."
    )

    st.stop()


# =========================================================
# 가장 더웠던 해
# =========================================================

# 기본 기준:
# 해당 기간의 평균 최고기온
hottest = yearly.loc[
    yearly["평균최고기온"].idxmax()
]

hottest_year = int(hottest["연도"])

hottest_temp = float(
    hottest["평균최고기온"]
)

period_highest = float(
    hottest["기간중최고기온"]
)


# =========================================================
# 결과 카드
# =========================================================

st.markdown(
    '<div class="result-card">',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="result-label">🔥 선택한 기간에 가장 더웠던 해</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns([1, 1])

with col1:

    st.markdown(
        f'<div class="result-year">{hottest_year}년</div>',
        unsafe_allow_html=True
    )

with col2:

    st.markdown(
        '<div class="result-label">기간 평균 최고기온</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="result-temp">{hottest_temp:.1f} °C</div>',
        unsafe_allow_html=True
    )

st.markdown(
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# 요약 지표
# =========================================================

c1, c2, c3, c4 = st.columns(4)

with c1:

    st.metric(
        "🥇 가장 더운 해",
        f"{hottest_year}년"
    )

with c2:

    st.metric(
        "🌡️ 평균 최고기온",
        f"{hottest_temp:.1f} °C"
    )

with c3:

    st.metric(
        "🔥 해당 해 최고기온",
        f"{period_highest:.1f} °C"
    )

with c4:

    st.metric(
        "📊 비교한 연도",
        f"{len(yearly):,}개"
    )


# =========================================================
# 선택 기간 표시
# =========================================================

st.markdown("### 📅 분석 기간")

st.info(
    f"매년 **{start_md} ~ {end_md}** 기간을 비교했습니다. "
    f"총 {expected_days}일 기준으로 분석했으며, "
    f"{minimum_days}일 이상 관측된 연도만 비교했습니다."
)


# =========================================================
# 연도별 순위
# =========================================================

st.markdown("### 🏆 연도별 더위 순위")

ranking = (
    yearly
    .sort_values(
        "평균최고기온",
        ascending=False
    )
    .reset_index(drop=True)
)

ranking.index = ranking.index + 1

ranking_display = ranking[
    [
        "연도",
        "평균최고기온",
        "기간중최고기온",
        "평균기온",
        "평균최저기온",
        "관측일수"
    ]
].copy()

ranking_display.columns = [
    "연도",
    "평균 최고기온 (°C)",
    "기간 중 최고기온 (°C)",
    "평균기온 (°C)",
    "평균 최저기온 (°C)",
    "관측일수"
]

ranking_display["연도"] = (
    ranking_display["연도"]
    .astype(int)
)

for col in [
    "평균 최고기온 (°C)",
    "기간 중 최고기온 (°C)",
    "평균기온 (°C)",
    "평균 최저기온 (°C)"
]:

    ranking_display[col] = ranking_display[col].round(1)


st.dataframe(
    ranking_display,
    use_container_width=True,
    height=450
)


# =========================================================
# 시각화
# =========================================================

st.markdown("### 📈 연도별 평균 최고기온")

chart_data = (
    yearly
    .set_index("연도")[
        ["평균최고기온"]
    ]
    .sort_index()
)

st.bar_chart(
    chart_data,
    use_container_width=True
)


# =========================================================
# 상위 10개 연도
# =========================================================

st.markdown("### 🔥 가장 더웠던 TOP 10")

top10 = (
    yearly
    .sort_values(
        "평균최고기온",
        ascending=False
    )
    .head(10)
    .copy()
)

top10_chart = (
    top10
    .set_index("연도")[
        ["평균최고기온"]
    ]
)

st.bar_chart(
    top10_chart,
    use_container_width=True
)


# =========================================================
# 분석 기준 설명
# =========================================================

with st.expander("ℹ️ 이 분석은 어떻게 계산했나요?"):

    st.markdown("""
    **'가장 더웠던 해'의 기준은 해당 기간의 평균 최고기온입니다.**

    예를 들어 `7월 1일 ~ 7월 31일`을 선택하면,

    - 1990년 7월 1일~31일
    - 1991년 7월 1일~31일
    - 1992년 7월 1일~31일
    - ...
    - 2025년 7월 1일~31일

    을 각각 계산합니다.

    그리고 각 연도의 **일별 최고기온 평균**을 비교해서
    가장 높은 연도를 '가장 더웠던 해'로 선정합니다.

    데이터가 일부 없는 연도의 경우 공정한 비교를 위해
    선택 기간의 절반 이상 데이터가 존재하는 연도만 사용합니다.
    """)


# =========================================================
# 데이터 정보
# =========================================================

with st.expander("📊 데이터 정보"):

    min_date = df["날짜"].min().strftime("%Y-%m-%d")
    max_date = df["날짜"].max().strftime("%Y-%m-%d")

    st.write(
        f"데이터 출처: **{data_source}**"
    )

    st.write(
        f"전체 데이터 기간: **{min_date} ~ {max_date}**"
    )

    st.write(
        f"전체 데이터 수: **{len(df):,}건**"
    )
:::
