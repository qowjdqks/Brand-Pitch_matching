import streamlit as st
import pandas as pd
import random

# 1. 레이어 데이터 정의
layers_data = {
    "장르": ["여행", "운동 / 스포츠", "일상 / 브이로그", "패션 / 코디", "뷰티 / 메이크업", "음식 / 맛집", "홈 / 인테리어"],
    "장소": ["해외 여행", "국내 여행", "도심 / 거리", "자연 / 산 / 바다", "카페 / 레스토랑", "실내 / 스튜디오", "헬스장 / 운동 공간"],
    "분위기": ["모던한", "엘레강스한", "클래식한", "미니멀한", "빈티지", "에너제틱한", "감성적인", "힙/유니크", "내추럴한", "데일리한", "따뜻한", "차가운", "러블리한"],
    "포맷": ["릴스 30초 미만", "릴스 30초~1분", "릴스 1분 이상", "캐러셀"],
    "제품군": {
        "패션": {
            "상의": ["티셔츠", "셔츠 / 블라우스", "니트 / 스웨터", "스포츠 상의"],
            "하의": ["청바지", "슬랙스", "반바지", "스포츠 하의"],
            "아우터": ["재킷", "코트", "패딩"],
            "원피스/세트": ["원피스", "세트업"],
            "신발": ["스니커즈", "구두 / 로퍼", "샌들", "스포츠화"],
            "가방": ["숄더백", "백팩", "크로스백", "토트백"],
            "악세사리": ["안경", "선글라스", "안경테", "모자"],
            "주얼리": ["목걸이", "귀걸이", "반지", "시계"],
            "일상소품": ["키링 / 참", "파우치 / 케이스", "텀블러 / 보틀", "기타 소품"]
        },
        "식품": {
            "건강식품": ["단백질 쉐이크 / 보충제", "비타민 / 영양제", "다이어트 식품"],
            "음료": ["커피", "차", "주스"],
            "간식": ["디저트", "스낵"]
        },
        "숙박": {"전체": ["호텔/리조트", "펜션/풀빌라"]}
    }
}

# 2. 가상 데이터 생성 (440개)
@st.cache_data
def generate_proposals():
    data = []
    for i in range(1, 441):
        c1 = random.choice(list(layers_data["제품군"].keys()))
        c2 = random.choice(list(layers_data["제품군"][c1].keys()))
        c3 = random.choice(layers_data["제품군"][c1][c2])
        data.append({
            "제안서ID": f"P-{i:03d}",
            "프로젝트명": f"PROJ_{random.randint(100, 999)}",
            "장르": random.sample(layers_data["장르"], random.randint(1, 3)),
            "장소": random.choice(layers_data["장소"]),
            "분위기": random.sample(layers_data["분위기"], random.randint(1, 3)),
            "포맷": random.choice(layers_data["포맷"]),
            "제품_대": c1, "제품_중": c2, "제품_소": c3
        })
    return pd.DataFrame(data)

df = generate_proposals()

# 3. UI 설정
st.set_page_config(page_title="브랜드 매칭 엔진", layout="wide")
st.title("🎯 브랜드-피치 매칭 시스템")

st.sidebar.header("⚙️ 브랜드 피치 필터링 가이드")

def get_layer_input(label, layer_type, key):
    if layer_type in ["없음", "선택 안 함"]:
        return None
    
    if layer_type == "제품군":
        c1 = st.sidebar.selectbox(f"{label} (대)", ["전체"] + list(layers_data["제품군"].keys()), key=f"{key}_1")
        if c1 == "전체": return ("전체", "전체", "전체")
        c2 = st.sidebar.selectbox(f"{label} (중)", ["전체"] + list(layers_data["제품군"][c1].keys()), key=f"{key}_2")
        if c2 == "전체": return (c1, "전체", "전체")
        c3 = st.sidebar.selectbox(f"{label} (소)", ["전체"] + layers_data["제품군"][c1][c2], key=f"{key}_3")
        return (c1, c2, c3)
    elif layer_type in ["장르", "분위기"]:
        return st.sidebar.multiselect(f"{label} 키워드", layers_data[layer_type], key=f"{key}_m")
    else:
        return st.sidebar.selectbox(f"{label} 키워드", layers_data[layer_type], key=f"{key}_s")

# --- 필수 조건 (1, 2단계) ---
st.sidebar.subheader("📌 1단계: 필수 조건 (Must-Have)")
must_options = ["없음", "제품군", "장르", "장소", "분위기", "포맷"]

