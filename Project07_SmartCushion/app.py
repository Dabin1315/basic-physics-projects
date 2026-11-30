import streamlit as st
import numpy as np
import plotly.graph_objects as go
import time

st.set_page_config(page_title="스마트 자세 교정 방석", page_icon="🪑", layout="wide")
st.title("🪑 자세 교정용 스마트 방석 & 햅틱 피드백")
st.caption("4개 모서리 압력 센서의 하중으로 무게중심(CoG)을 계산하고 기울어짐을 감지합니다.")
with st.sidebar:
    st.header("센서 설정")
    demo = st.selectbox("자세 시나리오",["바른 자세","왼쪽으로 기울임","오른쪽으로 기울임","앞쪽으로 기울임","뒤쪽으로 기울임"])
    threshold = st.slider("허용 중심 반경",0.05,0.45,0.22,0.01)
    duration = st.slider("이탈 지속 시간 기준 (초)",5,30,30,5)
    st.caption("현재는 센서가 없는 환경을 위한 시뮬레이션입니다.")

patterns = {
    "바른 자세":[260,250,255,245],
    "왼쪽으로 기울임":[430,110,420,120],
    "오른쪽으로 기울임":[100,440,120,430],
    "앞쪽으로 기울임":[420,410,100,110],
    "뒤쪽으로 기울임":[100,120,430,420]
}
# 센서 순서: 앞왼쪽, 앞오른쪽, 뒤왼쪽, 뒤오른쪽
values=np.array(patterns[demo],dtype=float)
coords=np.array([[-1,1],[1,1],[-1,-1],[1,-1]],dtype=float)
total=values.sum()
cog=(values[:,None]*coords).sum(axis=0)/total
radius=float(np.linalg.norm(cog))
out=radius>threshold

a,b,c=st.columns(3)
a.metric("총 하중 지수",f"{total:.0f}")
b.metric("무게중심 편차",f"{radius:.2f}")
c.metric("자세 상태","주의 필요" if out else "균형 양호", "중심 이탈" if out else "허용 범위")
left,right=st.columns([1,1])
with left:
    st.subheader("4채널 압력 분포")
    names=["앞-왼쪽","앞-오른쪽","뒤-왼쪽","뒤-오른쪽"]
    st.bar_chart(dict(zip(names,values)))
    st.write("센서 원시값:",{n:int(v) for n,v in zip(names,values)})
with right:
    st.subheader("2D 무게중심(CoG) 시각화")
    fig=go.Figure()
    fig.add_shape(type="rect",x0=-1,y0=-1,x1=1,y1=1,line=dict(color="#718096",width=2),fillcolor="rgba(0,0,0,0)")
    fig.add_shape(type="circle",x0=-threshold,y0=-threshold,x1=threshold,y1=threshold,line=dict(color="green",dash="dash"))
    fig.add_trace(go.Scatter(x=[-1,1,-1,1],y=[1,1,-1,-1],mode="markers+text",
        text=["앞왼쪽","앞오른쪽","뒤왼쪽","뒤오른쪽"],textposition="top center",
        marker=dict(size=14,color="#718096"),name="센서"))
    fig.add_trace(go.Scatter(x=[cog[0]],y=[cog[1]],mode="markers",marker=dict(size=22,color="red"),
                             name="무게중심"))
    fig.update_xaxes(range=[-1.3,1.3],zeroline=True,title="좌 ↔ 우")
    fig.update_yaxes(range=[-1.3,1.3],zeroline=True,title="뒤 ↔ 앞",scaleanchor="x",scaleratio=1)
    fig.update_layout(height=420,margin=dict(l=20,r=20,t=20,b=20))
    st.plotly_chart(fig,use_container_width=True)
if out:
    st.warning(f"무게중심이 허용 범위를 벗어났습니다. {duration}초 이상 지속되면 진동 모터를 작동하도록 설계합니다.")
    st.progress(min(radius/(threshold*2),1.0))
    st.error("햅틱 피드백: 진동 알림 단계 1 (시뮬레이션)")
else:
    st.success("자세가 균형 범위 안에 있습니다. 현재 진동 알림은 꺼져 있습니다.")
st.info("실제 제품에서는 이탈 상태가 설정 시간 동안 유지될 때 모터를 구동합니다. 이 데모는 선택한 자세 시나리오를 즉시 계산합니다.")
