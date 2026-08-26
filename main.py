import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date


# ============================================================
# 1. 페이지 설정
# ============================================================

st.set_page_config(
    page_title="서울 더위 탐험대 ☀️",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. CSS 디자인
# ============================================================

st.markdown(
    """
    <style>

    /* --------------------------------------------------------
       전체 화면
    -------------------------------------------------------- */

    .stApp {
        background:
            radial-gradient(
                circle at 10% 10%,
                rgba(255, 205, 80, 0.20),
                transparent 25%
            ),
            radial-gradient(
                circle at 90% 15%,
                rgba(255, 100, 80, 0.15),
                transparent 25%
            ),
            linear-gradient(
                180deg,
                #fffaf0 0%,
                #f8faff 50%,
                #eef5ff 100%
            );
    }

    .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }


    /* --------------------------------------------------------
       메인 타이틀
    -------------------------------------------------------- */

    .hero {
        text-align: center;
        padding: 25px 10px 20px 10px;
    }

    .hero-emoji {
        font-size: 4rem;
        margin-bottom: 5px;
    }

    .hero-title {
        font-size: 3.2rem;
        font-weight: 900;
        color: #172033;
        letter-spacing: -2px;
        line-height: 1.2;
    }

    .hero-title .orange {
        color: #ff6336;
    }

    .hero-subtitle {
        font-size: 1.1rem;
        color: #667085;
        margin-top: 12px;
        line-height: 1.6;
    }


    /* --------------------------------------------------------
       결과 카드
    -------------------------------------------------------- */

    .winner-card {
        position: relative;

        background:
            radial-gradient(
                circle at 20% 15%,
                rgba(255,255,255,0.90),
                transparent 22%
            ),
            linear-gradient(
                135deg,
                #fff4bf 0%,
                #ffd59b 45%,
                #ffb0a0 100%
            );

        border-radius: 30px;

        padding: 40px 25px;

        margin: 25px 0;

        text-align: center;

        border: 2px solid rgba(255,255,255,0.85);

        box-shadow:
            0 18px 50px rgba(255, 110, 60, 0.20),
            inset 0 1px 0 rgba(255,255,255,0.8);
    }

    .winner-label {
        font-size: 1.1rem;
        font-weight: 800;
        color: #7a4a0a;
    }

    .winner-year {
        font-size: 5.5rem;
        font-weight: 1000;
        color: #d94801;
        line-height: 1.05;
        letter-spacing: -4px;
        margin-top: 5px;
    }

    .winner-temp {
        font-size: 2.2rem;
        font-weight: 900;
        color: #542300;
        margin-top: 10px;
    }

    .winner-message {
        font-size: 1.2rem;
        font-weight: 800;
        color: #703400;
        margin-top: 15px;
    }


    /* --------------------------------------------------------
       통계 카드
    -------------------------------------------------------- */

    .stat-card {
        background: rgba(255,255,255,0.90);

        border-radius: 20px;

        padding: 22px;

        border: 1px solid #e5eaf2;

        box-shadow:
            0 7px 22px rgba(30,60,100,0.06);

        text-align: center;

        min-height: 150px;
    }

    .stat-icon {
        font-size: 2rem;
    }

    .stat-label {
        color: #667085;
        font-size: 0.9rem;
        margin-top: 8px;
    }

    .stat-value {
        color: #172033;
        font-size: 1.8rem;
        font-weight: 900;
        margin-top: 5px;
    }


    /* --------------------------------------------------------
       TOP 카드
    -------------------------------------------------------- */

    .rank-card {
        background: white;

        border-radius: 18px;

        padding: 18px 22px;

        margin-bottom: 12px;

        border: 1px solid #e6eaf0;

        box-shadow:
            0 5px 18px rgba(30,60,100,0.05);
    }

    .rank-left {
        font-size: 1.25rem;
        font-weight: 800;
    }

    .rank-number {
        font-size: 2rem;
        margin-right: 10px;
    }

    .rank-temp {
        font-size: 1.25rem;
        font-weight: 900;
        color: #ef5b25;
    }


    /* --------------------------------------------------------
       설명 카드
    -------------------------------------------------------- */

    .explanation {
        background: rgba(255,255,255,0.85);

        border-radius: 20px;

        padding: 25px;

        border: 1px solid #e5eaf2;

        line-height: 1.8;
    }


    /* --------------------------------------------------------
       Streamlit metric
    -------------------------------------------------------- */

    [data-testid="stMetric"] {
        background: white;

        border: 1px solid #e5eaf2;

        border-radius: 16px;

        padding: 18px;

        box-shadow:
            0 4px 15px rgba(30,60,100,0.05);
    }


    /* --------------------------------------------------------
       버튼
    -------------------------------------------------------- */

    .stButton > button {
        border-radius: 14px;
        font-weight: 800;
    }


    /* --------------------------------------------------------
       모바일
    -------------------------------------------------------- */

    @media (max-width: 768px) {

        .hero-title {
            font-size: 2.1rem;
            letter-spacing: -1px;
        }

        .hero-emoji {
            font-size: 3rem;
        }

        .hero-subtitle {
            font-size: 0.95rem;
        }

        .winner-card {
            padding: 30px 15px;
        }

        .winner-year {
            font-size: 4rem;
        }

        .winner-temp {
            font-size: 1.7rem;
        }

        .winner-message {
            font-size: 1rem;
        }

    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 3. CSV 파일 설정
# ============================================================

# GitHub 저장소 구조가 다음과 같다고 가정합니다.
#
# seoultemp/
# ├── main.py
# ├── seoul.csv
# └── requirements.txt
#
# main.py와 같은 폴더에서 seoul.csv를 찾습니다.

CSV_FILE = Path(__file__).parent / "seoul.csv"


# ============================================================
# 4. CSV 불러오기
# ============================================================

@st.cache_data
def load_data():

    if not CSV_FILE.exists():
        return None

    # UTF-8
    try:
        data = pd.read_csv(
            CSV_FILE,
            encoding="utf-8"
        )

        return data

    except UnicodeDecodeError:

        pass

    # CP949
    try:
        data = pd.read_csv(
            CSV_FILE,
            encoding="cp949"
        )

        return data

    except Exception:

        return None


df = load_data()


# ============================================================
# 5. CSV가 없을 때
# ============================================================

if df is None:

    st.error(
        "❌ seoul.csv 파일을 찾을 수 없습니다."
    )

    st.markdown(
        """
        ### 📁 GitHub 파일 구조를 확인해주세요.

        저장소가 아래처럼 되어 있어야 합니다.

        ```text
        seoultemp/
        │
        ├── main.py
        ├── seoul.csv
        └── requirements.txt
        ```

        **중요!**

        파일 이름은 정확하게:

        `seoul.csv`

        여야 합니다.

        `seoul(1).csv` ❌

        `seoul.csv` ⭕

        """

    )

    st.stop()


# ============================================================
# 6. 컬럼명 정리
# ============================================================

df.columns = (
    df.columns
    .astype(str)
    .str.strip()
)


# ============================================================
# 7. 필수 컬럼 확인
# ============================================================

required_columns = [
    "날짜",
    "평균기온",
    "최저기온",
    "최고기온"
]

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]


if missing_columns:

    st.error(
        "❌ CSV에 필요한 컬럼이 없습니다."
    )

    st.write(
        "없는 컬럼:",
        missing_columns
    )

    st.write(
        "현재 CSV 컬럼:",
        list(df.columns)
    )

    st.stop()


# ============================================================
# 8. 데이터 전처리
# ============================================================

# 날짜의 앞뒤 공백 / 탭 제거
df["날짜"] = (
    df["날짜"]
    .astype(str)
    .str.strip()
)


# 날짜 변환
df["날짜"] = pd.to_datetime(
    df["날짜"],
    errors="coerce"
)


# 기온 숫자 변환
for column in [
    "평균기온",
    "최저기온",
    "최고기온"
]:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )


# 날짜 없는 행 제거
df = df.dropna(
    subset=["날짜"]
).copy()


# 연도
df["연도"] = df["날짜"].dt.year

# 월
df["월"] = df["날짜"].dt.month

# 일
df["일"] = df["날짜"].dt.day

# 월-일
df["월일"] = df["날짜"].dt.strftime(
    "%m-%d"
)


# ============================================================
# 9. 제목
# ============================================================

st.markdown(
    """
    <div class="hero">

        <div class="hero-emoji">
            ☀️ 🔥 🌡️
        </div>

        <div class="hero-title">
            서울 <span class="orange">더위 탐험대</span>
        </div>

        <div class="hero-subtitle">
            같은 날짜를 여러 해와 비교해서
            <br>
            <b>가장 뜨거웠던 해</b>를 찾아보세요! 🕵️‍♂️
        </div>

    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 10. 사이드바
# ============================================================

st.sidebar.markdown(
    "## 📅 비교 날짜를 골라주세요!"
)

st.sidebar.write(
    "예를 들어 7월 1일 ~ 7월 31일을 선택하면 "
    "모든 연도의 같은 기간을 비교합니다."
)

st.sidebar.markdown("---")


start_date = st.sidebar.date_input(
    "🌱 시작 날짜",
    value=date(2020, 7, 1)
)


end_date = st.sidebar.date_input(
    "🌻 종료 날짜",
    value=date(2020, 7, 31)
)


st.sidebar.markdown("---")


st.sidebar.success(
    "💡 TIP\n\n"
    "7월 전체뿐만 아니라\n"
    "폭염이 발생했던 특정 날짜도 비교해보세요! 🔥"
)


# ============================================================
# 11. 날짜 오류 확인
# ============================================================

if start_date > end_date:

    st.error(
        "🚨 시작 날짜가 종료 날짜보다 늦습니다!"
    )

    st.stop()


# ============================================================
# 12. 날짜를 MM-DD로 변환
# ============================================================

start_md = start_date.strftime(
    "%m-%d"
)

end_md = end_date.strftime(
    "%m-%d"
)


# ============================================================
# 13. 날짜 범위 함수
# ============================================================

def is_in_range(
    month_day,
    start_md,
    end_md
):

    # 일반적인 범위
    #
    # 07-01 → 07-31
    #

    if start_md <= end_md:

        return (
            month_day >= start_md
            and
            month_day <= end_md
        )

    # 연말 → 연초
    #
    # 12-20 → 01-10
    #

    return (
        month_day >= start_md
        or
        month_day <= end_md
    )


# ============================================================
# 14. 선택한 날짜만 추출
# ============================================================

period_df = df[
    df["월일"].apply(
        lambda x:
        is_in_range(
            x,
            start_md,
            end_md
        )
    )
].copy()


# ============================================================
# 15. 데이터가 없으면
# ============================================================

if period_df.empty:

    st.warning(
        "😢 선택한 기간의 데이터를 찾지 못했습니다."
    )

    st.stop()


# ============================================================
# 16. 예상 날짜 수
# ============================================================

expected_days = (
    end_date - start_date
).days + 1


# ============================================================
# 17. 연도별 분석
# ============================================================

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


# ============================================================
# 18. 데이터가 충분한 연도만 사용
# ============================================================

minimum_days = max(
    1,
    int(expected_days * 0.5)
)


yearly = yearly[
    yearly["관측일수"] >= minimum_days
].copy()


if yearly.empty:

    st.warning(
        "😢 충분한 데이터가 있는 연도를 찾지 못했습니다."
    )

    st.stop()


# ============================================================
# 19. 가장 더운 해 찾기
# ============================================================

winner = yearly.loc[
    yearly["평균최고기온"].idxmax()
]


winner_year = int(
    winner["연도"]
)


winner_temp = float(
    winner["평균최고기온"]
)


winner_max = float(
    winner["기간중최고기온"]
)


# ============================================================
# 20. 재미있는 메시지
# ============================================================

if winner_temp >= 35:

    message = (
        "🔥🔥🔥 역대급으로 뜨거운 기간이었어요!"
    )

elif winner_temp >= 30:

    message = (
        "🥵 정말 뜨거운 기간이었네요!"
    )

elif winner_temp >= 25:

    message = (
        "☀️ 제대로 여름다운 더위였어요!"
    )

elif winner_temp >= 20:

    message = (
        "🌤️ 따뜻하고 포근한 기간이었어요!"
    )

else:

    message = (
        "🌿 생각보다 선선한 기간이었어요!"
    )


# ============================================================
# 21. 풍선 효과
# ============================================================

if "celebrated" not in st.session_state:

    st.session_state["celebrated"] = False


if not st.session_state["celebrated"]:

    st.balloons()

    st.session_state["celebrated"] = True


# ============================================================
# 22. 우승자 카드
# ============================================================

st.markdown(
    f"""
    <div class="winner-card">

        <div class="winner-label">
            🏆 이 기간의 가장 뜨거운 챔피언
        </div>

        <div class="winner-year">
            {winner_year}년
        </div>

        <div class="winner-temp">
            🌡️ 평균 최고기온 {winner_temp:.1f}°C
        </div>

        <div class="winner-message">
            {message}
        </div>

    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 23. 통계 카드
# ============================================================

col1, col2, col3, col4 = st.columns(4)


with col1:

    st.markdown(
        f"""
        <div class="stat-card">

            <div class="stat-icon">
                🥇
            </div>

            <div class="stat-label">
                가장 더운 해
            </div>

            <div class="stat-value">
                {winner_year}년
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


with col2:

    st.markdown(
        f"""
        <div class="stat-card">

            <div class="stat-icon">
                🌡️
            </div>

            <div class="stat-label">
                평균 최고기온
            </div>

            <div class="stat-value">
                {winner_temp:.1f}°C
            </div>

        </div>
        """,
        unsafe_allow_html=True
    )


with col3:

    st.markdown(
        f"""
        <div class="stat-card">

            <div class="stat-icon">
                🔥
            </div>

            <div class="stat-label">
