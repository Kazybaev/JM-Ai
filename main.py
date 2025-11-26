from google import genai
import streamlit as st
from dotenv import load_dotenv
import os


load_dotenv()
client = genai.Client(api_key='API_KEY')

st.set_page_config(page_title="ChatGPT", layout="centered")
st.title("JM AI")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Отображение истории сообщений
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Поле ввода
user_input = st.chat_input("Отправить сообщение...")

if user_input:
    # Добавляем сообщение пользователя
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    # Формируем историю для контекста
    conversation_history = "\n".join([
        f"{'Пользователь' if msg['role'] == 'user' else 'Ассистент'}: {msg['content']}"
        for msg in st.session_state.messages[-10:]
    ])

    # Получаем ответ от модели
    try:
        with st.spinner(""):
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"""Ты умный AI ассистент. Отвечай на вопросы пользователя учитывая историю разговора.

История разговора:
{conversation_history}

Ответь на последнее сообщение пользователя естественно и по существу.""",
                config={
                    "temperature": 0.7,
                    "max_output_tokens": 2000,
                }
            )

            answer = response.text

            # Отображаем и сохраняем ответ
            with st.chat_message("assistant"):
                st.write(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})

    except Exception as e:
        error_str = str(e)

        if "429" in error_str or "quota" in error_str.lower():
            st.error("Превышен лимит запросов. Подождите минуту и попробуйте снова.")
        elif "404" in error_str:
            st.error("Модель недоступна. Попробуйте позже.")
        else:
            st.error(f"Ошибка: {error_str}")