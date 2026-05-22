import re

class State:
    def __init__(self, name):
        self.name = name

class NLP_Engine:
    def __init__(self):
        # Data menu yang disinkronkan dengan tampilan frontend
        self.menu_data = {
            "kopi": {"price": 15000, "emoji": "☕", "desc": "Kopi hitam klasik dengan aroma kuat."},
            "latte": {"price": 20000, "emoji": "🥛", "desc": "Espresso dengan susu creamy."},
            "teh": {"price": 10000, "emoji": "🍵", "desc": "Teh melati hangat yang menenangkan."},
            "espresso": {"price": 18000, "emoji": "⚡", "desc": "Shot kopi murni pekat."}
        }

    def parse_order(self, text):
        # Ekstraksi kuantitas dan nama item menggunakan regex (contoh: "2 kopi", "1 latte")
        text = text.lower()
        matches = re.findall(r'(\d+)\s*([a-zA-Z]+)', text)
        orders = []
        for qty, item in matches:
            if item in self.menu_data:
                orders.append({
                    "item": item,
                    "qty": int(qty),
                    "price": self.menu_data[item]["price"],
                    "emoji": self.menu_data[item]["emoji"]
                })
        return orders

class FSM:
    def __init__(self):
        self.state_init = State("INITIAL")
        self.state_order = State("ORDERING")
        self.state_payment = State("PAYMENT")
        
        self.state = self.state_init
        self.cart = []
        self.nlp = NLP_Engine()
        self.response = ""

    def step(self, user_input=None):
        if user_input is None:
            # Sapaan awal dari bot saat aplikasi dibuka
            self.state = self.state_init
            self.response = "Halo! Selamat datang di **Logic Coffee Shop**. Mau pesan apa hari ini? Ketik nama menu dan jumlahnya untuk memesan."
            return

        user_input_clean = user_input.strip().lower()

        # State 1: INITIAL atau START
        if self.state == self.state_init:
            parsed = self.nlp.parse_order(user_input_clean)
            if parsed:
                self.cart.extend(parsed)
                self.state = self.state_order
                self.response = "Pesanan ditambahkan ke keranjang! Ada yang ingin ditambahkan lagi? Atau ketik **'bayar'** untuk menyelesaikan pesanan."
            else:
                self.response = "Maaf, saya tidak mengerti. Silakan sebutkan pesanan Anda, contoh: *'Pesan 2 kopi dan 1 latte'*."

        # State 2: ORDERING (Sedang memilih/menambah pesanan)
        elif self.state == self.state_order:
            if "bayar" in user_input_clean or "selesai" in user_input_clean:
                if self.cart:
                    self.state = self.state_payment
                    total = sum(item['price'] * item['qty'] for item in self.cart)
                    self.response = f"Baik, pesanan Anda telah dikunci. Total tagihan adalah **Rp {total:,}**. Silakan lakukan pembayaran di kasir. Terima kasih telah memesan!"
                else:
                    self.response = "Keranjang Anda masih kosong. Silakan masukkan pesanan terlebih dahulu."
            else:
                parsed = self.nlp.parse_order(user_input_clean)
                if parsed:
                    self.cart.extend(parsed)
                    self.response = "Pesanan ditambahkan! Ada lagi yang ingin dipesan? Jika sudah cukup, ketik **'bayar'**."
                else:
                    self.response = "Pesan tidak dikenali. Ketik pesanan tambahan atau ketik **'bayar'** jika sudah selesai."

        # State 3: PAYMENT (Selesai/Sudah Bayar)
        elif self.state == self.state_payment:
            self.response = "Transaksi Anda sedang diproses/sudah selesai. Untuk membuat pesanan baru, silakan tekan tombol **'Reset Sistem'** di sebelah kanan."

    def get_response(self):
        return self.response