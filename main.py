import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date


# ============================================================
# 페이지 설정
# ============================================================

st.set_page_config(
    page_title="서울 더위 탐험대",
    page_icon="☀️",
    layout="wide"
)


# ============================================================
# 디자인
# ============================================================

st.markdown(
    "<style>"
    ".stApp {"
    "background: linear-gradient(180deg, #fffaf0 0%, #f7f9fc 55%, #eef5ff 100%);"
    "}"
    
    ".block-container {"
    "max-width: 1200px;"
    "padding-top: 2rem;"
    "padding-bottom: 4rem;"
    "}"

    ".hero {"
    "text-align: center;"
    "padding: 20px 10px 25px 10px;"
    "}"

    ".hero-emoji {"
    "font-size: 3.5rem;"
    "}"

    ".hero-title {"
    "font-size: 3rem;"
    "font-weight: 900;"
    "color: #172033;"
    "line-height: 1.2;"
    "}"

    ".orange {"
    "color: #ff6336;"
    "}"

    ".hero-subtitle {"
    "font-size: 1.1rem;"
    "color: #667085;"
    "margin-top: 12px;"
    "line-height: 1.7;"
    "}"

    ".winner-card {"
    "background: linear-gradient(135deg, #fff4bf, #ffd59b, #ffb0a0);"
    "border-radius: 30px;"
    "padding: 40px 20px;"
    "margin: 25px 0;"
    "text-align: center;"
    "border: 2px solid white;"
    "box-shadow: 0 15px 45px rgba(255,100,60,0.20);"
    "}"

    ".winner-label {"
    "font-size: 1.1rem;"
    "font-weight: 800;"
    "color: #7a4a0a;"
    "}"

    ".winner-year {"
    "font-size: 5rem;"
    "font-weight: 900;"
    "color: #d94801;"
    "line-height: 1.1;"
    "}"

    ".winner-temp {"
    "font-size: 2rem;"
    "font-weight: 900;"
    "color: #542300;"
    "margin-top: 10px;"
    "}"

    ".winner-message {"
    "font-size: 1.2rem;"
    "font-weight: 800;"
    "color: #703400;"
    "margin-top: 15px;"
    "}"

    ".stat-card {"
    "background: white;"
    "border-radius: 20px;"
    "padding: 22px;"
    "border: 1px solid #e5eaf2;"
    "box-shadow: 0 5px 20px rgba(30,60,100,0.06);"
    "text-align: center;"
    "min-height: 145px;"
    "}"

    ".stat-icon {"
    "font-size: 2rem;"
    "}"

    ".stat-label {"
    "color: #667085;"
    "font-size: 0.9rem;"
    "margin-top: 8px;"
    "}"

    ".stat-value {"
    "color: #172033;"
    "font-size: 1.7rem;"
    "font-weight: 900;"
    "margin-top: 5px;"
    "}"

    ".rank-card {"
    "background: white;"
    "border-radius: 18px;"
    "padding: 18px 22px;"
    "margin-bottom: 12px;"
    "border: 1px solid #e6eaf0;"
    "box-shadow: 0 4px 15px rgba(30,60,100,0.05);"
    "}"

    ".rank-year {"
    "font-size: 1.25rem;"
    "font-weight: 800;"
    "}"

    ".rank-temp {"
    "font-size: 1.25rem;"
    "font-weight: 900;"
    "color: #ef5b25;"
    "}"

    ".result-box {"
    "background: white;"
    "border-radius: 20px;"
    "padding: 25px;"
    "border: 1px solid #e5eaf2;"
    "line-height: 1.8;"
    "}"

    "@media (max-width: 768px) {"
    ".hero-title {"
    "font-size: 2.1rem;"
    "}"
    ".hero-emoji {"
    "font-size: 2.8rem;"
    "}"
    ".winner-year {"
    "font-size: 3.8rem;"
    "}"
    ".winner-temp {"
    "font-size: 1.6rem;"
    "}"
    "}"

    "</style>",
    unsafe_allow_html=True
)


# ============================================================
# CSV 위치
# ============================================================

CSV_FILE = Path(__file__).parent / "seoul.csv"


# ============================================================
# 데이터 불러오기
# ============================================================

