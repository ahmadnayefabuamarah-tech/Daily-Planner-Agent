import os
import uuid
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="Daily Planner AI Agent",
    page_icon="🤖",
    layout="wide"
)

# إنشاء معرف جلسة فريد لكل مستخدم لحفظ سياق المحادثة (Memory)
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

st.title("🤖 Daily Planner AI Agent")
st.caption("مساعدك الذكي لإدارة وتخطيط مهامك اليومية (FastAPI + LangGraph + SQLite)")

# --- القائمة الجانبية: عرض المهام الحية من قاعدة البيانات ---
with st.sidebar:
    st.header("📋 قائمة مهامك الحالية")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 تحديث", use_container_width=True):
            st.rerun()
    with col2:
        if st.button("🧹 محادثة جديدة", use_container_width=True):
            st.session_state.thread_id = str(uuid.uuid4())
            st.session_state.messages = [
                {
                    "role": "assistant",
                    "content": "بدأت جلسة جديدة بذاكرة نظيفة! 👋 كيف بقدر أساعدك؟"
                }
            ]
            st.rerun()

    try:
        res = requests.get(f"{API_URL}/tasks/", timeout=5)
        if res.status_code == 200:
            tasks = res.json()
            if not tasks:
                st.info("لا توجد مهام مسجلة حالياً. اطلب من المساعد إضافة أول مهمة!")
            else:
                for task in tasks:
                    status_icon = "✅" if task["is_completed"] else "⏳"
                    priority_badge = {
                        "high": "🔴 عالية",
                        "medium": "🟡 متوسطة",
                        "low": "🟢 منخفضة"
                    }.get(task["priority"], "🟡 متوسطة")

                    with st.container(border=True):
                        st.markdown(f"**{status_icon} #{task['id']} - {task['title']}**")
                        st.caption(f"الأولوية: {priority_badge}")
                        if task.get("description"):
                            st.write(task["description"])
                        if task.get("due_date"):
                            st.caption(f"📅 الموعد: {task['due_date']}")
        else:
            st.error("تعذر جلب المهام من السيرفر.")
    except requests.exceptions.ConnectionError:
        st.error("⚠️ سيرفر FastAPI غير شغال! تأكد من تشغيل uvicorn أولاً.")

# --- منطقة المحادثة الرئيسية (Chat UI) ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "أهلاً بك! 👋 كيف بقدر أساعدك بتنظيم مهامك اليوم؟ (مثلاً: ضيف مهمة، اعرض مهامي، أو رتبلي جدولي لليوم)"
        }
    ]

# عرض سجل الرسائل السابقة
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# استقبال رسالة جديدة من المستخدم (هنا يتم تعريف prompt)
if prompt := st.chat_input("اكتب طلبك هنا... مثلاً: ضيفلي مهمة ضرورية مراجعة الذكاء الاصطناعي"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("جاري التفكير وتنفيذ الأدوات..."):
            try:
                response = requests.post(
                    f"{API_URL}/agent/chat",
                    json={
                        "message": prompt,
                        "thread_id": st.session_state.thread_id
                    },
                    timeout=30
                )
                if response.status_code == 200:
                    reply = response.json()["reply"]
                else:
                    reply = f"❌ حدث خطأ في السيرفر (كود {response.status_code})"
            except requests.exceptions.ConnectionError:
                reply = "⚠️ تعذر الاتصال بسيرفر FastAPI. تأكد إنه شغال على البورت 8000."

            st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})
            st.rerun()