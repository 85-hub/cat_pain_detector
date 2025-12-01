import streamlit as st
import google.generativeai as genai
from PIL import Image
import json
import re

# 1. 页面配置
st.set_page_config(page_title="猫咪疼痛检测器", page_icon="🐱", layout="centered")

st.title("🐱 猫咪疼痛检测器 (AI)")
st.markdown("上传一张猫咪的**正脸照片**，AI 将基于 **Feline Grimace Scale (FGS)** 标准判断它是否在忍痛。")

# 2. 获取 API Key (优先从 Streamlit Secrets 获取，如果没有则在侧边栏输入)
if "GOOGLE_API_KEY" in st.secrets:
    api_key = st.secrets["GOOGLE_API_KEY"]
else:
    api_key = st.sidebar.text_input("请输入 Google API Key", type="password")

# 3. 核心分析函数
def analyze_image(image, key):
    genai.configure(api_key=key)
    model = genai.GenerativeModel('gemini-2.5-flash')
    
    prompt = """
    你是一位专业的猫科兽医专家。请根据 Feline Grimace Scale (FGS) 分析这张猫咪的照片。
    
    请严格按照 JSON 格式输出，不要包含 Markdown 格式标记（如 ```json）。
    JSON 结构如下：
    {
        "ears": "分析文本...",
        "eyes": "分析文本...",
        "muzzle": "分析文本...",
        "whiskers": "分析文本...",
        "head_position": "分析文本...",
        "pain_score": 0,  // (0-10 估算值)
        "pain_probability": 0, // (0-100 整数)
        "verdict": "结论短语 (例如: 无痛 / 可能有痛感 / 剧烈疼痛)",
        "advice": "给主人的简短建议"
    }
    """
    
    with st.spinner('正在分析猫咪的面部表情...'):
        try:
            response = model.generate_content([prompt, image])
            text = response.text
            # 清理可能存在的 markdown 标记
            text = re.sub(r'```json|```', '', text).strip()
            return json.loads(text)
        except Exception as e:
            st.error(f"分析出错: {e}")
            return None

# 4. 上传组件
uploaded_file = st.file_uploader("选择一张照片...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # 显示图片
    image = Image.open(uploaded_file)
    st.image(image, caption='已上传图片', use_container_width=True)
    
    # 按钮
    if st.button("开始分析", type="primary"):
        if not api_key:
            st.warning("请先配置 API Key！")
        else:
            result = analyze_image(image, api_key)
            
            if result:
                st.divider()
                st.subheader("分析结果")
                
                # 第一行：结论和概率
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("AI 结论", result.get("verdict", "未知"))
                with col2:
                    prob = result.get("pain_probability", 0)
                    st.write(f"疼痛可能性: **{prob}%**")
                    # 根据概率改变进度条颜色
                    bar_color = "red" if prob > 50 else "green" 
                    st.progress(prob / 100)

                # 第二行：详细建议
                st.info(f"💡 **建议**: {result.get('advice', '请咨询兽医')}")
                
                # 第三行：详细推理 (折叠起来，点击展开)
                with st.expander("查看详细推理过程 (FGS 标准)"):
                    st.markdown(f"**👂 耳朵:** {result.get('ears')}")
                    st.markdown(f"**👁️ 眼睛:** {result.get('eyes')}")
                    st.markdown(f"**👄 口吻:** {result.get('muzzle')}")
                    st.markdown(f"**〰️ 胡须:** {result.get('whiskers')}")
                    st.markdown(f"**🤕 头部:** {result.get('head_position')}")

# 页脚声明
st.caption("⚠️ 免责声明：AI 分析结果仅供参考，不能替代专业兽医诊断。")
