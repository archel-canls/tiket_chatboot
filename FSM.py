from enum import Enum, auto
from engine import Engine

class State(Enum):
    IDLE = auto()
    ORDERING = auto()
    CONFIRMATION = auto()
    PAYMENT = auto()

class TicketFSM:
    def __init__(self):
        self.state = State.IDLE
        self.nlp = Engine()
        self.cart = []
        self.response = ""

    def get_response(self):
        return self.response

    def calculate_total(self):
        return sum(item['price'] * item['qty'] for item in self.cart)

    def get_menu_text(self):
        teks_menu = "**🎫 Kategori Tiket yang Tersedia:**\n\n"
        for key, data in self.nlp.menu_data.items():
            teks_menu += f"- {data['emoji']} **{key.upper()}** (Rp {data['price']:,}): *{data['desc']}*\n"
        teks_menu += "\nSilakan ketik pemesanan Anda (Contoh: *'Pesan 2 VIP dan 1 reguler'*)."
        return teks_menu

    def step(self, user_input=""):
        if not user_input:
            self.response = "👋 Halo! Selamat datang di **TicketBot Application**.\n\nKetik **'daftar'** atau **'tiket'** untuk melihat kategori tiket pameran yang tersedia."
            return

        intent = self.nlp.detect_intent(user_input)

        # Global Command: RESET
        if intent == "RESET":
            self.state = State.IDLE
            self.cart = []
            self.response = "🔄 Sistem berhasil direset. Silakan ketik **'daftar'** untuk memulai pemesanan baru."
            return

        # FSM State Logic Transitions
        if self.state == State.IDLE:
            if intent == "ASK_MENU":
                self.response = self.get_menu_text()
                self.state = State.ORDERING
            else:
                orders = self.nlp.parse_orders(user_input)
                if orders:
                    self.cart = orders
                    self.response = f"🛒 Tiket berhasil dimasukkan ke keranjang! Daftar pesanan Anda:\n"
                    for o in self.cart:
                        self.response += f"- {o['emoji']} {o['item'].upper()} ({o['qty']} tiket)\n"
                    self.response += "\nKetik **'checkout'** jika sudah selesai, atau ketik pesanan tambahan."
                    self.state = State.ORDERING
                else:
                    self.response = "Maaf, saya tidak mengerti maksud Anda. Ketik **'daftar'** untuk melihat list tiket."

        elif self.state == State.ORDERING:
            if intent == "ASK_MENU":
                self.response = self.get_menu_text()
            elif intent == "CANCEL_ALL":
                self.cart = []
                self.response = "🗑️ Keranjang belanja Anda telah dikosongkan. Silakan pesan tiket dari awal."
                self.state = State.IDLE
            elif intent == "CHECKOUT":
                if not self.cart:
                    self.response = "Keranjang Anda masih kosong. Silakan pilih tiket terlebih dahulu."
                else:
                    total = self.calculate_total()
                    self.response = "📋 **Konfirmasi Pesanan Tiket Anda:**\n\n"
                    for item in self.cart:
                        self.response += f"- {item['emoji']} {item['item'].upper()} x {item['qty']} = Rp {item['price']*item['qty']:,}\n"
                    self.response += f"\n💰 **Total Tagihan:** Rp {total:,}\n\nApakah pesanan di atas sudah benar? (Ketik: **Ya** / **Tidak**)"
                    self.state = State.CONFIRMATION
            else:
                orders = self.nlp.parse_orders(user_input)
                if orders:
                    for new_order in orders:
                        existing = next((item for item in self.cart if item["item"] == new_order["item"]), None)
                        if existing:
                            existing["qty"] += new_order["qty"]
                        else:
                            self.cart.append(new_order)
                    
                    self.response = "🛒 Keranjang tiket diperbarui! Daftar saat ini:\n"
                    for o in self.cart:
                        self.response += f"- {o['emoji']} {o['item'].upper()} ({o['qty']} tiket)\n"
                    self.response += "\nKetik **'checkout'** jika sudah selesai melakukan pemesanan."
                else:
                    self.response = "Perintah tidak valid. Ketik **'checkout'** jika selesai, atau masukkan pesanan tiket Anda kembali."

        elif self.state == State.CONFIRMATION:
            if intent == "YES":
                self.response = f"💳 **Metode Pembayaran**\nTotal invoice: **Rp {self.calculate_total():,}**\n\nSilakan transfer ke Virtual Account berikut:\n`Bank Mandiri: 123-00-998877-66`\n\nKetik **'bayar'** jika transfer Anda telah berhasil dilakukan."
                self.state = State.PAYMENT
            elif intent == "NO":
                self.response = "Checkout dibatalkan. Kembali ke menu modifikasi tiket. Silakan perbaiki pesanan Anda."
                self.state = State.ORDERING
            else:
                self.response = "Mohon konfirmasi dengan mengetik **'Ya'** jika setuju atau **'Tidak'** untuk membatalkan."

        elif self.state == State.PAYMENT:
            if intent == "CHECKOUT" or user_input.lower() in ["bayar", "lunas", "sudah transfer"]:
                self.response = "🎉 **Pembayaran Berhasil Diverifikasi!**\n\nE-Ticket resmi Anda telah diterbitkan. Silakan cek berkas yang masuk ke email Anda. Terima kasih! 🎟️✨"
                self.cart = []
                self.state = State.IDLE
            else:
                self.response = "Sistem sedang menunggu pembayaran Anda. Jika proses transfer selesai, ketik **'bayar'**."