must1 = st.sidebar.selectbox("필수 조건 1", must_options, index=1)
m1_val = get_layer_input("필수 1 상세", must1, "must1")

must2 = st.sidebar.selectbox("필수 조건 2", must_options, index=0)
m2_val = get_layer_input("필수 2 상세", must2, "must2")

st.sidebar.divider()

# --- 우선순위 (1, 2, 3순위) ---
st.sidebar.subheader("🔝 2단계: 우선순위 (Ranking)")
priority_options = ["선택 안 함", "제품군", "장르", "장소", "분위기", "포맷"]

p1 = st.sidebar.selectbox("1순위 레이어 (가장 중요)", priority_options, index=0)
p1_val = get_layer_input("1순위 상세", p1, "p1")

p2 = st.sidebar.selectbox("2순위 레이어 (중요)", priority_options, index=0)
p2_val = get_layer_input("2순위 상세", p2, "p2")

p3 = st.sidebar.selectbox("3순위 레이어 (참고)", priority_options, index=0)
p3_val = get_layer_input("3순위 상세", p3, "p3")

# 4. 알고리즘 엔진
def process_matching(row):
    # [필수 조건 체크]
    for m_type, m_val in [(must1, m1_val), (must2, m2_val)]:
        if m_type == "없음" or m_val is None: continue
        
        if m_type == "제품군":
            if m_val[0] != "전체" and row['제품_대'] != m_val[0]: return -1
            if m_val[1] != "전체" and row['제품_중'] != m_val[1]: return -1
            if m_val[2] != "전체" and row['제품_소'] != m_val[2]: return -1
        elif m_type in ["장르", "분위기"]:
            if not any(v in row[m_type] for v in m_val): return -1
        else:
            if row[m_type] != m_val: return -1

    # [점수 계산] - 1순위(5점), 2순위(3점), 3순위(2점)
    total_score = 0
    p_configs = [(p1, p1_val, 5), (p2, p2_val, 3), (p3, p3_val, 2)]
    
    for p_type, p_val, weight in p_configs:
        if p_type == "선택 안 함" or p_val is None: continue
        
        if p_type == "제품군":
            # 소분류(가중치 100%), 중분류(50%), 대분류(20%) 수준으로 점수 차등
            if row['제품_소'] == p_val[2]: total_score += weight
            elif row['제품_중'] == p_val[1]: total_score += (weight * 0.5)
            elif row['제품_대'] == p_val[0]: total_score += (weight * 0.2)
        elif p_type in ["장르", "분위기"]:
            if any(v in row[p_type] for v in p_val): total_score += weight
        else:
            if row[p_type] == p_val: total_score += weight
            
    return total_score

# 5. 결과 처리
df['최종점수'] = df.apply(process_matching, axis=1)

# 아무 조건도 선택하지 않았는지 확인
is_no_condition = (must1 == "없음" and must2 == "없음" and p1 == "선택 안 함" and p2 == "선택 안 함" and p3 == "선택 안 함")

if is_no_condition:
    final_df = df.copy().sort_values(by="제안서ID")
else:
    final_df = df[df['최종점수'] >= 0].copy()
    # 점수 높은 순 > 소분류 일치 순 > ID 순 정렬
    final_df = final_df.sort_values(by=["최종점수", "제안서ID"], ascending=[False, True])

# 노출 상태 정의 (10점 만점 기준)
def get_status(s, no_cond):
    if no_cond: return "⚪ 전체보기"
    if s >= 8: return "🔴 즉시 알림"
    elif s >= 5: return "🟠 상단 노출"
    elif s >= 2: return "🟡 하단 노출"
    else: return "⚪ 일반"

final_df['상태'] = final_df.apply(lambda x: get_status(x['최종점수'], is_no_condition), axis=1)

# 6. 메인 화면 출력
col_m1, col_m2 = st.columns(2)
col_m1.metric("검색 결과", f"{len(final_df)}건")
col_m2.metric("작동 모드", "탐색(ID순)" if is_no_condition else "매칭(점수순)")

st.divider()

if not final_df.empty:
    final_df['제품상세'] = final_df['제품_대'] + ">" + final_df['제품_중'] + ">" + final_df['제품_소']
    display_cols = ["상태", "최종점수", "제안서ID", "프로젝트명", "제품상세", "장르", "장소", "분위기", "포맷"]
    
    st.dataframe(
        final_df[display_cols].style.background_gradient(subset=['최종점수'], cmap='YlOrRd') if not is_no_condition else final_df[display_cols],
        use_container_width=True, hide_index=True
    )
else:
    st.error("설정한 필수 조건을 만족하는 제안서가 없습니다.")