@st.cache_data
def load_data():

    if not CSV_FILE.exists():
        return None

    try:
        return pd.read_csv(
            CSV_FILE,
            encoding="utf-8"
        )

    except UnicodeDecodeError:

        try:
            return pd.read_csv(
                CSV_FILE,
                encoding="cp949"
            )
        except Exception:
            return None

    except Exception:
        return None


df = load_data()


# ============================================================
# 파일 확인
# ============================================================

if df is None:

    st.error("❌ seoul.csv 파일을 찾을 수 없습니다.")

    st.markdown(
        "### 📁 GitHub 파일 구조를 확인해주세요."
    )

    st.code(
        "seoultemp/\n"
        "├── main.py\n"
        "├── seoul.csv\n"
        "└── requirements.txt"
    )

    st.info(
        "⚠️ 파일 이름은 반드시 seoul.csv 여야 합니다."
    )

    st.stop()


# ============================================================
# 컬럼명 정리
# ============================================================

df.columns = (
    df.columns
    .astype(str)
    .str.strip()
)


# ============================================================
# 필수 컬럼 확인
# ============================================================

required_columns = [
    "날짜",
    "평균기온",
    "최저기온",
    "최고기온"
]

missing_columns = []

for column in required_columns:

    if column not in df.columns:
        missing_columns.append(column)


if len(missing_columns) > 0:

    st.error(
        "❌ 필요한 컬럼이 없습니다: "
        + ", ".join(missing_columns)
    )

    st.write(
        "현재 CSV 컬럼:",
        list(df.columns)
    )

    st.stop()


# ============================================================
# 데이터 전처리
# ============================================================

df["날짜"] = (
    df["날짜"]
    .astype(str)
    .str.strip()
)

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
).copy()


# ============================================================
# 날짜 정보 생성
# ============================================================

df["연도"] = df["날짜"].dt.year
df["월"] = df["날짜"].dt.month
df["일"] = df["날짜"].dt.day

df["월일"] = df["날짜"].dt.strftime(
    "%m-%d"
)


# ============================================================
# 제목
# ============================================================

st.markdown(
    "<div class='hero'>"
    "<div class='hero-emoji'>☀️ 🔥 🌡️</div>"
    "<div class='hero-title'>"
    "서울 <span class='orange'>더위 탐험대</span>"
    "</div>"
    "<div class='hero-subtitle'>"
    "같은 날짜를 여러 해와 비교해서<br>"
    "<b>가장 뜨거웠던 해</b>를 찾아보세요! 🕵️‍♂️"
    "</div>"
    "</div>",
    unsafe_allow_html=True
)


# ============================================================
# 사이드바
# ============================================================

st.sidebar.markdown(
    "## 📅 비교 날짜 선택"
)

