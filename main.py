import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date

# =========================================================
# 페이지 설정
# =========================================================

st.set_page_config(
    page_title="서울 기온 연도 비교",
    page_icon="🌡️",
    layout="wide"
)

# =========================================================
# CSS
# =========================================================

st.markdown("""
<style>
    .stApp {
        background: #f7f9fc;
    }

    .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .main-title {
        font-size: 2.5rem;
        font-weight: 800;
        color: #172033;
        margin-bottom: 0.2rem;
    }

    .sub-title {
        color: #667085;
        font-size: 1.05rem;
        margin-bottom: 2rem;
    }

    .winner-card {
        background: linear-gradient(135deg, #ffffff 0%, #eef5ff 100%);
        border: 1px solid #dce6f5;
        border-radius: 22px;
        padding: 30px;
        margin: 20px 0;
        box-shadow: 0 8px 30px rgba(30, 60, 100, 0.08);
    }

    .winner-label {
        color: #667085;
        font-size: 1rem;
        margin-bottom: 8px;
    }

    .winner-year {
        color: #2563eb;
        font-size: 3.8rem;
        font-weight: 900;
        line-height: 1.1;
    }

    .winner-temp {
        color: #172033;
        font-size: 2rem;
        font-weight: 800;
    }

    .description {
        color: #667085;
        line-height: 1.7;
    }

    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #e5eaf2;
        border-radius: 16px;
        padding: 18px;
        box-shadow: 0 3px 12px rgba(30, 60, 100, 0.05);
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# GitHub CSV 주소
# =========================================================
#
# 아래 주소를 본인의 GitHub Raw 주소로 바꾸세요.
#
# 예:
# https://raw.githubusercontent.com/USERNAME/REPOSITORY/main/seoul%281%29.csv
#
# 파일명에 괄호가 있기 때문에 GitHub Raw URL에서는
# ( 를 %28
# ) 를 %29
# 로 적는 것이 안전합니다.
#

GITHUB_CSV_URL = ""

LOCAL_FILE = Path("seoul(1).csv")


# =========================================================
# 데이터 불러오기
# =========================================================

@st.cache_data
def load_data():

    # -----------------------------------------
    # 1. GitHub에서 불러오기
    # -----------------------------------------

    if GITHUB_CSV_URL.strip():

        try:
            df = pd.read_csv(
                GITHUB_CSV_URL,
                encoding="utf-8"
            )

            return df, "GitHub"

        except Exception:
            pass

    # -----------------------------------------
    # 2. Streamlit 프로젝트 폴더에서 불러오기
    # -----------------------------------------

    if LOCAL_FILE.exists():

        try:
            df = pd.read_csv(
                LOCAL_FILE,
                encoding="utf-8"
            )

            return df, "seoul(1).csv"

        except UnicodeDecodeError:

            df = pd.read_csv(
                LOCAL_FILE,
                encoding="cp949"
            )

            return df, "seoul(1).csv"


    return None, None


df, source = load_data()


# =========================================================
# 데이터가 없는 경우
# =========================================================

if df is None:

    st.error("❌ seoul(1).csv 파일을 찾을 수 없습니다.")

    st.markdown("""
    ### 해결 방법

    GitHub 저장소에 다음처럼 파일을 올려주세요.

    ```
    프로젝트/
    ├── main.py
    └── seoul(1).csv
    ```

    또는 `main.py`의 `GITHUB_CSV_URL`에
    GitHub Raw 주소를 입력해주세요.
    """)

    st.stop()


# =========================================================
# 컬럼명 정리
# =========================================================

df.columns = (
    df.columns
    .astype(str)
    .str.strip()
)


# =========================================================
# 필요한 컬럼 확인
# =========================================================

required_columns = [
    "날짜",
    "평균기온",
    "최저기온",
    "최고기온"
]

missing = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing:

    st.error(
        "❌ 필요한 컬럼이 없습니다: "
        + ", ".join(missing)
    )

    st.write("현재 CSV 컬럼:")
    st.write(list(df.columns))

    st.stop()


# =========================================================
# 데이터 전처리
# =========================================================

df["날짜"] = pd.to_datetime(
    df["날짜"],
    errors="coerce"
)

for column in [
    "평균기온",
    "최저기온",
    "최고기온"
]:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )


df = df.dropna(
    subset=["날짜"]
)

df["연도"] = df["날짜"].dt.year
df["월"] = df["날짜"].dt.month
df["일"] = df["날짜"].dt.day

df["월일"] = df["날짜"].dt.strftime(
    "%m-%d"
)


# =========================================================
# 제목
# =========================================================

st.markdown(
    '<div class="main-title">🌡️ 서울, 어느 해가 가장 더웠을까?</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    '원하는 날짜 범위를 선택하면 여러 해의 같은 기간을 비교합니다.'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# 사이드바
# =========================================================

st.sidebar.header("📅 비교할 기간")

st.sidebar.write(
    "예를 들어 7월 1일 ~ 7월 31일을 선택하면 "
    "모든 연도의 7월을 비교합니다."
)

start_date = st.sidebar.date_input(
    "시작 날짜",
    value=date(2020, 7, 1)
)

end_date = st.sidebar.date_input(
    "종료 날짜",
    value=date(2020, 7, 31)
)


# =========================================================
# 날짜 오류 확인
# =========================================================

if start_date > end_date:

    st.error(
        "❌ 시작 날짜가 종료 날짜보다 늦습니다."
    )

    st.stop()


# =========================================================
# 월-일 변환
# =========================================================

start_md = start_date.strftime("%m-%d")
end_md = end_date.strftime("%m-%d")


# =========================================================
# 기간 필터 함수
# =========================================================

def check_date_range(
    month_day,
    start_md,
    end_md
):

    # 일반적인 기간
    # 예: 07-01 ~ 07-31

    if start_md <= end_md:

        return (
            month_day >= start_md
            and
            month_day <= end_md
        )

    # 연말 → 연초
    # 예: 12-20 ~ 01-10

    return (
        month_day >= start_md
        or
        month_day <= end_md
    )


# =========================================================
# 선택 기간 데이터
# =========================================================

period_df = df[
    df["월일"].apply(
        lambda x:
        check_date_range(
            x,
            start_md,
            end_md
        )
    )
].copy()


# =========================================================
# 기간 자체가 없는 경우
# =========================================================

if period_df.empty:

    st.warning(
        "⚠️ 선택한 날짜 범위에 해당하는 데이터가 없습니다."
    )

    st.stop()


# =========================================================
# 예상 날짜 수
# =========================================================

expected_days = (
    end_date - start_date
).days + 1

minimum_days = max(
    1,
    int(expected_days * 0.5)
)


# =========================================================
# 연도별 계산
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


# =========================================================
# 데이터가 절반 이상 있는 연도만 사용
# =========================================================

yearly = yearly[
    yearly["관측일수"] >= minimum_days
].copy()


if yearly.empty:

    st.warning(
        "⚠️ 비교할 수 있는 연도가 없습니다."
    )

    st.stop()


# =========================================================
# 가장 더웠던 해 계산
# =========================================================

winner = yearly.loc[
    yearly["평균최고기온"].idxmax()
]

winner_year = int(
    winner["연도"]
)

winner_temp = float(
    winner["평균최고기온"]
)

winner_max_temp = float(
    winner["기간중최고기온"]
)


# =========================================================
# 결과
# =========================================================

st.markdown(
    '<div class="winner-card">',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="winner-label">'
    '🔥 선택한 기간에 가장 더웠던 해'
    '</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:

    st.markdown(
        f'<div class="winner-year">'
        f'{winner_year}년'
        f'</div>',
        unsafe_allow_html=True
    )

with col2:

    st.markdown(
        '<div class="winner-label">'
        '기간 평균 최고기온'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="winner-temp">'
        f'{winner_temp:.1f} °C'
        f'</div>',
        unsafe_allow_html=True
    )

st.markdown(
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# 주요 수치
# =========================================================

col1, col2, col3, col4 = st.columns(4)

with col1:

    st.metric(
        "🥇 가장 더운 해",
        f"{winner_year}년"
    )

with col2:

    st.metric(
        "🌡️ 평균 최고기온",
        f"{winner_temp:.1f} °C"
    )

with col3:

    st.metric(
        "🔥 기간 중 최고기온",
        f"{winner_max_temp:.1f} °C"
    )

with col4:

    st.metric(
        "📊 비교 연도",
        f"{len(yearly):,}개"
    )


# =========================================================
# 선택 기간
# =========================================================

st.markdown("### 📅 선택한 비교 기간")

st.info(
    f"매년 **{start_md} ~ {end_md}**를 비교했습니다."
)


# =========================================================
# 연도별 그래프
# =========================================================

st.markdown(
    "### 📊 연도별 평균 최고기온"
)

st.caption(
    "막대가 높을수록 해당 기간의 평균 최고기온이 높습니다."
)


chart_df = (
    yearly
    .sort_values("연도")
    .set_index("연도")
    [["평균최고기온"]]
)

st.bar_chart(
    chart_df,
    use_container_width=True
)


# =========================================================
# TOP 10
# =========================================================

st.markdown(
    "### 🔥 가장 더웠던 연도 TOP 10"
)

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
    .set_index("연도")
    [["평균최고기온"]]
)

st.bar_chart(
    top10_chart,
    use_container_width=True
)


# =========================================================
# 순위표
# =========================================================

st.markdown(
    "### 🏆 전체 연도 순위"
)

ranking = (
    yearly
    .sort_values(
        "평균최고기온",
        ascending=False
    )
    .reset_index(drop=True)
)

ranking.index = ranking.index + 1

ranking = ranking[
    [
        "연도",
        "평균최고기온",
        "기간중최고기온",
        "평균기온",
        "평균최저기온",
        "관측일수"
    ]
].copy()

ranking.columns = [
    "연도",
    "평균 최고기온 (°C)",
    "기간 중 최고기온 (°C)",
    "평균기온 (°C)",
    "평균 최저기온 (°C)",
    "관측일수"
]

for column in [
    "평균 최고기온 (°C)",
    "기간 중 최고기온 (°C)",
    "평균기온 (°C)",
    "평균 최저기온 (°C)"
]:

    ranking[column] = ranking[column].round(1)


st.dataframe(
    ranking,
    use_container_width=True,
    height=450
)


# =========================================================
# 분석 방법
# =========================================================

with st.expander(
    "ℹ️ 어떻게 '가장 더운 해'를 정하나요?"
):

    st.write(
        "선택한 날짜 범위의 **일별 최고기온 평균**을 "
        "연도별로 계산합니다."
    )

    st.write(
        "그 값이 가장 높은 연도를 "
        "'가장 더웠던 해'로 선정합니다."
    )

    st.write(
        f"예를 들어 {start_md} ~ {end_md}를 선택하면 "
        "각 연도의 같은 날짜 범위를 비교합니다."
    )

    st.write(
        "데이터가 너무 적은 연도는 공정한 비교를 위해 "
        "자동으로 제외합니다."
    )


# =========================================================
# 데이터 정보
# =========================================================

with st.expander(
    "📁 데이터 정보"
):

    min_date = df["날짜"].min().strftime(
        "%Y-%m-%d"
    )

    max_date = df["날짜"].max().strftime(
        "%Y-%m-%d"
    )

    st.write(
        f"데이터 출처: **{source}**"
    )

    st.write(
        f"전체 기간: **{min_date} ~ {max_date}**"
    )

    st.write(
        f"전체 데이터: **{len(df):,}건**"
    )
