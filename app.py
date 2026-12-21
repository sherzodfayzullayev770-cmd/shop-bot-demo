import streamlit as st

# ---------- Ma'lumotlar ----------
CATALOG = {
    "🎧 Quloqchinlar": [
        {"name": "AirPods Pro kloni", "price": 85000},
        {"name": "JBL T110", "price": 95000},
        {"name": "Samsung AKG", "price": 120000},
        {"name": "Baseus Bowie", "price": 150000},
    ],
    "🔌 Zaryadlovchilar": [
        {"name": "Fast charger 20W", "price": 45000},
        {"name": "Wireless charger", "price": 90000},
        {"name": "Power bank 10000mAh", "price": 130000},
        {"name": "Kabel USB-C 1m", "price": 25000},
    ],
    "🛡 Himoya g'iloflar": [
        {"name": "iPhone 15 Pro case", "price": 60000},
        {"name": "Samsung S24 case", "price": 55000},
        {"name": "Universal case", "price": 35000},
        {"name": "Screen protector", "price": 40000},
    ],
}


def find_product(name):
    for cat, items in CATALOG.items():
        for p in items:
            if p["name"] == name:
                return p, cat
    return None, None


def init_state():
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "cart" not in st.session_state:
        st.session_state.cart = []
    if "orders" not in st.session_state:
        st.session_state.orders = []
    if "order_counter" not in st.session_state:
        st.session_state.order_counter = 1000
    if "stage" not in st.session_state:
        st.session_state.stage = "idle"
    if "current_category" not in st.session_state:
        st.session_state.current_category = None
    if "current_product" not in st.session_state:
        st.session_state.current_product = None
    if "checkout_name" not in st.session_state:
        st.session_state.checkout_name = None
    if "initialized" not in st.session_state:
        st.session_state.initialized = False
    if not st.session_state.initialized:
        st.session_state.initialized = True
        st.session_state.messages.append({
            "role": "assistant",
            "text": ("Assalomu alaykum! 👋\n\n"
                     "Do'konimizga xush kelibsiz.\n"
                     "Telefon aksessuarlari: quloqchinlar, zaryadlovchilar, himoya g'iloflar.\n\n"
                     "Quyidagi menyudan foydalaning 👇"),
            "buttons": None,
        })


def show_cart(msgs):
    cart = st.session_state.cart
    if not cart:
        msgs.append({"role": "assistant", "text": "🛒 Savat bo'sh.\n\nKatalogdan mahsulot tanlang.", "buttons": ["📋 Katalog"]})
        return
    text = "🛒 Savatingiz:\n\n"
    total = 0
    for item in cart:
        text += f"• {item['name']} — {item['price']:,} so'm\n".replace(",", " ")
        total += item["price"]
    text += f"\n💰 Jami: {total:,} so'm".replace(",", " ")
    msgs.append({"role": "assistant", "text": text, "buttons": ["✅ Buyurtma berish", "🗑 Savatni tozalash", "📋 Katalog"]})


def show_orders(msgs):
    orders = st.session_state.orders
    if not orders:
        msgs.append({"role": "assistant", "text": "📦 Sizda hali buyurtmalar yo'q.", "buttons": ["📋 Katalog"]})
        return
    text = "📦 Sizning buyurtmalaringiz:\n\n"
    for o in orders:
        text += f"#{o['id']} — {o['total']:,} so'm — {o['status']}\n".replace(",", " ")
        for it in o["items"]:
            text += f"   • {it['name']} — {it['price']:,} so'm\n".replace(",", " ")
        text += "\n"
    msgs.append({"role": "assistant", "text": text, "buttons": ["📋 Katalog"]})


