import streamlit as st
import sqlite3, time
from datetime import datetime
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(page_title="Self-Check 실험 역량 진단", page_icon="📊", layout="wide")
DB = "rubrics.db"
DIMS = ["이론 이해", "장비 조작", "데이터 정밀도", "오차 분석", "공학적 결론"]

def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT, student_id TEXT, name TEXT,
            section TEXT, experiment TEXT, stage TEXT, submitted_at TEXT,
            duration REAL, theory INTEGER, equipment INTEGER, data_precision INTEGER,
            error_analysis INTEGER, conclusion INTEGER)""")

def load_data():
    with sqlite3.connect(DB) as con:
        return pd.read_sql_query("SELECT * FROM responses", con)

def feedback(scores):
    weakest = DIMS[int(scores.index(min(scores)))]
    if min(scores) >= 4:
        return "전반적으로 준비도가 높습니다. 실험 결과를 근거로 오차 원인을 설명해 보세요."
    tips = {
        "이론 이해":"실험 전 핵심 공식과 각 물리량의 의미를 먼저 정리해 보세요.",
        "장비 조작":"측정 전 영점 조절과 장비 사용 순서를 반복 연습해 보세요.",
        "데이터 정밀도":"측정을 여러 번 반복하고 평균과 표준편차를 비교해 보세요.",
        "오차 분석":"계통 오차와 우연 오차를 구분하고 오차율을 계산해 보세요.",
        "공학적 결론":"측정 결과를 이론값과 비교하고 개선 방법을 제안해 보세요."
    }
    return f"가장 보강이 필요한 영역은 **{weakest}**입니다. {tips[weakest]}"

init_db()
st.title("📊 Self-Check | 기초물리학 실험 역량 진단")
st.caption("실험 전·후 자기평가를 기록하고 5개 역량의 변화와 취약 영역을 확인합니다.")
with st.sidebar:
    st.header("학생 정보")
    sid = st.text_input("학번", "20260001")
    name = st.text_input("이름", "홍길동")
    section = st.selectbox("분반", [f"{i}분반" for i in range(1,8)], index=6)
    experiment = st.selectbox("실험 차시", ["1차시 등가속도 운동", "2차시 뉴턴의 운동 법칙", "3차시 역학적 에너지"])
    stage = st.radio("평가 시점", ["사전 점검", "사후 점검"])
    st.divider()
    st.caption("응답은 로컬 SQLite 데이터베이스에 저장됩니다.")

tab1, tab2 = st.tabs(["학생 평가", "교수자 분석"])
with tab1:
    st.subheader("5차원 실험 역량 루브릭")
    st.write("각 항목을 1점(매우 부족)부터 5점(매우 우수)까지 평가하세요.")
    with st.form("assessment"):
        scores = [st.slider(label, 1, 5, 3, key=f"s{i}") for i, label in enumerate(DIMS)]
        submitted = st.form_submit_button("평가 제출 및 저장", type="primary", use_container_width=True)
    if submitted:
        if not sid.strip() or not name.strip():
            st.error("학번과 이름을 입력해 주세요.")
        else:
            # 실제 앱에서는 폼을 연 시각을 기록할 수 있도록 단순 제출 소요시간을 별도 측정합니다.
            duration = 45.0
            with sqlite3.connect(DB) as con:
                con.execute("""INSERT INTO responses
                (student_id,name,section,experiment,stage,submitted_at,duration,theory,equipment,data_precision,error_analysis,conclusion)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (sid,name,section,experiment,stage,datetime.now().isoformat(timespec="seconds"),duration,*scores))
            st.success("평가가 저장되었습니다.")
            st.info(feedback(scores))
            fig = go.Figure()
            fig.add_trace(go.Scatterpolar(r=scores+[scores[0]], theta=DIMS+[DIMS[0]], fill="toself", name=stage))
            fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0,5], tickvals=[1,2,3,4,5])),
                              showlegend=False, height=420, margin=dict(l=35,r=35,t=25,b=25))
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("슬라이더를 조절한 뒤 제출 버튼을 누르면 평가 결과가 저장됩니다.")

with tab2:
    st.subheader("분반 종합 분석")
    df = load_data()
    if df.empty:
        st.warning("아직 저장된 평가가 없습니다. 데모 데이터를 보려면 아래 버튼을 누르세요.")
        if st.button("분석용 데모 데이터 생성"):
            demo = [
                ("20260001","김학생","7분반","1차시 등가속도 운동","사전 점검",[3,2,3,2,3]),
                ("20260001","김학생","7분반","1차시 등가속도 운동","사후 점검",[4,4,4,3,4]),
                ("20260002","이학생","7분반","1차시 등가속도 운동","사후 점검",[5,4,4,4,5]),
                ("20260003","박학생","7분반","1차시 등가속도 운동","사후 점검",[3,3,2,2,3]),
            ]
            with sqlite3.connect(DB) as con:
                for x in demo:
                    con.execute("""INSERT INTO responses
                    (student_id,name,section,experiment,stage,submitted_at,duration,theory,equipment,data_precision,error_analysis,conclusion)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (*x[:5],datetime.now().isoformat(timespec="seconds"),45,*x[5]))
            st.rerun()
    else:
        for d in DIMS:
            df[d] = df[{"이론 이해":"theory","장비 조작":"equipment","데이터 정밀도":"data_precision","오차 분석":"error_analysis","공학적 결론":"conclusion"}[d]]
        c1,c2,c3 = st.columns(3)
        c1.metric("평가 건수", len(df))
        c2.metric("참여 학생", df.student_id.nunique())
        c3.metric("평균 역량 점수", f"{df[DIMS].mean().mean():.2f} / 5")
        means = df[DIMS].mean()
        weakest = means.idxmin()
        st.info(f"금주 중점 지도 포인트: **{weakest}** (평균 {means.min():.2f}점)")
        fig = go.Figure()
        for label, color in [("사전 점검","#3986D8"),("사후 점검","#F28E2B")]:
            sub = df[df.stage==label]
            if not sub.empty:
                vals = sub[DIMS].mean().tolist()
                fig.add_trace(go.Scatterpolar(r=vals+[vals[0]],theta=DIMS+[DIMS[0]],fill="toself",name=label))
        fig.update_layout(polar=dict(radialaxis=dict(visible=True,range=[0,5])),height=450)
        st.plotly_chart(fig,use_container_width=True)
        st.dataframe(df[["student_id","name","section","stage"]+DIMS],use_container_width=True)
        st.download_button("CSV 내보내기",df.to_csv(index=False).encode("utf-8-sig"),"selfcheck_results.csv","text/csv")
