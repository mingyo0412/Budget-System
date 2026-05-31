import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import calendar

# 로그인 상태 초기화
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

# ------------------
# 페이지 설정
# ------------------
st.set_page_config(
    page_title="Campus Budget AI",
    page_icon="💰",
    layout="wide"
)

# ------------------
# CSS
# ------------------
st.markdown("""
<style>

.main-title{
    text-align:center;
    font-size:42px;
    font-weight:bold;
    color:#2E86DE;
}

.sub-title{
    text-align:center;
    color:gray;
    margin-bottom:20px;
}

</style>
""", unsafe_allow_html=True)

# ------------------
# 로그인
# ------------------
# 로그인 상태 초기화
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

# 로그인 화면
if st.session_state["logged_in"] == False:

    st.title("💰 Campus Budget AI")

    username = st.text_input("아이디")
    password = st.text_input("비밀번호", type="password")

    if st.button("로그인"):

        st.session_state["logged_in"] = True
        st.rerun()

    st.stop()

# ------------------
# 제목
# ------------------
st.markdown(
    '<p class="main-title">💰 Campus Budget AI</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="sub-title">대학생 맞춤 소비관리 시스템</p>',
    unsafe_allow_html=True
)

# ------------------
# 예산 설정
# ------------------
st.sidebar.header("예산 설정")

monthly_budget = st.sidebar.number_input(
    "월 예산",
    min_value=0,
    value=600000,
    step=10000
)

fixed_cost = st.sidebar.number_input(
    "고정비",
    min_value=0,
    value=100000,
    step=1000
)

available_budget = monthly_budget - fixed_cost

# ------------------
# 날짜 계산
# ------------------
today = datetime.today()

days_in_month = calendar.monthrange(
    today.year,
    today.month
)[1]

remaining_days = max(
    days_in_month - today.day + 1,
    1
)

daily_budget = available_budget / remaining_days

# ------------------
# 상단 정보
# ------------------
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "월 예산",
        f"{monthly_budget:,}원"
    )

with col2:
    st.metric(
        "고정비",
        f"{fixed_cost:,}원"
    )

with col3:
    st.metric(
        "가용 예산",
        f"{available_budget:,}원"
    )

st.info(
    f"오늘 권장 지출액 : {daily_budget:,.0f}원"
)

# ------------------
# 소비 데이터 저장
# ------------------
if "expenses" not in st.session_state:
    st.session_state.expenses = pd.DataFrame(
        columns=["날짜", "금액", "카테고리"]
    )

# ------------------
# 소비 입력
# ------------------
st.subheader("📝 소비 내역 입력")

c1, c2, c3 = st.columns(3)

with c1:
    expense_date = st.date_input("날짜")

with c2:
    amount = st.number_input(
        "금액",
        min_value=0,
        step=1000
    )

with c3:
    category = st.selectbox(
        "카테고리",
        ["식비", "교통", "쇼핑", "문화", "교육", "기타"]
    )

if st.button("지출 추가"):

    new_row = pd.DataFrame(
        [[expense_date, amount, category]],
        columns=["날짜", "금액", "카테고리"]
    )

    st.session_state.expenses = pd.concat(
        [st.session_state.expenses, new_row],
        ignore_index=True
    )

    st.success("지출이 추가되었습니다.")

# ------------------
# 소비 내역
# ------------------
st.subheader("📋 소비 내역")

st.dataframe(
    st.session_state.expenses,
    use_container_width=True
)

# ------------------
# 예산 사용량
# ------------------
if len(st.session_state.expenses) > 0:
    total_spent = st.session_state.expenses["금액"].sum()
else:
    total_spent = 0

remaining_budget = available_budget - total_spent

st.subheader("📊 실시간 예산 현황")

usage_rate = 0

if available_budget > 0:
    usage_rate = min(total_spent / available_budget, 1.0)

st.progress(usage_rate)

st.write(f"사용 금액 : {total_spent:,.0f}원")
st.write(f"남은 예산 : {remaining_budget:,.0f}원")

# ------------------
# 파이차트
# ------------------
if len(st.session_state.expenses) > 0:

    st.subheader("🥧 소비 분석")

    category_sum = (
        st.session_state.expenses
        .groupby("카테고리")["금액"]
        .sum()
        .reset_index()
    )

    fig = px.pie(
        category_sum,
        names="카테고리",
        values="금액",
        title="카테고리별 소비 비율"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# ------------------
# 미래 소비 예측
# ------------------
st.subheader("📈 미래 소비 예측")

passed_days = today.day

if passed_days > 0:

    avg_daily = total_spent / passed_days

    predicted_spending = avg_daily * days_in_month

    predicted_balance = (
        available_budget
        - predicted_spending
    )

    st.write(
        f"일 평균 소비 : {avg_daily:,.0f}원"
    )

    st.write(
        f"예상 월말 지출 : {predicted_spending:,.0f}원"
    )

    st.write(
        f"예상 월말 잔액 : {predicted_balance:,.0f}원"
    )