def handle_action(action):
    msgs = st.session_state.messages
    msgs.append({"role": "user", "text": action, "buttons": None})

    if action == "📋 Katalog":
        st.session_state.stage = "catalog"
        st.session_state.current_category = None
        cats = list(CATALOG.keys())
        msgs.append({"role": "assistant", "text": "📁 Kategoriyani tanlang:", "buttons": cats + ["🔙 Bosh menyu"]})

    elif action in CATALOG:
        st.session_state.stage = "category"
        st.session_state.current_category = action
        btns = [p["name"] for p in CATALOG[action]] + ["🔙 Kategoriyalar"]
        msgs.append({"role": "assistant", "text": f"📦 {action}\n\nMahsulotni tanlang:", "buttons": btns})

    elif action == "🔙 Kategoriyalar":
        st.session_state.stage = "catalog"
        cats = list(CATALOG.keys())
        msgs.append({"role": "assistant", "text": "📁 Kategoriyani tanlang:", "buttons": cats + ["🔙 Bosh menyu"]})

    elif action == "🔙 Bosh menyu":
        st.session_state.stage = "idle"
        msgs.append({"role": "assistant", "text": "Bosh menyu. Quyidagi tugmalardan foydalaning 👇", "buttons": None})

    else:
        prod, cat = find_product(action)
        if prod:
            st.session_state.stage = "product"
            st.session_state.current_product = action
            msgs.append({"role": "assistant", "text": f"📦 {prod['name']}\n💰 Narxi: {prod['price']:,} so'm\n\nSavatga qo'shasizmi?".replace(",", " "), "buttons": ["🛒 Savatga qo'shish", "🔙 Orqaga"]})
        elif action == "🛒 Savatga qo'shish":
            cp = st.session_state.current_product
            prod, cat = find_product(cp)
            if prod:
                st.session_state.cart.append({"name": prod["name"], "price": prod["price"]})
                n = len(st.session_state.cart)
                msgs.append({"role": "assistant", "text": f"✅ Savatga qo'shildi!\n\nSavatda {n} ta mahsulot bor.", "buttons": ["🛒 Savatni ko'rish", "📋 Katalogga qaytish"]})
        elif action in ("🛒 Savatni ko'rish", "🛒 Savat"):
            show_cart(msgs)
        elif action == "📋 Katalogga qaytish":
            st.session_state.stage = "catalog"
            cats = list(CATALOG.keys())
            msgs.append({"role": "assistant", "text": "📁 Kategoriyani tanlang:", "buttons": cats + ["🔙 Bosh menyu"]})
        elif action == "🔙 Orqaga":
            if st.session_state.current_category:
                cat = st.session_state.current_category
                btns = [p["name"] for p in CATALOG[cat]] + ["🔙 Kategoriyalar"]
                msgs.append({"role": "assistant", "text": f"📦 {cat}\n\nMahsulotni tanlang:", "buttons": btns})
                st.session_state.stage = "category"
            else:
                st.session_state.stage = "catalog"
                cats = list(CATALOG.keys())
                msgs.append({"role": "assistant", "text": "📁 Kategoriyani tanlang:", "buttons": cats + ["🔙 Bosh menyu"]})
        elif action == "✅ Buyurtma berish":
            if not st.session_state.cart:
                msgs.append({"role": "assistant", "text": "Savat bo'sh. Avval mahsulot qo'shing.", "buttons": ["📋 Katalog"]})
            else:
                st.session_state.stage = "checkout_name"
                msgs.append({"role": "assistant", "text": "📝 Buyurtma berish.\n\nIsmingizni kiriting:", "buttons": ["❌ Bekor qilish"]})
        elif action == "🗑 Savatni tozalash":
            st.session_state.cart = []
            msgs.append({"role": "assistant", "text": "🗑 Savat tozalandi.", "buttons": ["📋 Katalog"]})
        elif action == "📦 Buyurtmalarim":
            show_orders(msgs)
        elif action == "❌ Bekor qilish":
            st.session_state.stage = "idle"
            msgs.append({"role": "assistant", "text": "Buyurtma bekor qilindi.", "buttons": None})
        else:
            msgs.append({"role": "assistant", "text": "Tushunmadim. Menyudan foydalaning 👇", "buttons": None})


