import streamlit as st
import requests
import uuid
import time
from datetime import datetime

# 페이지 설정
st.set_page_config(
    page_title="N8N 챗봇",
    page_icon="💬",
    layout="wide"
)

# 세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []
    
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# N8N 웹훅 URL
N8N_WEBHOOK_URL = "https://dlruddnjs001.app.n8n.cloud/webhook/eab90311-12a1-4ea5-bf8a-11bb723082d9"

def get_chat_response(user_input: str, session_id: str) -> str:
    """N8N 웹훅을 호출하여 챗봇 응답을 가져옵니다."""
    try:
        params = {
            "chatInput": user_input,
            "sessionId": session_id
        }
        
        response = requests.get(N8N_WEBHOOK_URL, params=params, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        return result.get("output", "응답을 받을 수 없습니다.")
        
    except requests.exceptions.RequestException as e:
        return f"오류가 발생했습니다: {str(e)}"
    except Exception as e:
        return f"예상치 못한 오류가 발생했습니다: {str(e)}"

def stream_text(text: str):
    """텍스트를 스트리밍 형식으로 생성하는 제너레이터"""
    for char in text:
        yield char
        time.sleep(0.01)  # 스트리밍 속도 조절 (필요시 조정 가능)

# 제목 및 설명
st.title("💬 N8N 챗봇")
st.markdown("---")

# 사이드바에 세션 정보 표시
with st.sidebar:
    st.header("세션 정보")
    st.text(f"세션 ID: {st.session_state.session_id[:8]}...")
    
    if st.button("대화 기록 초기화"):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()
    
    st.markdown("---")
    st.markdown("### 사용 방법")
    st.markdown("""
    1. 아래 입력창에 질문을 입력하세요
    2. Enter 키를 누르거나 전송 버튼을 클릭하세요
    3. 챗봇의 응답을 확인하세요
    """)

# 채팅 메시지 표시
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 사용자 입력 받기
if prompt := st.chat_input("메시지를 입력하세요..."):
    # 사용자 메시지를 세션에 추가
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # 사용자 메시지 표시
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # 챗봇 응답 생성
    with st.chat_message("assistant"):
        with st.spinner("응답을 생성하는 중..."):
            response = get_chat_response(prompt, st.session_state.session_id)
        
        # 스트리밍 형식으로 응답 표시
        full_response = st.write_stream(stream_text(response))
    
    # 챗봇 응답을 세션에 추가
    st.session_state.messages.append({"role": "assistant", "content": response})

# 대화 기록이 없을 때 환영 메시지 표시
if len(st.session_state.messages) == 0:
    with st.chat_message("assistant"):
        st.markdown("안녕하세요! 무엇을 도와드릴까요? 💬")

