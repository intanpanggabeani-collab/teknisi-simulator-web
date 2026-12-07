"""Data bersama: level, progres tersimpan, dan pembangun rangkaian.
Dipakai oleh app.py (Streamlit) dan teknisi_game.py (Pygame)."""
import json
import os

SAVE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "progress.json")
DEFAULT = {"unlocked": 1, "stars": {}, "money": 0, "tut": False, "gloves": False, "tespen": False}
KIND = {"s": "Saklar", "l": "Lampu", "o": "Stop Kontak"}
RANKS = ["Teknisi Magang", "Teknisi Junior", "Teknisi Madya", "Teknisi Utama", "Teknisi Senior", "Teknisi Master"]


def load():
    s = dict(DEFAULT)
    try:
        with open(SAVE, encoding="utf-8") as f:
            s.update(json.load(f))
    except (OSError, ValueError):
        pass
    if s["stars"].get("4"):
        s["unlocked"] = max(s["unlocked"], 5)
    return s


def save(s):
    with open(SAVE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


def rank(s):
    return RANKS[min(5, s["unlocked"] - 1 + (1 if s["stars"].get("5") else 0))]


def key(a, b):
    return "|".join(sorted([a, b]))


def rupiah(n):
    return "Rp " + f"{n:,}".replace(",", ".")


# item: (tipe, id, ruang, mcb, saklar, label)   tipe: s=saklar, l=lampu, o=stop kontak
LEVELS = [
    {"id": 0, "tut": True, "rooms": ["Ruang Latihan"], "mcb": ["MCB"], "par": 150, "task": "Pasang 1 lampu dengan saklar.", "learn": "",
     "items": [("s", "s1", 0, 0), ("l", "l1", 0, 0, "s1")]},
    {"id": 1, "client": "Ibu Ani", "ava": "👩", "rooms": ["Lantai 2", "Lantai 1"], "mcb": ["MCB Utama"], "par": 240,
     "chat": ["Halo dek, tolong pasangin listrik rumah 2 tingkat saya ya. Yang simpel aja 🙏",
              "Butuh 1 MCB utama, 2 lampu tiap lantai, 2 stop kontak dan 2 saklar."],
     "task": "Pasang 1 MCB utama, 4 lampu (2 per lantai), 2 saklar, 2 stop kontak.",
     "learn": "Rangkaian seri (saklar–lampu) dan paralel (lampu–lampu), beda kabel phase dan netral.",
     "items": [("s", "s2", 0, 0), ("l", "l3", 0, 0, "s2"), ("l", "l4", 0, 0, "s2"), ("o", "o2", 0, 0),
               ("s", "s1", 1, 0), ("l", "l1", 1, 0, "s1"), ("l", "l2", 1, 0, "s1"), ("o", "o1", 1, 0)]},
    {"id": 2, "client": "Pak Budi", "ava": "👨", "rooms": ["Ruang Tamu & Kamar", "Dapur"], "mcb": ["MCB 1 - Lampu", "MCB 2 - Dapur"], "par": 200,
     "chat": ["Dek, rumah saya sering jeglek 😩", "Tolong diperbaiki dan tambah instalasi dapur: kulkas sama rice cooker ya."],
     "task": "Pisahkan beban: MCB 1 untuk lampu, MCB 2 untuk stop kontak kulkas dan rice cooker.",
     "learn": "Pembagian beban, fungsi MCB, dan kenapa listrik jeglek kalau semua beban dijadikan satu.",
     "items": [("s", "s1", 0, 0), ("l", "l1", 0, 0, "s1"), ("l", "l2", 0, 0, "s1"),
               ("o", "o1", 1, 1, 0, "Kulkas"), ("o", "o2", 1, 1, 0, "Rice Cooker")]},
    {"id": 3, "client": "Kak Sinta", "ava": "👩‍🦰", "rooms": ["Jalur 1 - Lampu hias (saklar ganda)", "Jalur 2 - Meja charger", "Jalur 3 - Lampu gantung"],
     "mcb": ["Jalur 1", "Jalur 2", "Jalur 3"], "par": 330,
     "chat": ["Kak, kafe saya mau dibikin estetik ✨ ada lampu hias dan lampu gantung.", "Stop kontak buat charger yang banyak ya, jangan sampai jeglek!"],
     "task": "Pasang 3 jalur: lampu hias dengan saklar ganda, 4 titik stop kontak charger, dan lampu gantung.",
     "learn": "Saklar ganda (satu panel, dua kelompok lampu) dan instalasi beban banyak per jalur.",
     "items": [("s", "s1", 0, 0), ("s", "s2", 0, 0), ("l", "l1", 0, 0, "s1"), ("l", "l2", 0, 0, "s1"), ("l", "l3", 0, 0, "s2"),
               ("o", "o1", 1, 1, 0, "Charger 1"), ("o", "o2", 1, 1, 0, "Charger 2"), ("o", "o3", 1, 1, 0, "Charger 3"), ("o", "o4", 1, 1, 0, "Charger 4"),
               ("s", "s3", 2, 2), ("l", "l4", 2, 2, "s3", "Lampu Gantung 1"), ("l", "l5", 2, 2, "s3", "Lampu Gantung 2")]},
    {"id": 4, "client": "Pak RT", "ava": "👴", "g": True, "fault": [("m0.out", "N")], "rooms": ["Aula", "Ruang Panitia", "Teras"],
     "mcb": ["ELCB > MCB 1", "ELCB > MCB 2"], "par": 420,
     "chat": ["Selamat siang, Pak RT di sini.", "Gedung Serbaguna harus aman: ada ground dan anti petir. Dicek semua jalurnya ya!"],
     "task": "Pasang instalasi lengkap lewat ELCB dengan ground di semua stop kontak, dan cari kabel nyasar dari instalasi lama.",
     "learn": "Sistem grounding, ELCB, dan troubleshooting saat korslet atau ELCB trip.",
     "items": [("s", "s1", 0, 0), ("l", "l1", 0, 0, "s1"), ("l", "l2", 0, 0, "s1"), ("o", "o1", 0, 0), ("o", "o2", 0, 0),
               ("s", "s2", 1, 1), ("l", "l3", 1, 1, "s2"), ("o", "o3", 1, 1), ("s", "s3", 2, 1), ("l", "l4", 2, 1, "s3")]},
    {"id": 5, "client": "Bu Rina", "ava": "👵", "g": True, "fault": [("m1.out", "G")], "rooms": ["Toko Lantai 1", "Gudang & Lantai 2"],
     "mcb": ["ELCB > MCB Toko", "ELCB > MCB Gudang"], "par": 480,
     "chat": ["Dek, ruko saya baru buka 🏪 listriknya harus rapi dan aman ya.", "Etalase butuh lampu terang, kasir butuh stop kontak, gudang juga. Semua harus di-ground!"],
     "task": "Ruko 2 lantai dengan 2 jalur ELCB, lampu satu saklar per area, dan ground di semua stop kontak.",
     "learn": "Merancang instalasi lengkap: pembagian beban, saklar, dan grounding sekaligus.",
     "items": [("s", "s1", 0, 0), ("l", "l1", 0, 0, "s1"), ("l", "l2", 0, 0, "s1"), ("o", "o1", 0, 0), ("o", "o2", 0, 0),
               ("s", "s2", 1, 1), ("l", "l3", 1, 1, "s2"), ("l", "l4", 1, 1, "s2"), ("o", "o3", 1, 1)]},
]

LESSON = {
    0: ["Kabel phase (merah) selalu lewat saklar sebelum ke lampu.", "Netral (biru) kembali ke bus N."],
    1: ["Saklar dipasang seri dengan lampu, lampu-lampu disusun paralel.", "Phase dari MCB ke saklar, lalu ke lampu. Netral langsung ke bus N."],
    2: ["Beban dipisah per MCB supaya satu jalur tidak membuat semua padam.", "MCB memutus arus saat beban berlebih (itulah yang membuat jeglek)."],
    3: ["Satu jalur bisa memegang banyak beban selama totalnya wajar.", "Saklar ganda mengendalikan dua kelompok lampu dari satu panel."],
    4: ["Ground menyalurkan arus bocor ke tanah sehingga tubuh tidak tersetrum.", "ELCB memutus listrik otomatis saat ada arus bocor."],
    5: ["Bagi jalur per area supaya satu gangguan tidak mematikan semuanya.", "Periksa ground dan ELCB di setiap stop kontak sebelum menyalakan."],
}


def get_level(i):
    return next(l for l in LEVELS if l["id"] == i)


def build(L):
    """Hitung posisi terminal, daftar sambungan wajib, dan posisi komponen (koordinat dunia 900x560)."""
    T, req, items = {}, [], []
    H, n = 560, len(L["rooms"])
    bh = (H - 28) / n
    for i in range(len(L["mcb"])):
        T[f"m{i}.out"] = (196, 120 + i * 90, "P")
    T["N"] = (196, 410, "N")
    if L.get("g"):
        T["G"] = (196, 480, "G")
    for r in range(n):
        row = [a for a in L["items"] if a[2] == r]
        sp = 650 / len(row)
        for i, a in enumerate(row):
            t, iid, _, m = a[0], a[1], a[2], a[3]
            sw = a[4] if len(a) > 4 else None
            lab = a[5] if len(a) > 5 else None
            x = 240 + sp * (i + .5) - 48
            y = 14 + r * bh + bh / 2 - 22
            nm = lab or f"{KIND[t]} {iid[1:]}"
            o = {"t": t, "id": iid, "x": x, "y": y, "nm": nm, "m": m, "sw": sw}

            def P(s, dx, dy, k, iid=iid, x=x, y=y):
                T[f"{iid}.{s}"] = (x + dx, y + dy, k)

            if t == "s":
                P("in", 0, 32, "P"); P("out", 96, 32, "P")
                req.append((f"m{m}.out", f"{iid}.in", f"{nm} belum tersambung ke MCB"))
            elif t == "l":
                P("L", 0, 22, "P"); P("N", 0, 44, "N")
                req.append((f"{sw}.out", f"{iid}.L", f"{nm} belum dapat phase dari saklar"))
                req.append((f"{iid}.N", "N", f"{nm} belum tersambung ke netral"))
            else:
                g = L.get("g")
                P("L", 0, 15 if g else 22, "P"); P("N", 0, 32 if g else 44, "N")
                req.append((f"m{m}.out", f"{iid}.L", f"{nm} belum dapat phase dari MCB"))
                req.append((f"{iid}.N", "N", f"{nm} belum tersambung ke netral"))
                if g:
                    P("G", 0, 49, "G")
                    req.append((f"{iid}.G", "G", f"{nm} belum di-ground"))
            items.append(o)
    return {"T": T, "req": req, "items": items, "bh": bh}
