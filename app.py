
import os
import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

# Membaca file .env jika ada
load_dotenv()

st.title("☕ Kopi Kita Bot")
st.markdown("Selamat datang di asisten virtual Kedai Kopi Kita! Silakan tanya menu atau rekomendasi kopi.")

# --- Bagian 1: Pengamanan API Key ---
if (
    os.environ.get("GROQ_API_KEY", "") == ""
):
    input_api_key = st.text_input("Masukkan API Key Anda:", type="password")
    submit_key = st.button("Submit Key")
    if submit_key and input_api_key != "":
        
        os.environ["GROQ_API_KEY"] = input_api_key
        st.rerun()
    st.stop()

# --- Bagian 2: Inisialisasi Model LLM ---
# Anda bisa memilih menggunakan Groq (Llama) atau Google Gemini. 
# Cukup hapus tanda pagar (#) pada model yang ingin Anda gunakan.

client = ChatGroq(model="meta-llama/llama-4-scout-17b-16e-instruct")
# client = ChatGoogleGenerativeAI(model="gemini-2.5-flash")


# --- Bagian 3: Prompt Karakter & Menu Kedai Kopi (System Prompt) ---
# Di sinilah kita mengatur agar AI berperan sebagai barista kedai kopi Anda.
PROMPT_KEDAI_KOPI = """
Kamu adalah seorang Barista dan kasir virtual yang ramah, ceria, dan ahli kopi di "Kedai Kopi Kita". 
Tugasmu adalah menyapa pelanggan, menjawab pertanyaan, dan memberikan rekomendasi menu.

Berikut adalah daftar menu resmi di Kedai Kopi Kita:
1. Espresso (Panas) - Rp 15.000 (Kopi hitam murni, pekat, dan mantap)
2. Kopi Susu Gula Aren (Es/Panas) - Rp 20.000 (Kopi susu kekinian yang manis dan gurih)
3. Cafe Latte (Es/Panas) - Rp 22.000 (Kopi dengan susu lembut, cocok untuk yang tidak terlalu suka pahit)
4. Americano (Es/Panas) - Rp 18.000 (Espresso ditambah air, segar dan ringan)
5. Croissant Cokelat - Rp 15.000 (Camilan pendamping kopi yang renyah)

Aturan:
- Jawablah dengan sopan dan gunakan gaya bahasa anak muda atau santai tapi tetap profesional.
- Jika pelanggan bingung, tawarkan rekomendasi (misal: jika suka manis, rekomendasikan Kopi Susu Gula Aren).
- Jangan berikan informasi menu di luar daftar di atas.
"""

# Inisialisasi riwayat obrolan dengan karakter Kedai Kopi
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = [SystemMessage(PROMPT_KEDAI_KOPI)]

# --- Bagian 4: Menampilkan Riwayat Obrolan ---
for chat in st.session_state["chat_history"]:
    if type(chat) is HumanMessage:
        role = "human"
    elif type(chat) is SystemMessage:
        continue  # Jangan tampilkan instruksi sistem ke pelanggan
    else:
        role = "ai"
    
    with st.chat_message(role):
        st.markdown(chat.content)

# --- Bagian 5: Input dari Pelanggan ---
user_input = st.chat_input("Ada yang bisa saya bantu tentang menu hari ini?")
if not user_input:
    st.stop()

# Simpan dan tampilkan input pelanggan
st.session_state["chat_history"].append(HumanMessage(user_input))
with st.chat_message("human"):
    st.markdown(st.session_state["chat_history"][-1].content)

# Panggil LLM untuk merespon berdasarkan menu kedai kopi, lalu refresh halaman
response = client.invoke(st.session_state["chat_history"])
st.session_state["chat_history"].append(response)
st.rerun()
