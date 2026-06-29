import streamlit as st
import anthropic
from datetime import date, datetime

# ── Sayfa ayarı ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="LGS Öğrenci Takip",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  [data-testid="stAppViewContainer"] { background: #F8F9FC; }
  [data-testid="stSidebar"] { background: #1E2A4A; }
  [data-testid="stSidebar"] * { color: #fff !important; }
  [data-testid="stSidebar"] .stRadio label { color: rgba(255,255,255,0.85) !important; }
  h1,h2,h3 { color: #1E2A4A; }
  .metric-card {
    background: #fff; border-radius: 14px; padding: 16px 20px;
    border: 1px solid #E4E8F0; text-align: center;
  }
  .metric-val { font-size: 28px; font-weight: 900; }
  .metric-lbl { font-size: 12px; color: #6B7280; margin-top: 2px; }
  .student-card {
    background: #fff; border-radius: 14px; padding: 14px 18px;
    border: 1px solid #E4E8F0; margin-bottom: 10px;
  }
  .warn-card { border: 1.5px solid #EF4444 !important; background: #FFF5F5 !important; }
  .warn-banner {
    background: #EF4444; color: #fff; font-size: 12px; font-weight: 700;
    text-align: center; padding: 4px; border-radius: 8px 8px 0 0;
    margin: -14px -18px 10px;
  }
  .tag-plus  { background:#ECFDF5; color:#10B981; padding:2px 10px; border-radius:20px; font-weight:700; font-size:13px; }
  .tag-minus { background:#FEF2F2; color:#EF4444; padding:2px 10px; border-radius:20px; font-weight:700; font-size:13px; }
  .tag-slash { background:#FFFBEB; color:#F59E0B; padding:2px 10px; border-radius:20px; font-weight:700; font-size:13px; }
  .ai-box {
    background: linear-gradient(135deg,#F0FDF9,#EEF2FF);
    border: 1.5px solid #00C9A7; border-radius: 16px; padding: 20px;
    white-space: pre-wrap; font-size: 14px; line-height: 1.75; color: #1A1F36;
  }
  div[data-testid="stButton"] button {
    border-radius: 10px !important;
  }
</style>
""", unsafe_allow_html=True)

# ── Session state başlat ────────────────────────────────────────────────────────
def init_state():
    if "classes" not in st.session_state:
        st.session_state.classes = {
            "8/A": {
                "students": [
                    {"id": 1, "name": "Ahmet Yılmaz",  "parent": "0532 111 22 33", "target": "Galatasaray Lisesi"},
                    {"id": 2, "name": "Zeynep Kaya",   "parent": "0533 222 33 44", "target": "Kadıköy Anadolu Lisesi"},
                    {"id": 3, "name": "Mehmet Demir",  "parent": "0535 333 44 55", "target": "Fatih Anadolu Lisesi"},
                    {"id": 4, "name": "Elif Şahin",    "parent": "0537 444 55 66", "target": "Kadıköy Anadolu Lisesi"},
                    {"id": 5, "name": "Burak Çelik",   "parent": "0538 555 66 77", "target": "İTÜ Ekrem Elginkan Lisesi"},
                ]
            },
            "8/B": {
                "students": [
                    {"id": 6, "name": "Selin Arslan", "parent": "0539 666 77 88", "target": "Robert College"},
                    {"id": 7, "name": "Emre Koç",     "parent": "0541 777 88 99", "target": "Galatasaray Lisesi"},
                    {"id": 8, "name": "Ayşe Yıldız",  "parent": "0542 888 99 00", "target": "Nişantaşı Lisesi"},
                ]
            },
        }
    if "homeworks" not in st.session_state:
        st.session_state.homeworks = [
            {"id": 1, "class": "8/A", "title": "Üslü Sayılar YN Testi",        "topic": "Üslü Sayılar",    "date": "2026-06-20", "results": {1:"+",2:"+",3:"/",4:"-",5:"+"}},
            {"id": 2, "class": "8/A", "title": "Çarpanlara Ayırma Alıştırması", "topic": "Çarpanlara Ayırma","date": "2026-06-25", "results": {1:"+",2:"/",3:"-",4:"+",5:"/"}},
            {"id": 3, "class": "8/B", "title": "Denklem Sistemleri Testi",      "topic": "Denklem Sistemleri","date": "2026-06-22","results": {6:"+",7:"-",8:"+"}},
        ]
    if "exams" not in st.session_state:
        st.session_state.exams = [
            {"id":1,"class":"8/A","name":"Mayıs Denemesi","date":"2026-05-15","results":{
                1:{"d":28,"y":8,"b":4,"yn":5,"geo":6,"mnt":4},
                2:{"d":35,"y":3,"b":2,"yn":8,"geo":7,"mnt":7},
                3:{"d":20,"y":12,"b":8,"yn":3,"geo":4,"mnt":2},
                4:{"d":30,"y":6,"b":4,"yn":7,"geo":6,"mnt":5},
                5:{"d":22,"y":10,"b":8,"yn":4,"geo":3,"mnt":3},
            }},
            {"id":2,"class":"8/A","name":"Haziran Denemesi","date":"2026-06-15","results":{
                1:{"d":25,"y":10,"b":5,"yn":4,"geo":5,"mnt":3},
                2:{"d":37,"y":2,"b":1,"yn":9,"geo":8,"mnt":8},
                3:{"d":18,"y":15,"b":7,"yn":2,"geo":3,"mnt":2},
                4:{"d":32,"y":5,"b":3,"yn":7,"geo":7,"mnt":6},
                5:{"d":19,"y":12,"b":9,"yn":3,"geo":2,"mnt":2},
            }},
        ]
    if "next_id" not in st.session_state:
        st.session_state.next_id = 100
    if "api_key" not in st.session_state:
        st.session_state.api_key = ""

init_state()

# ── Yardımcı fonksiyonlar ──────────────────────────────────────────────────────
def net(d, y): return round(d - y / 3, 2)

def hw_stats(student_id, cls_name):
    hws = [h for h in st.session_state.homeworks if h["class"] == cls_name and student_id in h["results"]]
    if not hws: return {"total":0,"plus":0,"minus":0,"slash":0,"pct":0}
    plus  = sum(1 for h in hws if h["results"][student_id] == "+")
    minus = sum(1 for h in hws if h["results"][student_id] == "-")
    slash = sum(1 for h in hws if h["results"][student_id] == "/")
    return {"total":len(hws),"plus":plus,"minus":minus,"slash":slash,"pct":round(plus/len(hws)*100)}

def exam_nets(student_id, cls_name):
    results = []
    for e in st.session_state.exams:
        if e["class"] == cls_name and student_id in e["results"]:
            r = e["results"][student_id]
            results.append({"name":e["name"],"date":e["date"],"net":net(r["d"],r["y"]),"yn":r["yn"],"geo":r["geo"],"mnt":r["mnt"],"d":r["d"],"y":r["y"],"b":r["b"]})
    return sorted(results, key=lambda x: x["date"])

def new_id():
    st.session_state.next_id += 1
    return st.session_state.next_id

# ── Sidebar – navigasyon ───────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📚 LGS Takip")
    st.markdown("---")

    # API Key
    api_key = st.text_input("🔑 Anthropic API Key", value=st.session_state.api_key,
                             type="password", help="AI analizi için gerekli")
    if api_key != st.session_state.api_key:
        st.session_state.api_key = api_key

    st.markdown("---")
    page = st.radio("📌 Sayfa", ["🏠 Ana Sayfa", "👥 Öğrenci Yönetimi", "📝 Ödev Takibi", "📊 Deneme Sınavları", "🤖 AI Analiz"])
    st.markdown("---")

    # Sınıf seçimi
    cls_list = list(st.session_state.classes.keys())
    selected_cls = st.selectbox("🏫 Sınıf", cls_list)

    st.markdown("---")
    st.caption("Demo verilerle yüklendi.")

# ══════════════════════════════════════════════════════════════════════════════
# ANA SAYFA
# ══════════════════════════════════════════════════════════════════════════════
if page == "🏠 Ana Sayfa":
    st.markdown("# 🏠 Ana Panel")

    total_students = sum(len(c["students"]) for c in st.session_state.classes.values())
    total_hw = len(st.session_state.homeworks)
    total_exams = len(st.session_state.exams)

    c1, c2, c3 = st.columns(3)
    c1.metric("👥 Toplam Öğrenci", total_students)
    c2.metric("📝 Toplam Ödev", total_hw)
    c3.metric("📊 Toplam Sınav", total_exams)

    st.markdown("---")
    st.markdown("### 🏫 Sınıf Özeti")

    for cname, cdata in st.session_state.classes.items():
        students = cdata["students"]
        if not students:
            continue
        cls_hw = [h for h in st.session_state.homeworks if h["class"] == cname]
        cls_exams = [e for e in st.session_state.exams if e["class"] == cname]

        hw_rates = [hw_stats(s["id"], cname)["pct"] for s in students]
        avg_hw = round(sum(hw_rates) / len(hw_rates)) if hw_rates else 0

        last_exam = cls_exams[-1] if cls_exams else None
        nets = []
        if last_exam:
            for s in students:
                if s["id"] in last_exam["results"]:
                    r = last_exam["results"][s["id"]]
                    nets.append(net(r["d"], r["y"]))
        avg_net = round(sum(nets)/len(nets), 1) if nets else None

        # Risk öğrencileri
        risk = []
        for s in students:
            st_hw = hw_stats(s["id"], cname)
            st_nets = exam_nets(s["id"], cname)
            last_net = st_nets[-1]["net"] if st_nets else None
            if st_hw["pct"] < 50 and last_net is not None and last_net < 20:
                risk.append(s["name"])

        with st.expander(f"**{cname}** — {len(students)} öğrenci", expanded=True):
            col1, col2, col3 = st.columns(3)
            col1.metric("Ödev Ort.", f"%{avg_hw}")
            col2.metric("Son Sınav Net Ort.", avg_net or "—")
            col3.metric("⚠️ Risk", len(risk))
            if risk:
                st.error("Risk grubundaki öğrenciler: " + ", ".join(risk))

# ══════════════════════════════════════════════════════════════════════════════
# ÖĞRENCİ YÖNETİMİ
# ══════════════════════════════════════════════════════════════════════════════
elif page == "👥 Öğrenci Yönetimi":
    st.markdown(f"# 👥 Öğrenci Yönetimi — {selected_cls}")

    students = st.session_state.classes[selected_cls]["students"]

    # Yeni öğrenci ekle
    with st.expander("➕ Yeni Öğrenci Ekle", expanded=False):
        with st.form("add_student_form"):
            col1, col2 = st.columns(2)
            new_name   = col1.text_input("Ad Soyad *")
            new_parent = col2.text_input("Veli Telefonu")
            new_target = st.text_input("Hedef Lise")
            submitted  = st.form_submit_button("✅ Öğrenciyi Kaydet", use_container_width=True)
            if submitted:
                if new_name.strip():
                    st.session_state.classes[selected_cls]["students"].append({
                        "id": new_id(), "name": new_name.strip(),
                        "parent": new_parent.strip(), "target": new_target.strip()
                    })
                    st.success(f"✅ {new_name} eklendi!")
                    st.rerun()
                else:
                    st.error("Ad Soyad zorunludur.")

    st.markdown("---")

    if not students:
        st.info("Bu sınıfta henüz öğrenci yok. Yukarıdan ekleyin.")
    else:
        for s in students:
            stat  = hw_stats(s["id"], selected_cls)
            nets  = exam_nets(s["id"], selected_cls)
            last_net = nets[-1]["net"] if nets else None
            warn = stat["pct"] < 50 and last_net is not None and last_net < 20

            card_style = "warn-card" if warn else ""
            with st.container():
                st.markdown(f'<div class="student-card {card_style}">', unsafe_allow_html=True)
                if warn:
                    st.markdown('<div class="warn-banner">⚠️ DİKKAT: Düşük ödev + düşük net</div>', unsafe_allow_html=True)

                col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 1])
                col1.markdown(f"**{s['name']}**  \n🎯 {s['target'] or '—'}  \n📞 {s['parent'] or '—'}")
                col2.metric("Ödev", f"%{stat['pct']}")
                col3.metric("Son Net", last_net or "—")
                col4.metric("✓", stat["plus"])

                if col5.button("🗑 Sil", key=f"del_{s['id']}"):
                    st.session_state.classes[selected_cls]["students"] = [
                        x for x in students if x["id"] != s["id"]
                    ]
                    st.rerun()

                st.markdown('</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# ÖDEV TAKİBİ
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📝 Ödev Takibi":
    st.markdown(f"# 📝 Ödev Takibi — {selected_cls}")

    students = st.session_state.classes[selected_cls]["students"]

    # Yeni ödev ekle
    with st.expander("➕ Yeni Ödev Ekle"):
        with st.form("add_hw_form"):
            col1, col2 = st.columns(2)
            hw_title = col1.text_input("Ödev Başlığı *")
            hw_topic = col2.text_input("Konu")
            hw_date  = st.date_input("Tarih", value=date.today())
            if st.form_submit_button("✅ Ödevi Ekle", use_container_width=True):
                if hw_title.strip():
                    st.session_state.homeworks.append({
                        "id": new_id(), "class": selected_cls,
                        "title": hw_title.strip(), "topic": hw_topic.strip(),
                        "date": str(hw_date), "results": {}
                    })
                    st.success("✅ Ödev eklendi!")
                    st.rerun()
                else:
                    st.error("Başlık zorunludur.")

    st.markdown("---")

    cls_hw = [h for h in st.session_state.homeworks if h["class"] == selected_cls]
    if not cls_hw:
        st.info("Bu sınıf için henüz ödev eklenmemiş.")
    elif not students:
        st.warning("Önce öğrenci ekleyin.")
    else:
        for hw in reversed(cls_hw):
            done = sum(1 for s in students if hw["results"].get(s["id"]) == "+")
            with st.expander(f"📋 {hw['title']}  |  {hw['topic']}  |  {hw['date']}  |  ✓ {done}/{len(students)}"):
                cols = st.columns([3, 1, 1, 1])
                cols[0].markdown("**Öğrenci**")
                cols[1].markdown('<span class="tag-plus">+</span>', unsafe_allow_html=True)
                cols[2].markdown('<span class="tag-minus">−</span>', unsafe_allow_html=True)
                cols[3].markdown('<span class="tag-slash">∅</span>', unsafe_allow_html=True)

                changed = False
                for s in students:
                    cur = hw["results"].get(s["id"], "")
                    c0, c1, c2, c3 = st.columns([3, 1, 1, 1])
                    c0.write(s["name"])

                    if c1.button("✓", key=f"p_{hw['id']}_{s['id']}", help="Tamamladı",
                                  type="primary" if cur == "+" else "secondary"):
                        hw["results"][s["id"]] = "+" if cur != "+" else ""
                        changed = True
                    if c2.button("✗", key=f"m_{hw['id']}_{s['id']}", help="Yapmadı",
                                  type="primary" if cur == "-" else "secondary"):
                        hw["results"][s["id"]] = "-" if cur != "-" else ""
                        changed = True
                    if c3.button("∅", key=f"s_{hw['id']}_{s['id']}", help="Eksik",
                                  type="primary" if cur == "/" else "secondary"):
                        hw["results"][s["id"]] = "/" if cur != "/" else ""
                        changed = True

                if changed:
                    st.rerun()

                # Silme
                if st.button("🗑 Bu ödevi sil", key=f"del_hw_{hw['id']}"):
                    st.session_state.homeworks = [x for x in st.session_state.homeworks if x["id"] != hw["id"]]
                    st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# DENEME SINAVLARI
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Deneme Sınavları":
    st.markdown(f"# 📊 Deneme Sınavları — {selected_cls}")

    students = st.session_state.classes[selected_cls]["students"]

    with st.expander("➕ Yeni Sınav Ekle"):
        with st.form("add_exam_form"):
            col1, col2 = st.columns(2)
            exam_name = col1.text_input("Sınav Adı *")
            exam_date = col2.date_input("Tarih", value=date.today())
            st.markdown("**Öğrenci Sonuçları** — Doğru / Yanlış / Boş / Yeni Nesil / Geometri / Mantık")

            exam_inputs = {}
            for s in students:
                st.markdown(f"**{s['name']}**")
                c1, c2, c3, c4, c5, c6 = st.columns(6)
                exam_inputs[s["id"]] = {
                    "d": c1.number_input("D", 0, 40, 0, key=f"nd_{s['id']}"),
                    "y": c2.number_input("Y", 0, 40, 0, key=f"ny_{s['id']}"),
                    "b": c3.number_input("B", 0, 40, 0, key=f"nb_{s['id']}"),
                    "yn": c4.number_input("YN", 0, 10, 0, key=f"nyn_{s['id']}"),
                    "geo": c5.number_input("Geo", 0, 10, 0, key=f"ngeo_{s['id']}"),
                    "mnt": c6.number_input("Mnt", 0, 10, 0, key=f"nmnt_{s['id']}"),
                }

            if st.form_submit_button("✅ Sınavı Kaydet", use_container_width=True):
                if exam_name.strip():
                    st.session_state.exams.append({
                        "id": new_id(), "class": selected_cls,
                        "name": exam_name.strip(), "date": str(exam_date),
                        "results": exam_inputs
                    })
                    st.success("✅ Sınav kaydedildi!")
                    st.rerun()
                else:
                    st.error("Sınav adı zorunludur.")

    st.markdown("---")

    cls_exams = [e for e in st.session_state.exams if e["class"] == selected_cls]
    if not cls_exams:
        st.info("Bu sınıf için henüz sınav eklenmemiş.")
    else:
        for exam in reversed(cls_exams):
            with st.expander(f"📊 {exam['name']}  |  {exam['date']}"):
                rows = []
                for s in students:
                    if s["id"] in exam["results"]:
                        r = exam["results"][s["id"]]
                        rows.append({
                            "Öğrenci": s["name"],
                            "Doğru": r["d"], "Yanlış": r["y"], "Boş": r["b"],
                            "Net": net(r["d"], r["y"]),
                            "Yeni Nesil": r["yn"], "Geometri": r["geo"], "Mantık": r["mnt"]
                        })
                if rows:
                    import pandas as pd
                    df = pd.DataFrame(rows).set_index("Öğrenci")
                    st.dataframe(df, use_container_width=True)

                    # Trend chart
                    nets_by_student = {}
                    for s in students:
                        ns = exam_nets(s["id"], selected_cls)
                        if ns:
                            nets_by_student[s["name"]] = {n["name"]: n["net"] for n in ns}
                    if nets_by_student:
                        import pandas as pd
                        chart_df = pd.DataFrame(nets_by_student).T
                        st.line_chart(chart_df.T)

                if st.button("🗑 Bu sınavı sil", key=f"del_exam_{exam['id']}"):
                    st.session_state.exams = [x for x in st.session_state.exams if x["id"] != exam["id"]]
                    st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# AI ANALİZ
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🤖 AI Analiz":
    st.markdown(f"# 🤖 AI Analiz — {selected_cls}")

    if not st.session_state.api_key:
        st.warning("⬅️ Sol menüden Anthropic API key'inizi girin.")
        st.stop()

    students = st.session_state.classes[selected_cls]["students"]
    if not students:
        st.info("Bu sınıfta öğrenci yok.")
        st.stop()

    student_names = [s["name"] for s in students]
    selected_name = st.selectbox("Öğrenci seç", student_names)
    selected_s = next(s for s in students if s["name"] == selected_name)

    stat  = hw_stats(selected_s["id"], selected_cls)
    nets  = exam_nets(selected_s["id"], selected_cls)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Ödev Tamamlama", f"%{stat['pct']}")
    col2.metric("Yaptı ✓", stat["plus"])
    col3.metric("Yapmadı ✗", stat["minus"])
    col4.metric("Eksik ∅", stat["slash"])

    if nets:
        import pandas as pd
        chart_data = pd.DataFrame(nets).set_index("name")["net"]
        st.line_chart(chart_data)
        st.dataframe(
            pd.DataFrame(nets)[["name","date","net","yn","geo","mnt"]].rename(
                columns={"name":"Sınav","date":"Tarih","net":"Net","yn":"Yeni Nesil","geo":"Geometri","mnt":"Mantık"}
            ).set_index("Sınav"),
            use_container_width=True
        )

    st.markdown("---")

    # Sınıf geneli uyarı taraması
    st.markdown("### 🔔 Sınıf Risk Taraması")
    risk_students = []
    for s in students:
        s_stat = hw_stats(s["id"], selected_cls)
        s_nets = exam_nets(s["id"], selected_cls)
        last_net = s_nets[-1]["net"] if s_nets else None
        if s_stat["pct"] < 50 and last_net is not None and last_net < 20:
            risk_students.append(f"**{s['name']}** — Ödev: %{s_stat['pct']}, Son Net: {last_net}")
    if risk_students:
        st.error("⚠️ Risk grubundaki öğrenciler:\n" + "\n".join(risk_students))
    else:
        st.success("✅ Bu sınıfta risk grubunda öğrenci yok.")

    st.markdown("---")
    st.markdown(f"### 🤖 {selected_name} için AI Analizi")

    if st.button("✨ Analizi Başlat", type="primary", use_container_width=True):
        exam_summary = "\n".join([
            f"• {n['name']} ({n['date']}): Net {n['net']} | YN:{n['yn']} Geo:{n['geo']} Mnt:{n['mnt']}"
            for n in nets
        ]) or "Henüz sınav sonucu yok."

        prompt = f"""Sen deneyimli bir LGS matematik rehber öğretmenisin. Aşağıdaki verilerle öğrenciye özel analiz yap.

ÖĞRENCİ: {selected_s['name']}
HEDEF LİSE: {selected_s['target'] or 'Belirtilmemiş'}

ÖDEV PERFORMANSI:
- Toplam ödev: {stat['total']}
- Tamamlandı (+): {stat['plus']} | Yapılmadı (-): {stat['minus']} | Eksik (∅): {stat['slash']}
- Tamamlama oranı: %{stat['pct']}

DENEME SONUÇLARI (Net/40):
{exam_summary}

Lütfen şu formatta analiz yap:
1. 💡 GENEL DURUM (2-3 cümle)
2. ✅ GÜÇLÜ YÖNLER (madde madde)
3. ⚠️ GELİŞTİRİLMESİ GEREKEN ALANLAR (madde madde, somut olarak)
4. 📅 ÖNÜMÜZDEKİ 2 HAFTA ÇALIŞMA PLANI
5. 🔔 ÖĞRETMEN UYARISI (varsa)

Kısa, net, öğrenci ve veli dostu bir dil kullan. Türkçe yaz."""

        try:
            client = anthropic.Anthropic(api_key=st.session_state.api_key)
            with st.spinner("Analiz yapılıyor..."):
                response = client.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=1000,
                    messages=[{"role": "user", "content": prompt}]
                )
            result = response.content[0].text
            st.markdown(f'<div class="ai-box">{result}</div>', unsafe_allow_html=True)
        except Exception as e:
            st.error(f"API hatası: {e}")
