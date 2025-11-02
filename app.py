import streamlit as st

# ---------------- 계산 함수 ----------------
def bmi(height_cm, weight_kg):
    h = height_cm / 100
    return weight_kg / (h ** 2)

def bmi_cat(b):
    if b < 18.5: return "저체중"
    if b < 23: return "정상"
    if b < 25: return "과체중"
    return "비만"

def bmr_mifflin(age, sex, height_cm, weight_kg):
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    return base + 5 if sex == "남" else base - 161

def tdee(bmr, activity_level):
    factors = {"아예 안함":1.2, "주 1~3회 운동":1.375, "주 3~5회 운동":1.55, "주 6~7회 운동":1.725}
    return bmr * factors.get(activity_level, 1.55)

# ---------------- DB ----------------
FOOD_DB = {
    "현미밥": {"kcal":220,"P":4.5,"C":46,"F":1.6},
    "닭가슴살": {"kcal":165,"P":31,"C":0,"F":3.6},
    "사과": {"kcal":95,"P":0.5,"C":25,"F":0.3},
    "계란": {"kcal":75,"P":6.3,"C":0.6,"F":5.3},
    "두부": {"kcal":94,"P":10,"C":3,"F":5}
}
ACTIVITY_DB = {"걷기":3.3, "조깅":7.0, "스쿼트":6.0, "수영":8.0, "사이클":6.5}
ACTIVITY_LEVELS = ["아예 안함","주 1~3회 운동","주 3~5회 운동","주 6~7회 운동"]

# ---------------- 페이지 설정 ----------------
st.set_page_config(page_title="🌿 건강 관리 도우미", layout="centered")
st.markdown("<h1 style='text-align:center; color:#2C7A7B;'>🌿 건강 관리 도우미</h1>", unsafe_allow_html=True)

# ---------------- 기본 정보 ----------------
with st.expander("📋 기본 정보 입력", expanded=True):
    c1, c2 = st.columns(2)
    with c1:
        name = st.text_input("이름", "사용자")
        age = st.number_input("나이", 0, 120, 25)
        sex = st.radio("성별", ["남", "여"], horizontal=True)
    with c2:
        height = st.number_input("키 (cm)", 100, 250, 170)
        weight = st.number_input("몸무게 (kg)", 30, 200, 65)
        activity = st.selectbox("활동 수준", ACTIVITY_LEVELS)

    if st.button("기초대사량 계산하기", use_container_width=True, type="primary"):
        b = bmi(height, weight)
        bmr = bmr_mifflin(age, sex, height, weight)
        kcal = tdee(bmr, activity)
        st.success(f"**{name}**님의 결과 🌱")
        st.markdown(f"""
        - **BMI**: {b:.1f} ({bmi_cat(b)})
        - **BMR**: {bmr:.0f} kcal
        - **TDEE(일일 총 소비량)**: {kcal:.0f} kcal
        """)

# ---------------- 세션 초기화 ----------------
if "foods" not in st.session_state:
    st.session_state.foods = []
if "activities" not in st.session_state:
    st.session_state.activities = []

# ---------------- 식단 입력 ----------------
st.divider()
st.subheader("🍚 오늘의 식단 기록")

c1, c2, c3 = st.columns([2,1,1])
with c1:
    food = st.selectbox("음식 선택", list(FOOD_DB.keys()))
with c2:
    serv = st.number_input("인분", 0.1, 10.0, 1.0)
with c3:
    st.write("")  # spacing
    if st.button("추가 🍴", use_container_width=True):
        f = FOOD_DB[food]
        entry = {k: v * serv for k, v in f.items()}
        entry["name"] = food
        st.session_state.foods.append(entry)
        st.toast(f"{food} {serv}인분 추가됨!", icon="🍱")

if st.session_state.foods:
    st.write("**식단 요약**")
    total_kcal = 0
    for f in st.session_state.foods:
        st.write(f"- {f['name']} {f['kcal']:.0f} kcal (P{f['P']:.1f} / C{f['C']:.1f} / F{f['F']:.1f})")
        total_kcal += f["kcal"]
    st.info(f"총 섭취 열량: {total_kcal:.0f} kcal")

# ---------------- 운동 입력 ----------------
st.divider()
st.subheader("🏃 오늘의 운동 기록")

c1, c2, c3 = st.columns([2,1,1])
with c1:
    act = st.selectbox("운동 선택", list(ACTIVITY_DB.keys()))
with c2:
    minutes = st.number_input("운동 시간(분)", 10, 300, 30)
with c3:
    if st.button("추가 💪", use_container_width=True):
        met = ACTIVITY_DB[act]
        burn = met * weight * (minutes / 60)
        st.session_state.activities.append({"name": act, "minutes": minutes, "kcal_out": burn})
        st.toast(f"{act} {minutes}분 기록됨!", icon="🔥")

if st.session_state.activities:
    st.write("**운동 요약**")
    total_out = 0
    for a in st.session_state.activities:
        st.write(f"- {a['name']} {a['minutes']}분 → {a['kcal_out']:.0f} kcal 소모")
        total_out += a["kcal_out"]
    st.info(f"총 소모 열량: {total_out:.0f} kcal")

# ---------------- 결과 요약 ----------------
st.divider()
if st.button("📊 하루 합계 보기", use_container_width=True):
    total_in = sum(f["kcal"] for f in st.session_state.foods)
    total_out = sum(a["kcal_out"] for a in st.session_state.activities)
    net = total_in - total_out
    st.markdown(f"""
    ### 🌈 오늘의 요약
    - 섭취 열량: **{total_in:.0f} kcal**
    - 소모 열량: **{total_out:.0f} kcal**
    - 순칼로리: **{net:.0f} kcal**
    """)
    if net > 0:
        st.warning("🔥 오늘은 섭취가 소모보다 많아요! 운동이나 식단 조절을 고려해봐요.")
    else:
        st.success("💪 소모량이 더 많아요! 건강한 하루를 유지 중입니다.")

