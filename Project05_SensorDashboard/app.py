import streamlit as st
import pandas as pd
import numpy as np
import time
from datetime import datetime
import plotly.graph_objects as go

st.set_page_config(page_title="멀티 센서 통합 대시보드", page_icon="📡", layout="wide")
st.title("📡 GUI 기반 맞춤형 센서 데이터 통합 대시보드")
st.caption("온도·조도·압력 3채널을 한 화면에서 모니터링하고 CSV로 저장합니다.")
with st.sidebar:
    st.header("수집 설정")
    mode = st.radio("데이터 입력", ["시뮬레이션 모드", "Arduino 연결 안내"])
    interval = st.slider("샘플 간격 (초)", 0.1, 2.0, 0.5, 0.1)
    count = st.slider("수집 샘플 수", 10, 100, 40, 10)
    st.caption("실제 Arduino 연결 시 시리얼 포트에서 CSV 형식 데이터를 읽도록 확장할 수 있습니다.")

if "sensor_df" not in st.session_state:
    st.session_state.sensor_df = pd.DataFrame(columns=["시간","온도 (°C)","조도 (lux)","압력 (kPa)"])
c1,c2,c3 = st.columns(3)
c1.metric("온도", f"{24.0 + np.random.normal(0,.2):.1f} °C", "정상")
c2.metric("조도", f"{520 + np.random.randint(-15,16)} lux", "실내")
c3.metric("압력", f"{101.3 + np.random.normal(0,.1):.2f} kPa", "안정")
left,right = st.columns([1,2])
with left:
    st.subheader("데이터 수집")
    if st.button("▶ 수집 시작", type="primary", use_container_width=True):
        rows=[]
        progress=st.progress(0)
        status=st.empty()
        for i in range(count):
            t=datetime.now().strftime("%H:%M:%S")
            temp=24 + 1.3*np.sin(i/8)+np.random.normal(0,.18)
            light=520 + 110*np.sin(i/7)+np.random.normal(0,12)
            pressure=101.3 + .35*np.sin(i/5)+np.random.normal(0,.06)
            rows.append([t,round(temp,2),round(max(0,light),1),round(pressure,3)])
            progress.progress((i+1)/count)
            status.write(f"샘플 수신 중: {i+1}/{count}")
            time.sleep(min(interval,0.03))
        st.session_state.sensor_df=pd.DataFrame(rows,columns=["시간","온도 (°C)","조도 (lux)","압력 (kPa)"])
        st.success("데이터 수집 완료!")
    if st.button("데이터 초기화", use_container_width=True):
        st.session_state.sensor_df=pd.DataFrame(columns=["시간","온도 (°C)","조도 (lux)","압력 (kPa)"])
        st.rerun()
    st.metric("저장된 샘플",len(st.session_state.sensor_df))
    if mode=="Arduino 연결 안내":
        st.info("Arduino 스케치를 업로드한 뒤 USB로 연결하세요. 현재 화면은 시뮬레이션 데이터로 동작합니다.")
with right:
    st.subheader("실시간 센서 추이")
    df=st.session_state.sensor_df
    if df.empty:
        x=np.arange(30)
        demo=pd.DataFrame({"샘플":x,"온도 (°C)":24+1.3*np.sin(x/8),"조도 (lux)":520+110*np.sin(x/7),"압력 (kPa)":101.3+.35*np.sin(x/5)})
        chart=go.Figure()
        for col in ["온도 (°C)","조도 (lux)","압력 (kPa)"]:
            chart.add_trace(go.Scatter(x=demo["샘플"],y=demo[col],mode="lines",name=col))
        st.plotly_chart(chart,use_container_width=True)
        st.caption("예시 파형입니다. '수집 시작'을 누르면 실제 데모 측정값이 생성됩니다.")
    else:
        chart=go.Figure()
        for col in ["온도 (°C)","조도 (lux)","압력 (kPa)"]:
            chart.add_trace(go.Scatter(x=list(range(len(df))),y=df[col],mode="lines+markers",name=col))
        chart.update_layout(xaxis_title="샘플 번호",yaxis_title="측정값",height=390,legend=dict(orientation="h"))
        st.plotly_chart(chart,use_container_width=True)
st.subheader("측정 데이터")
st.dataframe(st.session_state.sensor_df,use_container_width=True,hide_index=True)
if not st.session_state.sensor_df.empty:
    st.download_button("⬇ CSV 다운로드",st.session_state.sensor_df.to_csv(index=False).encode("utf-8-sig"),
                       "sensor_data.csv","text/csv")
