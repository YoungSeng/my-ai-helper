import streamlit as st
from google import genai
from google.genai import types

# ================= 页面设置 =================
st.set_page_config(page_title="AI助手", page_icon="🤖", layout="centered")

# --- CSS 注入：强制极简 ---
st.markdown("""
    <style>
        .block-container {
            padding-top: 1rem !important;
            padding-bottom: 1rem !important;
        }
    </style>
""", unsafe_allow_html=True)

# ================= 🔐 安全登录 (密码从后台配置读取) =================
# 如果没有配置密码，默认是 888
ACCESS_PASSWORD = st.secrets.get("ACCESS_PASSWORD", "888")

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("🔒 请输入访问密码")
    pwd = st.text_input("Password", type="password", label_visibility="collapsed")
    if st.button("登录", use_container_width=True):
        if pwd == ACCESS_PASSWORD:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("密码错误")
    st.stop()

# ================= ⚙️ 配置区域 =================
# 从 Secrets 读取 Key，不再硬编码
API_KEY = st.secrets["GEMINI_API_KEY"]

# ================= 逻辑处理 =================
with st.expander("🛠️ 模型设置"):
    model_options = ["gemini-3-flash-preview", "gemini-3-pro-preview"]
    selected_model = st.selectbox("切换模型", model_options, index=0)

mode = st.radio(
    "👉 请选择模式",
    ("帮我回复", "帮我发送", "自定义"),
    horizontal=True,
    label_visibility="collapsed"
)

prompt_prefix = ""
placeholder_text = ""

if mode == "帮我发送":
    st.caption("📤 **场景：给领导/老师发消息**")
    prompt_prefix = "请帮我礼貌、简短、得体地发一个消息。我的核心意图是："
    placeholder_text = "例如：我要请假去医院..."
elif mode == "帮我回复":
    st.caption("📥 **场景：回复收到的消息**")
    prompt_prefix = "请帮我礼貌、简短、得体地回复以下内容。对方发来的内容是："
    placeholder_text = "粘贴对方发来的话..."
else:
    st.caption("✏️ **场景：自定义指令**")
    prompt_prefix = st.text_input("输入指令:", value="请帮我优化这段文字：")
    placeholder_text = "输入内容..."

user_text = st.text_area("内容", height=120, placeholder=placeholder_text, label_visibility="collapsed")

if st.button("🚀 立即生成", type="primary", use_container_width=True):
    if not user_text:
        st.toast("⚠️ 请先输入内容")
    else:
        try:
            client = genai.Client(api_key=API_KEY)
            with st.spinner('生成中...'):
                full_prompt = f"{prompt_prefix}\n\n【用户输入】：{user_text}"
                response = client.models.generate_content(
                    model=selected_model,
                    contents=full_prompt,
                    config=types.GenerateContentConfig(temperature=0.7)
                )
                if response.text:
                    st.success("生成结果：")
                    st.code(response.text, language=None)
                    # if response.usage_metadata:
                    #     usage = response.usage_metadata
                    #     st.caption(f"📊 消耗: {usage.total_token_count} Tokens")
        except Exception as e:
            st.error(f"出错: {str(e)}")