st.sidebar.write(
    "같은 월·일 기간을 모든 연도와 비교합니다."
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

st.sidebar.info(
    "💡 예시\n\n"
    "7월 1일 ~ 7월 31일을 선택하면 "
    "각 연도의 7월을 비교합니다. 🔥"
)


# ============================================================
# 날짜 오류
# ============================================================

if start_date > end_date:

    st.error(
        "🚨 시작 날짜가 종료 날짜보다 늦습니다."
    )

    st.stop()


# ============================================================
# 월-일
# ============================================================

start_md = start_date.strftime("%m-%d")
end_md = end_date.strftime("%m-%d")


# ============================================================
# 날짜 범위 함수
# ============================================================

def is_in_range(
    month_day,
    start_md,
    end_md
):

    if start_md <= end_md:

        return (
            month_day >= start_md
            and
            month_day <= end_md
        )

    return (
        month_day >= start_md
        or
        month_day <= end_md
    )


# ============================================================
# 선택 기간 데이터
# ============================================================

period_df = df[
    df["월일"].apply(
        lambda value:
        is_in_range(
            value,
            start_md,
            end_md
        )
    )
].copy()


if period_df.empty:

    st.warning(
        "😢 선택한 기간의 데이터가 없습니다."
    )

    st.stop()


# ============================================================
# 기간 일수
# ============================================================

expected_days = (
    end_date - start_date
).days + 1


minimum_days = max(
    1,
    int(expected_days * 0.5)
)


# ============================================================
# 연도별 계산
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
# 충분한 데이터가 있는 연도만 사용
# ============================================================

yearly = yearly[
    yearly["관측일수"] >= minimum_days
].copy()


if yearly.empty:

    st.warning(
        "😢 비교할 수 있는 연도가 없습니다."
    )

    st.stop()


# ============================================================
# 가장 더운 해
# ============================================================

winner_index = (
    yearly["평균최고기온"]
    .idxmax()
)

winner = yearly.loc[
    winner_index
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
# 분위기 문구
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
# 풍선
# ============================================================

if "celebrated" not in st.session_state:

    st.session_state["celebrated"] = False


if not st.session_state["celebrated"]:

    st.balloons()

    st.session_state["celebrated"] = True


# ============================================================
# 우승자 카드
# ============================================================

winner_html = (
    "<div class='winner-card'>"
    "<div class='winner-label'>"
    "🏆 이 기간의 가장 뜨거운 챔피언"
    "</div>"
    "<div class='winner-year'>"
    + str(winner_year)
    + "년"
    "</div>"
    "<div class='winner-temp'>"
    "🌡️ 평균 최고기온 "
    + f"{winner_temp:.1f}"
    + "°C"
    "</div>"
    "<div class='winner-message'>"
    + message
    + "</div>"
    "</div>"
)

st.markdown(
    winner_html,
    unsafe_allow_html=True
)


# ============================================================
# 통계 카드
# ============================================================

col1, col2, col3, col4 = st.columns(4)


with col1:

    html = (
        "<div class='stat-card'>"
        "<div class='stat-icon'>🥇</div>"
        "<div class='stat-label'>가장 더운 해</div>"
        "<div class='stat-value'>"
        + str(winner_year)
        + "년"
        "</div>"
        "</div>"
    )

    st.markdown(
        html,
        unsafe_allow_html=True
    )


with col2:

    html = (
        "<div class='stat-card'>"
        "<div class='stat-icon'>🌡️</div>"
        "<div class='stat-label'>평균 최고기온</div>"
        "<div class='stat-value'>"
        + f"{winner_temp:.1f}"
        + "°C"
        "</div>"
        "</div>"
    )

    st.markdown(
        html,
        unsafe_allow_html=True
    )


with col3:

    html = (
        "<div class='stat-card'>"
        "<div class='stat-icon'>🔥</div>"
        "<div class='stat-label'>기간 중 최고기온</div>"
        "<div class='stat-value'>"
        + f"{winner_max:.1f}"
        + "°C"
        "</div>"
        "</div>"
    )

    st.markdown(
        html,
        unsafe_allow_html=True
    )


with col4:

    html = (
        "<div class='stat-card'>"
        "<div class='stat-icon'>📚</div>"
        "<div class='stat-label'>비교한 연도</div>"
        "<div class='stat-value'>"
        + f"{len(yearly):,}"
        + "개"
        "</div>"
        "</div>"
    )

    st.markdown(
        html,
        unsafe_allow_html=True
    )


# ============================================================
# 선택 기간
# ============================================================

st.markdown(
    "## 📅 우리가 비교한 기간"
)

st.success(
    "🎯 "
    + start_md
    + " ~ "
    + end_md
    + " 기간을 모든 연도에서 비교했습니다!"
)


# ============================================================
# 연도별 그래프
# ============================================================

st.markdown(
    "## 📊 연도별 평균 최고기온"
)

st.caption(
    "🔥 막대가 높을수록 해당 기간이 더 뜨거웠습니다."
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


# ============================================================
# TOP 10
# ============================================================

st.markdown(
    "## 🔥 역대 더위 TOP 10"
)

st.caption(
    "🏆 평균 최고기온이 높은 순서입니다."
)


top10 = (
    yearly
    .sort_values(
        "평균최고기온",
        ascending=False
    )
    .head(10)
    .reset_index(drop=True)
)


medals = [
    "🥇",
    "🥈",
    "🥉",
    "4️⃣",
    "5️⃣",
    "6️⃣",
    "7️⃣",
    "8️⃣",
    "9️⃣",
    "🔟"
]


for i in range(len(top10)):

    row = top10.iloc[i]

    rank = i + 1

    if rank == 1:
        background = "#fff1bd"

    elif rank == 2:
        background = "#f1f3f5"

    elif rank == 3:
        background = "#ffe1c2"

    else:
        background = "#ffffff"

    rank_html = (
        "<div class='rank-card' "
        "style='background:"
        + background
        + ";'>"

        "<div style='"
        "display:flex;"
        "justify-content:space-between;"
        "align-items:center;"
        "'>"

        "<div class='rank-year'>"
        + medals[i]
        + " "
        + str(int(row["연도"]))
        + "년"
        + "</div>"

        "<div class='rank-temp'>"
        + f"{row['평균최고기온']:.1f}"
        + "°C"
        + "</div>"

        "</div>"
        "</div>"
    )

    st.markdown(
        rank_html,
        unsafe_allow_html=True
    )


# ============================================================
# TOP 10 그래프
# ============================================================

st.markdown(
    "### 📈 TOP 10 한눈에 보기"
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


# ============================================================
# 1위 vs 2위
# ============================================================

st.markdown(
    "## 🕵️ 오늘의 날씨 탐정 결과"
)


if len(top10) >= 2:

    second_temp = float(
        top10.iloc[1]["평균최고기온"]
    )

    difference = (
        winner_temp
        - second_temp
    )

    if difference >= 2:

        detective_message = (
            "😱 "
            + str(winner_year)
            + "년이 압도적인 1위입니다! "
            + "2위보다 무려 "
            + f"{difference:.1f}"
            + "°C 높았어요."
        )

    elif difference >= 1:

        detective_message = (
            "🔥 "
            + str(winner_year)
            + "년이 꽤 여유롭게 1위를 차지했습니다! "
            + "2위와 "
            + f"{difference:.1f}"
            + "°C 차이예요."
        )

    else:

        detective_message = (
            "👀 엄청난 접전입니다! "
            + str(winner_year)
            + "년이 1위지만 "
            + "2위와 단 "
            + f"{difference:.1f}"
            + "°C 차이예요."
        )

else:

    detective_message = (
        "🏆 "
        + str(winner_year)
        + "년이 가장 뜨거운 해입니다!"
    )


result_html = (
    "<div class='result-box'>"
    "<h3>🕵️‍♂️ 분석 완료!</h3>"
    "<p style='font-size:1.2rem;font-weight:700;'>"
    + detective_message
    + "</p>"
    "<p>"
    "선택한 기간 동안 각 연도의 "
    "<b>일별 최고기온 평균</b>을 계산해서 "
    "가장 높은 연도를 찾았습니다."
    "</p>"
    "</div>"
)


st.markdown(
    result_html,
    unsafe_allow_html=True
)


# ============================================================
# 계산 방법
# ============================================================

with st.expander(
    "🔍 어떻게 계산했나요?"
):

    st.markdown(
        "### 🧠 분석 방법"
    )

    st.write(
        "① 사용자가 날짜 범위를 선택합니다."
    )

    st.write(
        "예: "
        + start_md
        + " ~ "
        + end_md
    )

    st.write(
        "② 모든 연도에서 같은 월·일 범위를 찾습니다."
    )

    st.write(
        "③ 각 연도의 해당 기간 동안 "
        "일별 최고기온 평균을 계산합니다."
    )

    st.write(
        "④ 평균 최고기온이 가장 높은 연도가 "
        "🏆 가장 더운 해가 됩니다."
    )

    st.write(
        "⑤ 데이터가 선택 기간의 절반보다 적은 연도는 "
        "비교에서 제외합니다."
    )


# ============================================================
# 데이터 정보
# ============================================================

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
        "📌 파일: seoul.csv"
    )

    st.write(
        "📅 전체 데이터 기간: "
        + min_date
        + " ~ "
        + max_date
    )

    st.write(
        "📊 전체 데이터 수: "
        + f"{len(df):,}"
        + "건"
    )


# ============================================================
# 푸터
# ============================================================

st.markdown(
    "---"
)

st.markdown(
    "<div style='"
    "text-align:center;"
    "padding:25px 10px;"
    "color:#98A2B3;"
    "line-height:1.8;"
    "'>"
    "☀️ <b>서울 더위 탐험대</b> 🔥"
    "<br>"
    "Data 📊 → Analysis 🧠 → Winner 🏆"
    "<br>"
    "🌡️ 서울 기온 데이터를 재미있게 탐험해보세요!"
    "</div>",
    unsafe_allow_html=True
)
