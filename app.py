import streamlit as st

st.set_page_config(page_title="Teknisi Simulator", page_icon="⚡", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stApp {font-family: Inter, Arial, sans-serif !important;}
.stApp {background:#f4f7fb; color:#172033;}
h1,h2,h3,h4,p,li,label,.stMarkdown {color:#172033;}
h1 {font-weight:800; letter-spacing:-.03em;}
.stButton>button {border-radius:10px; font-weight:700; min-height:2.8rem;}
div[data-testid="stMetric"] {background:white;border:1px solid #dce4ef;padding:14px;border-radius:12px;}
.panel {background:white;border:1px solid #dce4ef;border-radius:14px;padding:18px;margin:8px 0;}
.small-note {color:#53627a;font-size:.94rem;}
.tag {display:inline-block;padding:5px 10px;border-radius:20px;background:#e8f1ff;color:#174ea6;font-weight:700;font-size:.85rem;}
</style>
""", unsafe_allow_html=True)

if "wires" not in st.session_state: st.session_state.wires=[]
if "placed" not in st.session_state: st.session_state.placed=set()
if "mcb_on" not in st.session_state: st.session_state.mcb_on=False
if "passed" not in st.session_state: st.session_state.passed=False

st.title("⚡ Teknisi Simulator")
st.write("Media pembelajaran instalasi listrik rumah — simulasi aman di browser.")
st.info("Simulasi ini hanya untuk pembelajaran. Tidak digunakan sebagai panduan menyentuh atau memasang instalasi listrik bertegangan nyata.")

tab_school, tab_components, tab_quiz, tab_info = st.tabs(["🎓 Sekolah & Praktik", "🔌 Komponen", "🧠 Kuis", "ℹ️ Petunjuk"])

with tab_school:
    st.header("Sekolah Teknisi")
    st.markdown('<span class="tag">Materi dasar: rangkaian 1 lampu dengan 1 saklar</span>', unsafe_allow_html=True)
    st.markdown("""
    **Tujuan praktik:** mengenali fungsi MCB, saklar, lampu, kabel fasa, dan kabel netral.

    **Urutan konsep rangkaian:** sumber fasa → MCB → saklar → lampu → netral.

    Sebelum memulai, pahami bahwa MCB digunakan sebagai pengaman dan saklar mengendalikan nyala lampu.
    """)
    st.subheader("Praktik 1 — Memasang rangkaian 1 lampu")
    st.write("Pilih komponen yang akan dipasang, kemudian buat sambungan kabel melalui pilihan titik sambung.")
    components=["MCB","Saklar","Lampu"]
    cols=st.columns(3)
    for col, comp in zip(cols,components):
        with col:
            checked=st.checkbox(f"Pasang {comp}", value=(comp in st.session_state.placed), key=f"place_{comp}")
            if checked: st.session_state.placed.add(comp)
            else: st.session_state.placed.discard(comp)
    st.markdown("#### Sambungkan kabel")
    wire_options=[
        "Fasa sumber → MCB masuk",
        "MCB keluar → Saklar masuk",
        "Saklar keluar → Lampu fasa",
        "Netral sumber → Lampu netral",
        "Fasa sumber → Lampu fasa (salah)",
        "Fasa sumber → Netral sumber (korsleting)"
    ]
    selected=st.selectbox("Pilih sambungan yang ingin ditambahkan",wire_options,key="wire_choice")
    c1,c2=st.columns([1,1])
    with c1:
        if st.button("＋ Tambahkan sambungan",use_container_width=True):
            if selected not in st.session_state.wires:
                st.session_state.wires.append(selected)
                st.rerun()
            else: st.warning("Sambungan tersebut sudah ditambahkan.")
    with c2:
        if st.button("Hapus semua sambungan",use_container_width=True):
            st.session_state.wires=[]
            st.session_state.passed=False
            st.rerun()
    if st.session_state.wires:
        st.markdown("**Sambungan yang sudah dibuat:**")
        for i,w in enumerate(st.session_state.wires,1):
            st.write(f"{i}. {w}")
    st.toggle("MCB ON (aktifkan simulasi)",key="mcb_on")
    if st.button("▶ UJI RANGKAIAN",type="primary",use_container_width=True):
        required=set(wire_options[:4])
        placed_ok=set(components).issubset(st.session_state.placed)
        wires_ok=required.issubset(set(st.session_state.wires))
        unsafe=any("salah" in w or "korsleting" in w for w in st.session_state.wires)
        if unsafe:
            st.session_state.passed=False
            st.error("Sambungan tidak aman terdeteksi. Periksa kembali jalur fasa dan netral.")
        elif not placed_ok:
            st.session_state.passed=False
            st.warning("Pasang terlebih dahulu MCB, saklar, dan lampu.")
        elif not wires_ok:
            st.session_state.passed=False
            st.warning("Rangkaian belum lengkap. Lengkapi 4 sambungan sesuai urutan.")
        elif not st.session_state.mcb_on:
            st.session_state.passed=False
            st.warning("Rangkaian sudah tersambung. Aktifkan MCB pada simulasi untuk menguji lampu.")
        else:
            st.session_state.passed=True
            st.success("Berhasil! 💡 Lampu menyala. Kamu menyelesaikan Praktik 1 Lampu.")
            st.balloons()
    if st.session_state.passed:
        st.metric("Hasil praktik","LULUS ⭐")
    if st.button("↻ Ulangi praktik"):
        st.session_state.wires=[]
        st.session_state.placed=set()
        st.session_state.mcb_on=False
        st.session_state.passed=False
        st.rerun()

with tab_components:
    st.header("Kamus Komponen")
    data=[
        ("MCB","Pengaman yang memutus rangkaian saat terjadi arus lebih atau hubung singkat."),
        ("Saklar","Membuka dan menutup jalur fasa menuju lampu."),
        ("Lampu","Beban listrik yang mengubah energi listrik menjadi cahaya."),
        ("Kabel fasa","Penghantar sumber tegangan menuju beban melalui pengaman dan saklar."),
        ("Kabel netral","Jalur balik arus dari beban menuju sumber."),
        ("Grounding","Jalur pengaman untuk membantu mengalirkan arus gangguan ke tanah.")
    ]
    for name,desc in data:
        with st.container(border=True):
            st.subheader(name)
            st.write(desc)

with tab_quiz:
    st.header("Kuis Teknisi")
    q1=st.radio("1. Apa fungsi MCB?",["Memutus arus saat terjadi gangguan/arus lebih","Membuat lampu lebih terang","Mengganti fungsi saklar"],key="quiz1")
    q2=st.radio("2. Komponen yang mengendalikan nyala lampu adalah …",["Lampu","Saklar","Kabel netral"],key="quiz2")
    q3=st.radio("3. Urutan jalur fasa pada praktik ini adalah …",["Sumber → MCB → Saklar → Lampu","Sumber → Lampu → MCB → Saklar","Sumber → Netral → Lampu"],key="quiz3")
    if st.button("Periksa jawaban"):
        score=sum([q1.startswith("Memutus"),q2=="Saklar",q3.startswith("Sumber → MCB")])
        st.success(f"Nilai kamu: {score}/3" if score==3 else f"Nilai kamu: {score}/3. Pelajari kembali materi dan coba lagi.")

with tab_info:
    st.header("Petunjuk penggunaan")
    st.markdown("""
    1. Buka tab **Sekolah & Praktik**.
    2. Centang MCB, Saklar, dan Lampu.
    3. Tambahkan empat sambungan yang benar.
    4. Aktifkan MCB pada simulasi.
    5. Tekan **Uji Rangkaian** untuk melihat hasil.

    Gunakan aplikasi ini melalui browser HP atau laptop. Tidak perlu membuka VS Code.
    """)
