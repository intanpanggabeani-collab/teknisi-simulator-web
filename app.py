"""Dashboard Streamlit bertema elektronika: orderan klien, Sekolah Teknisi, kamus komponen, kuis, toko.
Jalankan:  streamlit run app.py
"""
import os
import subprocess
import sys

import streamlit as st

from data import DEFAULT, LEVELS, load, rank, rupiah, save

HERE = os.path.dirname(os.path.abspath(__file__))

if getattr(sys, "frozen", False):
    GAME = os.path.join(sys._MEIPASS, "teknisi_game.exe")
else:
    GAME = os.path.join(HERE, "teknisi_game.py")

st.set_page_config(page_title="Teknisi Simulator", page_icon="⚡", layout="centered")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@600;800&family=Share+Tech+Mono&display=swap');
.stApp{background-color:#07201c;
 background-image:radial-gradient(circle at 1px 1px,rgba(120,255,200,.13) 1px,transparent 0),
 url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='440' height='440'><g fill='none' stroke='%23103f35' stroke-width='3'><path d='M0 66H88L132 110H264L308 66H440'/><path d='M44 440V330L88 286V176'/><path d='M352 0V132L396 176V352L352 396V440'/><path d='M176 440V374H264'/></g><g fill='%23103f35'><circle cx='88' cy='66' r='6'/><circle cx='308' cy='66' r='6'/><circle cx='88' cy='176' r='6'/><circle cx='264' cy='374' r='6'/><circle cx='352' cy='396' r='6'/></g></svg>");
 background-size:22px 22px,440px 440px}
