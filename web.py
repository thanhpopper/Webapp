import os
from openai import OpenAI
from dotenv import load_dotenv
import pandas as pd
import streamlit as st
import time

load_dotenv()



def load_survey_data(uploaded_file):
    file_name = uploaded_file.name.lower()
    if file_name.endswith(".xlsx") or file_name.endswith(".xls"):
        return pd.read_excel(uploaded_file)
    if file_name.endswith(".csv"):
        return pd.read_csv(uploaded_file)
    raise ValueError("Chỉ hỗ trợ file .xlsx, .xls hoặc .csv")


def create_summary(
    cluster: str,
    api_key: str,
    base_url: str,
    model: str,
    extra_reasoning: bool = False,
) -> str:
    if not api_key:
        return "Không có API key. Vui lòng cung cấp API key để nhận tóm tắt bằng AI."

    prompt = (
        "Bạn là một trợ lý phân tích khảo sát. " 
        "Dựa vào các câu trả lời sau, hãy tóm tắt ý nghĩa chung, các chủ đề chính, cảm xúc nổi bật và khó khăn/chú ý.\n"
        "Các câu trả lời:\n"
        + cluster 
        + "\n\n Hãy trả lời bằng tiếng Việt, súc tích và rõ ràng."
        "Sử dụng không quá 3 câu để tóm tắt"
        "Chỉ dùng 200 kí tự để tóm tắt, nếu câu ngắn hãy in lại"
    )

    
    client = OpenAI(
        base_url=base_url,
        api_key=api_key,
    )

    request_kwargs = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "Bạn là một trợ lý phân tích khảo sát."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
    }

    if extra_reasoning:
        request_kwargs["extra_body"] = {"reasoning": {"enabled": True}}

    response = client.chat.completions.create(**request_kwargs)

    # Extract the assistant message with reasoning_details
    response = response.choices[0].message
    summary = response.content.strip()
    return summary



def main():
    st.set_page_config(
        page_title="Survey Summary with OpenRouter",
        page_icon="📊",
        layout="wide",
    )

    st.title("Tóm tắt phản hồi khảo sát")
    st.markdown(
        "Ứng dụng demo sử dụng Streamlit và OpenRouter để tóm tắt nội dung chính của các câu trả lời khảo sát."
    )

    api_key = st.sidebar.text_input(
        "OpenRouter API Key",
        type="password",
        help="Nhập OpenRouter API key hoặc để trống để dùng biến môi trường OPENROUTER_API_KEY.",
    )
    if not api_key:
        api_key = os.getenv("OPENROUTER_API_KEY", "")
        if api_key:
            st.sidebar.success("Sử dụng API key từ biến môi trường OPENROUTER_API_KEY.")

    base_url = st.sidebar.text_input(
        "OpenRouter Base URL",
        value=os.getenv("OPENROUTER_API_BASE_URL", "https://openrouter.ai/api/v1"),
        help="URL của OpenRouter API. Mặc định là https://openrouter.ai/v1.",
    )

    model = st.sidebar.text_input(
        "OpenRouter Model",
        value="openrouter/free",
        help="Model OpenRouter để sử dụng, ví dụ deepseek/deepseek-v4-flash:free.",
    )

    extra_reasoning = st.sidebar.checkbox(
        "Bật reasoning (extra_body)",
        value=False,
        help="Bật extra reasoning cho model OpenRouter nếu hỗ trợ.",
    )

    uploaded_file = st.file_uploader(
        "Tải lên file dữ liệu khảo sát (.xlsx, .xls, .csv)",
        type=["xlsx", "xls", "csv"],
    )

    if uploaded_file is None:
        st.info("Vui lòng tải lên file dữ liệu khảo sát để bắt đầu.")
        return

    if not api_key:
        st.error("Vui lòng nhập OpenRouter API Key hoặc thiết lập biến môi trường OPENROUTER_API_KEY.")
        return

    try:
        df = load_survey_data(uploaded_file)
    except Exception as exc:
        st.error(f"Không thể đọc file: {exc}")
        return

    if df.empty:
        st.warning("File không chứa dữ liệu.")
        return

    text_columns = [col for col in df.columns if df[col].dtype == object]
    if not text_columns:
        st.error("Không tìm thấy cột văn bản trong dữ liệu. Hãy chắc chắn file chứa cột câu trả lời khảo sát.")
        return

    selected_column = st.selectbox("Chọn cột chứa câu trả lời khảo sát", text_columns)
    #max_feedbacks = min(len(df), 100)
    #summary_count = st.sidebar.slider(
    #    "Số phản hồi để đưa vào tóm tắt",
    #    min_value=1,
    #    max_value=max_feedbacks,
    #    value=min(50, max_feedbacks),
    #    help="Chọn số câu trả lời đầu tiên trong cột để gửi cho OpenRouter.",
    #)

    #n_clusters = st.sidebar.slider(
    #    "Số cụm (clusters)",
    #    min_value=1,
    #    max_value=min(20, max_feedbacks),
    #    value=min(3, max(1, min(20, max_feedbacks))),
    #    help="Số cụm để gom các phản hồi trước khi tóm tắt per-cluster.",
    #)

    run_button = st.button("Tóm tắt phản hồi")

    if not run_button:
        st.warning("Nhấn nút để bắt đầu tóm tắt dữ liệu.")
        return

    # Use group by to cluster
    cluster_column = "Cluster"
    cluster = {}
    clustered_texts = df.groupby(cluster_column)[selected_column].apply(lambda x: "\n".join(x.dropna().astype(str))).reset_index()
    print(type(clustered_texts))
    #texts = df[selected_column].fillna("").astype(str).tolist()
    valid_texts = {i:text.strip() for i, text in enumerate(clustered_texts[selected_column]) if text.strip()}

    if not valid_texts:
        st.error("Không tìm thấy câu trả lời hợp lệ trong cột đã chọn.")
        return

    feedbacks = valid_texts

    with st.spinner("Đang phân cụm và gọi OpenRouter để tóm tắt..."):
        #clusters, top_terms = cluster_feedbacks(feedbacks, n_clusters)

        #st.success("Phân cụm hoàn tất")
        st.write("### Tóm tắt theo cụm")

        for cluster_id, cluster in feedbacks.items():
            #items = clusters[cluster_id]
            print(cluster)
            st.subheader(f"Cụm {cluster_id + 1}")
            #st.write("**Từ khóa nổi bật:** " + ", ".join(top_terms.get(cluster_id, [])[:10]))
            summary = create_summary(cluster, api_key, base_url, model, extra_reasoning)
            st.write(summary)
            time.sleep(2)

            #st.write("**Mẫu phản hồi trong cụm:**")
            #for item in items[:10]:
            #    st.write(f"- {item}")


if __name__ == "__main__":
    main()
