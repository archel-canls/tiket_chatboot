import streamlit as st
from FSM import TicketFSM

# Pengaturan Konfigurasi Aplikasi Web
st.set_page_config(page_title="Ticketing System Bot", page_icon="🎟️", layout="wide")

# Custom UI Styling
st.markdown("""
<style>
.stMetric {
    background-color: #f8f9fa;
    padding: 15px;
    border-radius: 8px;
    border: 1px solid #dee2e6;
}
.stChatMessage { padding: 10px; }
</style>
""", unsafe_allow_html=True)

# Inisialisasi State Machine pada Session State Streamlit
if 'bot' not in st.session_state:
    st.session_state.bot = TicketFSM()
    st.session_state.bot.step()
    st.session_state.history = [{"role": "assistant", "content": st.session_state.bot.get_response()}]

# Judul Aplikasi Dashboard
st.title("🎟️ Event Ticketing Chatbot System")
st.markdown("Aplikasi pemesanan tiket berbasis *Finite State Automata* (FSA).")
st.markdown("---")

# Membuat Tampilan Tab Menu
tab1, tab2 = st.tabs(["💬 Chatbot Virtual Assistant", "📋 Informasi Tarif & Kuota"])

# --- TAB 1: INTERFASE CHATBOT ---
with tab1:
    col_chat, col_summary = st.columns([2, 1])
    
    with col_summary:
        st.subheader("🛒 Ringkasan Pemesanan")
        if st.session_state.bot.cart:
            total_tagihan = 0
            for index, item in enumerate(st.session_state.bot.cart):
                subtotal = item['price'] * item['qty']
                total_tagihan += subtotal
                st.markdown(f"**{index+1}. {item['emoji']} {item['item'].upper()}**")
                st.caption(f"{item['qty']} Tiket × Rp {item['price']:,} = Rp {subtotal:,}")
            st.divider()
            st.metric("Total Tagihan Anda", f"Rp {total_tagihan:,}")
            
            if st.button("Kosongkan Keranjang Tiket", use_container_width=True):
                st.session_state.bot.cart = []
                st.session_state.bot.state = st.session_state.bot.state.__class__.IDLE
                st.session_state.bot.step()
                st.session_state.history.append({"role": "assistant", "content": "🛒 Keranjang belanja telah berhasil dikosongkan."})
                st.rerun()
        else:
            st.info("Belum ada tiket dalam daftar keranjang Anda.")
            
        st.markdown("---")
        st.caption(f"Status State FSA Saat Ini: `{st.session_state.bot.state.name}`")
        if st.button("Ulangi Dari Awal (Reset System)", use_container_width=True):
            st.session_state.clear()
            st.rerun()

    with col_chat:
        # Tampilan area scroll chatbox
        chat_box = st.container(height=480)
        
        with chat_box:
            for pesan in st.session_state.history:
                with st.chat_message(pesan["role"]):
                    st.markdown(pesan["content"])
                    
        # Deteksi Input Kotak Chat dari Pengguna
        if prompt := st.chat_input("Ketik di sini... (Contoh: Pesan 2 tiket pelajar)"):
            st.session_state.history.append({"role": "user", "content": prompt})
            
            # Memasukkan input prompt pengguna ke mesin FSA State
            st.session_state.bot.step(prompt)
            jawaban_bot = st.session_state.bot.get_response()
            
            st.session_state.history.append({"role": "assistant", "content": jawaban_bot})
            st.rerun()

# --- TAB 2: KATALOG TIKET ---
with tab2:
    st.header("Kategori & Kelas Tiket Masuk")
    st.markdown("Silakan pilih paket tiket yang sesuai dengan keinginan Anda.")
    
    data_tiket = st.session_state.bot.nlp.menu_data
    kolom_grid = st.columns(2)
    
    for i, (key, info) in enumerate(data_tiket.items()):
        with kolom_grid[i % 2]:
            with st.container(border=True):
                st.markdown(f"### {info['emoji']} KELAS {key.upper()}")
                st.markdown(f"*{info['desc']}*")
                st.metric("Harga Resmi", f"Rp {info['price']:,}")