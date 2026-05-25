import re

class Engine:
    def __init__(self):
        # Database Tiket Resmi
        self.menu_data = {
            "regular": {"price": 50000, "emoji": "🎟️", "desc": "Tiket masuk reguler area pameran dan event"},
            "vip": {"price": 150000, "emoji": "👑", "desc": "Akses baris depan, lounge eksklusif, dan merchandise"},
            "vvip": {"price": 300000, "emoji": "💎", "desc": "Semua benefit VIP + Meet & Greet + Konsumsi khusus"},
            "pelajar": {"price": 35000, "emoji": "🎒", "desc": "Tiket reguler khusus pelajar/mahasiswa aktif"}
        }

        # Regex Patterns
        self.re_number = r"\b(\d+)\b"
        
        # Membuat pola regex dinamis dari keys kategori tiket
        menu_keys = "|".join(self.menu_data.keys())
        self.re_menu = rf"\b({menu_keys})\b"
        
        # Pemisah kalimat (koma, titik, 'dan', '&')
        self.re_split = r"[,.]|\bdan\b|\b&\b"

        # Regex untuk pembatalan/pengurangan
        self.re_cancel_all = r"\b(batalkan semua|hapus semua|reset keranjang|kosongkan)\b"
        self.re_reduce = r"\b(batalkan|kurangi|tidak jadi|hapus|cancel)\b"

    def _parse_single_segment(self, text):
        """Mengekstrak tipe tiket dan jumlah dari satu potongan teks"""
        text = text.lower().strip()

        # 1. Cari Kategori Tiket
        item_match = re.search(self.re_menu, text)
        if not item_match:
            return None

        item_key = item_match.group(1)

        # 2. Cari Jumlah Tiket (Default 1 jika tidak ditulis angka)
        qty_match = re.search(self.re_number, text)
        qty = int(qty_match.group(1)) if qty_match else 1

        return {
            "item": item_key,
            "qty": qty,
            "price": self.menu_data[item_key]['price'],
            "emoji": self.menu_data[item_key]['emoji']
        }

    def parse_orders(self, full_text):
        """Memecah kalimat majemuk menjadi list data booking tiket"""
        segments = re.split(self.re_split, full_text)

        found_orders = []
        for segment in segments:
            if segment.strip():
                order = self._parse_single_segment(segment)
                if order:
                    found_orders.append(order)

        return found_orders

    def detect_intent(self, text):
        """Mendeteksi state intent berdasarkan kata kunci"""
        text = text.lower()
        if re.search(r"\b(reset|ulang|batal semua)\b", text):
            return "RESET"
        if re.search(self.re_cancel_all, text):
            return "CANCEL_ALL"
        if re.search(self.re_reduce, text):
            return "REDUCE_ITEM"
        if re.search(r"(menu|daftar|kategori|tiket|list|harga|pilihan)", text):
            return "ASK_MENU"
        if re.search(r"\b(selesai|bayar|checkout|cukup|pesan)\b", text):
            return "CHECKOUT"
        if re.search(r"\b(ya|yes|oke|betul|siap|baik)\b", text):
            return "YES"
        if re.search(r"\b(tidak|enggak|batal|no|salah)\b", text):
            return "NO"
        return "UNKNOWN"