def handle_text(prompt):
    stage = st.session_state.stage
    msgs = st.session_state.messages
    msgs.append({"role": "user", "text": prompt, "buttons": None})
    if stage == "checkout_name":
        name = prompt.strip()
        if not name:
            msgs.append({"role": "assistant", "text": "Ism bo'sh bo'lmasin. Qayta kiriting:", "buttons": ["❌ Bekor qilish"]})
            return
        st.session_state.checkout_name = name
        st.session_state.stage = "checkout_phone"
        msgs.append({"role": "assistant", "text": f"Rahmat, {name}! 📞\n\nTelefon raqamingizni kiriting:", "buttons": ["❌ Bekor qilish"]})
    elif stage == "checkout_phone":
        digits = "".join(c for c in prompt if c.isdigit())
        if len(digits) < 9:
            msgs.append({"role": "assistant", "text": "Telefon raqam noto'g'ri. Qayta kiriting:", "buttons": ["❌ Bekor qilish"]})
            return
        name = st.session_state.checkout_name or "Mijoz"
        cart = list(st.session_state.cart)
        total = sum(i["price"] for i in cart)
        st.session_state.order_counter += 1
        oid = st.session_state.order_counter
        order = {"id": oid, "items": cart, "name": name, "phone": prompt.strip(), "total": total, "status": "Qabul qilindi"}
        st.session_state.orders.append(order)
        st.session_state.cart = []
        st.session_state.stage = "idle"
        st.session_state.checkout_name = None
        total_str = f"{total:,}".replace(",", " ")
        msgs.append({"role": "assistant", "text": (f"✅ Buyurtma qabul qilindi!\n\n"
                                                   f"📦 Buyurtma raqami: #{oid}\n"
                                                   f"👤 Ism: {name}\n"
                                                   f"📞 Telefon: {prompt.strip()}\n"
                                                   f"💰 Jami: {total_str} so'm\n\n"
                                                   f"Tez orada siz bilan bog'lanamiz. Rahmat! 🙏"), "buttons": ["📦 Buyurtmalarim", "📋 Katalog"]})
    else:
        msgs.append({"role": "assistant", "text": "Menyudan foydalaning yoki 'Katalog' tugmasini bosing 👇", "buttons": None})


# ---------- Sahifa ----------
st.set_page_config(page_title="Do'kon bot namunasi", page_icon="🛍", layout="centered")

st.markdown("""
<style>
.stApp { background-color: #0e1117; }
section[data-testid="stSidebar"] { background-color: #161b22; }
div[data-testid="stChatMessage"] { background-color: #161b22; border-radius: 12px; }
footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

init_state()

st.markdown("### 🛍 Do'kon bot namunasi")
st.caption("Telefon aksessuarlari do'koni — namuna")

clicked = None

for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"], avatar=("👤" if msg["role"] == "user" else "🤖")):
        st.markdown(msg["text"])
        if msg["role"] == "assistant" and msg.get("buttons") and i == len(st.session_state.messages) - 1:
            btns = msg["buttons"]
            cols = st.columns(min(len(btns), 4))
            for j, b in enumerate(btns):
                col = cols[j % len(cols)]
                if col.button(b, key=f"hist_btn_{i}_{j}"):
                    clicked = b

prompt = st.chat_input("Xabar yozing...")
if prompt:
    handle_text(prompt)
    st.rerun()

st.divider()
st.caption("Menyu")
mcols = st.columns(3)
menu_items = ["📋 Katalog", "🛒 Savat", "📦 Buyurtmalarim"]
for j, item in enumerate(menu_items):
    if mcols[j].button(item, key=f"menu_{j}", use_container_width=True):
        clicked = item

st.markdown("---")
st.caption("Namuna: SHERZOD FAYZULLAYEV")

if clicked is not None:
    handle_action(clicked)
    st.rerun()