html,body,[class*="css"]{font-family:'Share Tech Mono',monospace}
h1,h2,h3,h4{font-family:'Orbitron',sans-serif!important;letter-spacing:.04em;color:#ffb800}
h1{text-shadow:0 0 14px rgba(255,184,0,.55)}
[data-testid="stMetric"]{background:#02100d;border:1px solid #1d6b55;border-radius:8px;padding:10px 14px;box-shadow:inset 0 0 14px rgba(0,255,150,.08)}
[data-testid="stMetricValue"]{color:#39ff88;font-family:'Share Tech Mono',monospace;text-shadow:0 0 8px rgba(57,255,136,.6)}
[data-testid="stMetricLabel"]{color:#7fb8a8}
[data-testid="stVerticalBlockBorderWrapper"]{background:rgba(2,16,13,.72);border:1px solid #1d6b55!important;border-radius:10px}
.stButton>button{background:linear-gradient(#ffc933,#e5a100);color:#1a1200;font-weight:800;border:0;border-radius:6px;letter-spacing:.03em;box-shadow:0 0 0 1px #6b4d00,0 3px 0 #8a6200}
.stButton>button:hover{filter:brightness(1.12);box-shadow:0 0 14px rgba(255,184,0,.7),0 3px 0 #8a6200;color:#1a1200}
.stButton>button:disabled{background:#233a35;color:#6a8a80;box-shadow:none}
.stTabs [data-baseweb="tab"]{font-family:'Orbitron',sans-serif;font-size:.78rem;color:#7fb8a8}
.stTabs [aria-selected="true"]{color:#39ff88}
[data-testid="stChatMessage"]{background:#0b2b25;border:1px solid #1d6b55;border-radius:12px}
.sym{background:#02100d;border:1px solid #1d6b55;border-radius:10px;padding:8px;text-align:center;height:100%}
.sym svg{width:100%;height:70px;stroke:#5ff2c0;stroke-width:3;fill:none;stroke-linecap:round;stroke-linejoin:round}
.sym b{color:#ffb800;font-family:'Orbitron',sans-serif;font-size:.8rem}
.sym p{font-size:.82rem;color:#b9d8cf;margin:.2rem 0 0}
.flow{stroke-dasharray:8 8;animation:fl 1s linear infinite}
@keyframes fl{to{stroke-dashoffset:-16}}
.led{display:inline-block;width:10px;height:10px;border-radius:50%;background:#39ff88;box-shadow:0 0 8px #39ff88;margin-right:6px}
@media (prefers-reduced-motion:reduce){.flow{animation:none}}
</style>
"""

HERO = """
<svg viewBox="0 0 560 96" style="width:100%;height:96px" xmlns="http://www.w3.org/2000/svg">
 <g fill="none" stroke-width="3" stroke-linecap="round">
  <path class="flow" d="M40 20H240M320 20H520V76H300M240 76H40V20" stroke="#ffb800"/>
  <path d="M240 20L300 6" stroke="#5ff2c0"/><circle cx="240" cy="20" r="4" fill="#5ff2c0"/><circle cx="320" cy="20" r="4" fill="#5ff2c0"/>
  <circle cx="270" cy="76" r="18" stroke="#5ff2c0" fill="rgba(255,212,59,.25)"/><path d="M257 63L283 89M283 63L257 89" stroke="#5ff2c0"/>
 </g>
 <text x="40" y="52" fill="#7fb8a8" font-size="11" font-family="monospace">PHASE → SAKLAR → LAMPU → NETRAL</text>
</svg>
"""

SYM = {
    "Lampu": ('<circle cx="60" cy="35" r="18"/><path d="M47 22L73 48M73 22L47 48M10 35H42M78 35H110"/>', "Menyala bila dapat phase dan netral."),
    "Saklar": ('<path d="M10 45H40M82 45H110M40 45L78 22"/><circle cx="40" cy="45" r="3"/><circle cx="82" cy="45" r="3"/>', "Membuka atau menutup jalur phase."),
    "Stop kontak": ('<rect x="35" y="12" width="50" height="46" rx="8"/><circle cx="50" cy="28" r="3"/><circle cx="70" cy="28" r="3"/><path d="M52 46Q60 54 68 46"/>', "Menyuplai alat; punya lubang ground."),
    "MCB": ('<path d="M10 35H38M82 35H110"/><rect x="38" y="16" width="44" height="38" rx="4"/><path d="M48 44Q60 20 72 44"/>', "Memutus arus saat beban berlebih."),
    "Ground": ('<path d="M60 8V34M36 34H84M45 44H75M54 54H66"/>', "Membuang arus bocor ke tanah."),
    "ELCB": ('<path d="M10 35H34M86 35H110"/><rect x="34" y="12" width="52" height="46" rx="4"/><circle cx="60" cy="35" r="10"/><path d="M60 25V35L67 40"/>', "Memutus listrik saat ada arus bocor."),
}

QUIZ = [
    ("Warna kabel netral pada game ini?", ["Merah", "Biru", "Kuning-hijau"], 1),
    ("Apa yang dilakukan pertama sebelum memasang kabel?", ["Matikan MCB", "Pegang kabel telanjang", "Langsung tarik kabel"], 0),
    ("Phase bertemu netral tanpa beban disebut?", ["Seri", "Paralel", "Korslet"], 2),
    ("Fungsi kabel ground?", ["Menyalakan lampu", "Menyalurkan arus bocor ke tanah", "Menambah daya listrik"], 1),
    ("Mengapa lampu dalam satu ruangan disusun paralel?", ["Satu lampu putus tidak mematikan yang lain", "Agar kabel lebih sedikit", "Agar arus makin kecil"], 0),
]



def launch(level_id):

    # Memastikan file game tersedia
    if not os.path.exists(GAME):
        st.error(f"File game tidak ditemukan: {GAME}")
        return

    try:

        # Jika aplikasi sudah menjadi EXE
        if getattr(sys, "frozen", False):

            subprocess.Popen(
                [GAME, "--level", str(level_id)],
                cwd=os.path.dirname(GAME)
            )

        # Jika dijalankan melalui VS Code
        else:

            subprocess.Popen(
                [
                    sys.executable,
                    GAME,
                    "--level",
                    str(level_id)
                ],
                cwd=HERE
            )

        st.success(
            "Jendela game berhasil dibuka. "
            "Setelah selesai bermain, klik Muat ulang progres."
        )

    except Exception as e:
        st.error(f"Gagal membuka game: {e}")



S = load()
st.markdown(CSS, unsafe_allow_html=True)
st.title("⚡ TEKNISI SIMULATOR")
st.markdown('<span class="led"></span>Instalasi Listrik Rumah · PT Listrik Jaya', unsafe_allow_html=True)
st.markdown(HERO, unsafe_allow_html=True)

c1, c2, c3 = st.columns(3)
c1.metric("PANGKAT", rank(S))
c2.metric("SALDO", rupiah(S["money"]))
c3.metric("BINTANG", sum(S["stars"].values()))
if st.button("🔄 Muat ulang progres"):
    st.rerun()

tabs = st.tabs(["📋 Orderan", "🎓 Sekolah", "🔌 Komponen", "🧠 Kuis", "🛒 Toko", "ℹ️ Info"])

with tabs[0]:
    for L in LEVELS[1:]:
        locked = L["id"] > S["unlocked"]
        stars = S["stars"].get(str(L["id"]), 0)
        with st.container(border=True):
            st.subheader(f"LEVEL {L['id']} · {L['client']}  " + ("🔒" if locked else "★" * stars + "☆" * (3 - stars)))
            if locked:
                st.caption("Selesaikan level sebelumnya untuk membuka orderan ini.")
                continue
            for line in L["chat"]:
                with st.chat_message("user", avatar=L["ava"]):
                    st.write(line)
            st.markdown(f"**Tugas:** {L['task']}")
            st.caption(f"📘 {L['learn']}")
            if L["id"] == 1 and not S["tut"]:
                st.info("Selesaikan Sekolah Teknisi dulu (tab Sekolah) sebelum Level 1.")
            elif st.button("▶ TERIMA ORDERAN", key=f"play{L['id']}"):
                launch(L["id"])

with tabs[1]:
    st.markdown("#### 1. KENALAN ALAT")
    st.markdown(":red-badge[Phase · merah] :blue-badge[Netral · biru] :green-badge[Ground · kuning-hijau]")
    st.write("**MCB** memutus arus saat beban berlebih. **Saklar** membuka dan menutup jalur ke lampu. "
             "**Stop kontak** menyuplai alat listrik. **Lampu** menyala bila dapat phase dan netral.")
    st.markdown("#### 2. ATURAN AMAN")
    st.write("✅ Matikan MCB dulu sebelum memasang kabel (kalau tidak, kesetrum dan nyawa berkurang).")
    st.write("✅ Jangan sambung phase ke netral: itu korslet. ✅ Jangan pegang kabel telanjang.")
    st.markdown("#### 3. CARA MAIN")
    st.write("Klik kotak putus-putus untuk memasang komponen, lalu tarik kabel dari satu titik ke titik lain "
             "(atau klik dua titik berurutan). Phase: MCB → saklar → lampu. Netral: lampu → bus N. "
             "Stop kontak ambil phase langsung dari MCB.")
    st.markdown("**Praktik:** " + ("✔ sudah lulus" if S["tut"] else "pasang 1 lampu dengan saklar."))
    if st.button("🔧 MULAI PRAKTIK 1 LAMPU"):
        launch(0)

with tabs[2]:
    st.markdown("#### SIMBOL KOMPONEN")
    items = list(SYM.items())
    for row in range(0, len(items), 3):
        cols = st.columns(3)
        for col, (name, (svg, desc)) in zip(cols, items[row:row + 3]):
            col.markdown(f'<div class="sym"><svg viewBox="0 0 120 70">{svg}</svg><b>{name}</b><p>{desc}</p></div>', unsafe_allow_html=True)
    st.markdown("#### SERI vs PARALEL")
    a, b = st.columns(2)
    a.markdown('<div class="sym"><svg viewBox="0 0 120 70"><path d="M10 35H30M90 35H110"/><circle cx="45" cy="35" r="12"/><circle cx="75" cy="35" r="12"/></svg>'
               '<b>Seri</b><p>Satu jalur. Satu lampu putus, semua padam.</p></div>', unsafe_allow_html=True)
    b.markdown('<div class="sym"><svg viewBox="0 0 120 70"><path d="M10 35H30M90 35H110M30 18V52M90 18V52M30 18H48M72 18H90M30 52H48M72 52H90"/><circle cx="60" cy="18" r="11"/><circle cx="60" cy="52" r="11"/></svg>'
               '<b>Paralel</b><p>Tiap lampu punya jalur sendiri. Satu putus, yang lain tetap nyala.</p></div>', unsafe_allow_html=True)
    st.info("Tegangan listrik rumah di Indonesia sekitar 220 V. Arus hanya mengalir pada rangkaian tertutup: phase → beban → netral.")

with tabs[3]:
    st.markdown("#### KUIS TEKNISI")
    st.caption("Jawab semua soal. Nilai 4 ke atas mendapat bonus Rp50.000 (sekali saja).")
    with st.form("kuis"):
        ans = [st.radio(f"{i + 1}. {q}", opts, index=None, key=f"q{i}") for i, (q, opts, _) in enumerate(QUIZ)]
        sent = st.form_submit_button("KIRIM JAWABAN")
    if sent:
        if None in ans:
            st.warning("Jawab semua soal dulu.")
        else:
            score = sum(opts[k] == a for (_, opts, k), a in zip(QUIZ, ans))
            (st.success if score >= 4 else st.warning)(f"Nilai kamu: {score}/{len(QUIZ)}")
            for (q, opts, k), a in zip(QUIZ, ans):
                if opts[k] != a:
                    st.write(f"❌ {q} → jawaban benar: **{opts[k]}**")
            if score >= 4 and not S.get("quiz_bonus"):
                S["money"] += 50000
                S["quiz_bonus"] = True
                save(S)
                st.balloons()
                st.success("Bonus Rp50.000 masuk ke saldo!")

with tabs[4]:
    shop = [("gloves", "🧤 Sarung tangan isolasi", 100000, "Tambah 1 nyawa di setiap level."),
            ("tespen", "🔦 Tespen", 150000, "Tombol petunjuk: menyorot sambungan atau kabel nyasar.")]
    for k, name, cost, desc in shop:
        with st.container(border=True):
            st.markdown(f"**{name}** · {rupiah(cost)}")
            st.caption(desc)
            if S[k]:
                st.write("✔ Dimiliki")
            elif st.button("BELI", key="buy" + k, disabled=S["money"] < cost):
                S["money"] -= cost
                S[k] = True
                save(S)
                st.rerun()

with tabs[5]:
    st.markdown("**Sistem nilai:** bintang 1-3 tergantung waktu dan jumlah kesalahan. "
                "Bayaran = bintang × Rp50.000 × nomor level. Korslet atau kesetrum mengurangi nyawa; nyawa habis berarti game over.")
    st.markdown("**Yang dipelajari per level:**")
    for L in LEVELS[1:]:
        st.write(f"Level {L['id']}: {L['learn']}")
    with st.expander("Reset semua progres"):
        if st.button("Hapus progres"):
            save(dict(DEFAULT))
            st.rerun()
