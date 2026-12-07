import streamlit as st
from data import DEFAULT, LEVELS, load, rank, rupiah, save

st.set_page_config(page_title="Teknisi Simulator", page_icon="⚡", layout="centered")
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@600;800&family=Share+Tech+Mono&display=swap');
.stApp{background-color:#07201c;background-image:radial-gradient(circle at 1px 1px,rgba(120,255,200,.13) 1px,transparent 0),url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='440' height='440'><g fill='none' stroke='%23103f35' stroke-width='3'><path d='M0 66H88L132 110H264L308 66H440'/><path d='M44 440V330L88 286V176'/><path d='M352 0V132L396 176V352L352 396V440'/></g></svg>");background-size:22px 22px,440px 440px}
html,body,[class*="css"]{font-family:'Share Tech Mono',monospace;color:#fff!important}
.stMarkdown,.stMarkdown p,.stMarkdown li,.stText,.stCaption,.stAlert p,label,[data-testid="stWidgetLabel"], [data-testid="stMarkdownContainer"] p{color:#fff!important}
h1,h2,h3,h4{font-family:'Orbitron',sans-serif!important;letter-spacing:.04em;color:#ffb800!important}
[data-testid="stMetric"]{background:#02100d;border:1px solid #1d6b55;border-radius:8px;padding:10px 14px}
[data-testid="stMetricValue"]{color:#39ff88!important;font-family:'Share Tech Mono',monospace}
[data-testid="stMetricLabel"]{color:#fff!important}
[data-testid="stVerticalBlockBorderWrapper"]{background:rgba(2,16,13,.82);border:1px solid #1d6b55!important;border-radius:10px}
.stButton>button{background:linear-gradient(#ffc933,#e5a100);color:#1a1200!important;font-weight:800;border:0;border-radius:6px}
.stButton>button:hover{filter:brightness(1.12);color:#1a1200!important}
.stTabs [data-baseweb="tab"]{font-family:'Orbitron',sans-serif;font-size:.78rem;color:#fff!important}
.stTabs [aria-selected="true"]{color:#39ff88!important}
.stRadio label,.stCheckbox label,.stSelectbox label{color:#fff!important}
.sym{background:#02100d;border:1px solid #1d6b55;border-radius:10px;padding:8px;text-align:center;height:100%}
.sym svg{width:100%;height:70px;stroke:#5ff2c0;stroke-width:3;fill:none}
.sym b{color:#ffb800;font-family:'Orbitron',sans-serif;font-size:.8rem}.sym p{font-size:.82rem;color:#fff;margin:.2rem 0 0}
.practice-box{background:#02100d;border:1px solid #1d6b55;border-radius:10px;padding:14px;margin:8px 0;color:#fff}
</style>"""
HERO = """<svg viewBox="0 0 560 96" style="width:100%;height:96px" xmlns="http://www.w3.org/2000/svg"><g fill="none" stroke-width="3" stroke-linecap="round"><path d="M40 20H240M320 20H520V76H300M240 76H40V20" stroke="#ffb800"/><path d="M240 20L300 6" stroke="#5ff2c0"/><circle cx="240" cy="20" r="4" fill="#5ff2c0"/><circle cx="320" cy="20" r="4" fill="#5ff2c0"/><circle cx="270" cy="76" r="18" stroke="#5ff2c0"/><path d="M257 63L283 89M283 63L257 89" stroke="#5ff2c0"/></g><text x="40" y="52" fill="#fff" font-size="11" font-family="monospace">PHASE → SAKLAR → LAMPU → NETRAL</text></svg>"""
SYM = {
"Lampu":('<circle cx="60" cy="35" r="18"/><path d="M47 22L73 48M73 22L47 48M10 35H42M78 35H110"/>',"Menyala bila mendapat phase dan netral."),
"Saklar":('<path d="M10 45H40M82 45H110M40 45L78 22"/><circle cx="40" cy="45" r="3"/><circle cx="82" cy="45" r="3"/>',"Membuka atau menutup jalur phase."),
"Stop kontak":('<rect x="35" y="12" width="50" height="46" rx="8"/><circle cx="50" cy="28" r="3"/><circle cx="70" cy="28" r="3"/>',"Menyuplai alat listrik."),
"MCB":('<path d="M10 35H38M82 35H110"/><rect x="38" y="16" width="44" height="38" rx="4"/>',"Memutus arus saat beban berlebih."),
"Ground":('<path d="M60 8V34M36 34H84M45 44H75M54 54H66"/>',"Menyalurkan arus bocor ke tanah."),
"ELCB":('<path d="M10 35H34M86 35H110"/><rect x="34" y="12" width="52" height="46" rx="4"/>',"Memutus listrik saat ada arus bocor.")}
QUIZ=[("Warna kabel netral pada game ini?",["Merah","Biru","Kuning-hijau"],1),("Apa yang dilakukan sebelum memasang kabel?",["Matikan MCB","Pegang kabel telanjang","Langsung tarik kabel"],0),("Phase bertemu netral tanpa beban disebut?",["Seri","Paralel","Korslet"],2),("Fungsi kabel ground?",["Menyalakan lampu","Menyalurkan arus bocor ke tanah","Menambah daya"],1),("Mengapa lampu disusun paralel?",["Satu lampu putus tidak mematikan yang lain","Kabel lebih sedikit","Arus makin kecil"],0)]

def practice():
    st.subheader("PRAKTIK 1 LAMPU DENGAN SAKLAR")
    st.write("Susun komponen, kemudian hubungkan kabel sesuai urutan. Praktik ini berjalan langsung di halaman web.")
    if "p1" not in st.session_state:
        st.session_state.p1={"mcb":False,"switch":False,"lamp":False,"wires":[],"power":False,"done":False}
    p=st.session_state.p1
    st.markdown('<div class="practice-box"><b>LANGKAH 1 — PASANG KOMPONEN</b></div>',unsafe_allow_html=True)
    c1,c2,c3=st.columns(3)
    p["mcb"]=c1.checkbox("Pasang MCB",value=p["mcb"],key="place_mcb")
    p["switch"]=c2.checkbox("Pasang saklar",value=p["switch"],key="place_switch")
    p["lamp"]=c3.checkbox("Pasang lampu",value=p["lamp"],key="place_lamp")
    st.markdown('<div class="practice-box"><b>LANGKAH 2 — SAMBUNGKAN KABEL</b><br/>Urutan: MCB ke saklar, saklar ke lampu, lalu lampu ke netral.</div>',unsafe_allow_html=True)
    choices=["MCB → Saklar (phase/merah)","Saklar → Lampu (phase/merah)","Lampu → Netral (biru)"]
    for i,ch in enumerate(choices):
        checked=ch in p["wires"]
        val=st.checkbox(ch,value=checked,key=f"wire_{i}")
        if val and ch not in p["wires"]: p["wires"].append(ch)
        if not val and ch in p["wires"]: p["wires"].remove(ch)
    st.markdown('<div class="practice-box"><b>LANGKAH 3 — UJI RANGKAIAN</b></div>',unsafe_allow_html=True)
    p["power"]=st.toggle("Nyalakan MCB",value=p["power"],key="power_mcb")
    ready=p["mcb"] and p["switch"] and p["lamp"] and all(x in p["wires"] for x in choices)
    if st.button("⚡ UJI / NYALAKAN LAMPU",key="test_practice",use_container_width=True):
        if not (p["mcb"] and p["switch"] and p["lamp"]): st.warning("Pasang MCB, saklar, dan lampu terlebih dahulu.")
        elif len(p["wires"])<3: st.warning("Sambungan belum lengkap. Periksa tiga jalur kabel.")
        elif not p["power"]: st.warning("Rangkaian sudah tersambung. Nyalakan MCB untuk menguji.")
        else:
            p["done"]=True
            S=load(); S["tut"]=True; S["unlocked"]=max(1,S["unlocked"]); save(S)
            st.success("BERHASIL! Lampu menyala. Praktik 1 lampu selesai.")
            st.balloons()
    if p["done"] and ready and p["power"]:
        st.markdown("<h2 style='text-align:center;color:#ffe66d!important'>💡 LAMPU MENYALA</h2>",unsafe_allow_html=True)
    elif p["power"] and not ready:
        st.warning("MCB aktif, tetapi rangkaian belum lengkap. Periksa komponen dan kabel.")
    if st.button("↻ ULANGI PRAKTIK",key="reset_practice"):
        st.session_state.p1={"mcb":False,"switch":False,"lamp":False,"wires":[],"power":False,"done":False}
        st.rerun()

st.markdown(CSS,unsafe_allow_html=True)
S=load()
st.title("⚡ TEKNISI SIMULATOR")
st.markdown('<span style="color:#fff">● Instalasi Listrik Rumah · PT Listrik Jaya</span>',unsafe_allow_html=True)
st.markdown(HERO,unsafe_allow_html=True)
c1,c2,c3=st.columns(3); c1.metric("PANGKAT",rank(S)); c2.metric("SALDO",rupiah(S["money"])); c3.metric("BINTANG",sum(S["stars"].values()))
if st.button("🔄 Muat ulang progres"):
    st.rerun()
tabs=st.tabs(["📋 Orderan","🎓 Sekolah","🔌 Komponen","🧠 Kuis","🛒 Toko","ℹ️ Info"])
with tabs[0]:
    for L in LEVELS[1:]:
        locked=L["id"]>S["unlocked"]
        with st.container(border=True):
            st.subheader(f"LEVEL {L['id']} · {L['client']}  "+("🔒" if locked else "★"*S["stars"].get(str(L['id']),0)))
            if locked: st.caption("Selesaikan level sebelumnya untuk membuka orderan ini."); continue
            for line in L["chat"]: st.write(f"{L['ava']} {line}")
            st.markdown(f"**Tugas:** {L['task']}"); st.caption(f"📘 {L['learn']}")
            st.info("Mode orderan lanjutan memerlukan modul permainan desktop. Praktik 1 lampu tersedia langsung di tab Sekolah.")
with tabs[1]:
    st.markdown("#### 1. KENALAN ALAT")
    st.markdown("🔴 Phase · merah　 🔵 Netral · biru　 🟢 Ground · kuning-hijau")
    st.write("**MCB** memutus arus saat beban berlebih. **Saklar** membuka dan menutup jalur ke lampu. **Stop kontak** menyuplai alat listrik. **Lampu** menyala bila mendapat phase dan netral.")
    st.markdown("#### 2. ATURAN AMAN")
    st.write("✅ Matikan MCB sebelum memasang kabel. Jangan menyambungkan phase langsung ke netral dan jangan menyentuh kabel telanjang.")
    st.markdown("#### 3. CARA MAIN")
    st.write("Pasang komponen MCB, saklar, dan lampu. Hubungkan phase melalui saklar menuju lampu, lalu hubungkan netral ke lampu.")
    st.markdown("**Status praktik:** "+("✔ sudah lulus" if S["tut"] else "belum selesai"))
    if st.button("🔧 MULAI PRAKTIK 1 LAMPU",use_container_width=True):
        st.session_state.show_practice=True
    if st.session_state.get("show_practice",False): practice()
with tabs[2]:
    st.markdown("#### SIMBOL KOMPONEN")
    items=list(SYM.items())
    for row in range(0,len(items),3):
        cols=st.columns(3)
        for col,(name,(svg,desc)) in zip(cols,items[row:row+3]): col.markdown(f'<div class="sym"><svg viewBox="0 0 120 70">{svg}</svg><b>{name}</b><p>{desc}</p></div>',unsafe_allow_html=True)
    st.markdown("#### SERI vs PARALEL")
    st.write("**Seri:** satu jalur; jika satu beban terputus, rangkaian terputus. **Paralel:** setiap beban memiliki cabang sendiri.")
    st.info("Tegangan listrik rumah berbahaya. Simulasi ini hanya untuk pembelajaran; jangan praktik pada jaringan listrik nyata.")
with tabs[3]:
    st.markdown("#### KUIS TEKNISI")
    with st.form("kuis"):
        ans=[st.radio(f"{i+1}. {q}",opts,index=None,key=f"quiz{i}") for i,(q,opts,_) in enumerate(QUIZ)]
        sent=st.form_submit_button("KIRIM JAWABAN")
    if sent:
        if None in ans: st.warning("Jawab semua soal terlebih dahulu.")
        else:
            score=sum(opts[k]==a for (_,opts,k),a in zip(QUIZ,ans)); st.success(f"Nilai kamu: {score}/5") if score>=4 else st.warning(f"Nilai kamu: {score}/5")
            if score>=4 and not S.get("quiz_bonus"):
                S["money"]+=50000; S["quiz_bonus"]=True; save(S); st.success("Bonus Rp50.000 masuk ke saldo!")
with tabs[4]:
    for k,name,cost,desc in [("gloves","🧤 Sarung tangan isolasi",100000,"Tambah 1 nyawa di setiap level."),("tespen","🔦 Tespen",150000,"Tombol petunjuk untuk permainan." )]:
        with st.container(border=True):
            st.markdown(f"**{name}** · {rupiah(cost)}"); st.caption(desc)
            if S[k]: st.write("✔ Dimiliki")
            elif st.button("BELI",key="buy_"+k,disabled=S["money"]<cost): S["money"]-=cost; S[k]=True; save(S); st.rerun()
with tabs[5]:
    st.write("Sistem nilai menggunakan bintang berdasarkan hasil penyelesaian level. Materi mencakup MCB, saklar, lampu, stop kontak, netral, dan grounding.")
    with st.expander("Reset semua progres"):
        if st.button("Hapus progres"):
            save(dict(DEFAULT)); st.session_state.pop("p1",None); st.rerun()
