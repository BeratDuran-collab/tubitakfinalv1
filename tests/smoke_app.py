"""Streamlit/Plotly yokken app.py'yi uçtan uca çalıştıran duman testi (MagicMock tabanlı)."""
import sys, types, importlib
from unittest.mock import MagicMock
sys.path.insert(0, "."); 
class SS(dict):
    __getattr__ = dict.get
    def __setattr__(s, k, v): s[k] = v
    def __delattr__(s, k): s.pop(k, None)
st = MagicMock(name="streamlit")
st.session_state = SS(auth_user={"uid": "u1", "email": "a@b.co", "name": ""}, auth_token="tok", auth_expires_at=9e12,
                      subject_records=[])
st.secrets = {}
st.query_params = {}
st.cache_data = lambda *a, **k: (lambda f: f) if not (a and callable(a[0])) else a[0]
st.cache_resource = st.cache_data
st.button = lambda *a, **k: False
st.form_submit_button = lambda *a, **k: False
st.checkbox = lambda *a, **k: False
st.columns = lambda spec, **k: [MagicMock() for _ in (range(spec) if isinstance(spec, int) else spec)]
class Rerun(Exception): pass
def rerun(): raise Rerun()
st.rerun = rerun
comp = types.ModuleType("streamlit.components"); v1 = types.ModuleType("streamlit.components.v1")
v1.declare_component = lambda *a, **k: (lambda **kw: SS.__new__(SS) if False else None)
v1.html = MagicMock()
sys.modules["pandas"] = __import__("pandas")
sys.modules.update({"streamlit": st, "streamlit.components": comp, "streamlit.components.v1": v1})
st.components = comp; comp.v1 = v1
go = MagicMock(); plotly = types.ModuleType("plotly"); plotly.graph_objects = go
sys.modules.update({"plotly": plotly, "plotly.graph_objects": go})

def run_app():
    sys.modules.pop("app", None)
    try:
        importlib.import_module("app")
        return "ok"
    except Rerun:
        return "rerun"

print("1. ilk çalıştırma:", run_app())
cfg = st.session_state.cfg
import zeta_assistant as z
def cmd(text):
    z.run_command([text], heard=text); 
    r = run_app()
    while r == "rerun": r = run_app()
    return r
print("2. test aç:", cmd("mevcut test sinyali modunu aktifleştir"), cfg["test_mode"], "|", st.session_state.zeta_last_reply)
print("   buffer:", len(st.session_state.stream_buffer))
print("3. öneri:", cmd("bana tavsiye ver"), "|", st.session_state.zeta_last_reply[:90])
print("4. ad:", cmd("grubun adını Ali yap"), cfg["record_name"])
print("5. bitir:", cmd("ölçümü bitir ve sonraki veriye geç"), "|", st.session_state.zeta_last_reply, "| kayıt:", st.session_state.subject_records and st.session_state.subject_records[-1]["Grup Adı"])
print("6. test kapat:", cmd("mevcut test sinyali modunu kapat"), cfg["test_mode"])
for t, pg in [("raporlara git","Geçmiş / Raporlar"),("frekans rehberini aç","Frekans Rehberi"),("bilimsel notları göster","Proje & Bilimsel Notlar"),("donanım sayfasına geç","Donanım & Ön İşleme"),("dosyadan analiz sayfasını aç","Dosyadan EKG Analizi"),("ana sayfaya dön","Analiz")]:
    print("7.", t, cmd(t), cfg["page"] == pg)
print("8. kayıtları sil:", cmd("tüm kayıtları sil"), st.session_state.get("zeta_confirm"), "->", cmd("evet"), st.session_state.subject_records)
print("9. anlamsız:", cmd("blah"), "|", st.session_state.zeta_last_reply)
print("10. jüri:", cmd("bana siteyi ve kendini anlatır mısın"), len(st.session_state.zeta_last_reply))
for t,k in [("proje katılımcıları hakkında bilgi ver","Berat"),("günlük yaşam önerilerini söyle","Günlük"),("nefes önerisini söyle","Nefes"),("BPM'imi söyle","B P M"),("RMSSD'mi söyle","R M S S D"),("frekans gerekçesini söyle","gerekçem")]:
    cmd("test sinyalini aç"); cmd(t); print("12.", t, "->", k in st.session_state.zeta_last_reply, "|", st.session_state.zeta_last_reply[:70])
print("13. anthem:", cmd("Tony Stark bunu bir mağarada yapabildi"), st.session_state.zeta_say["kind"],
      len(st.session_state.zeta_say["payload"]["audio"]) > 100000 if st.session_state.zeta_say.get("payload") else "payload beklemede")
print("11. çal:", cmd("test sinyalini aç"), cmd("önerilen frekansı çal"), st.session_state.zeta_say["tone"])

import database
bad = [k for r in st.session_state.subject_records for k in database._json_safe(r) if any(c in k for c in './$#[]')]
rec = {"Grup Adı": "Ali", "SDNN (ms)": 1.0, "Önerilen Frekans (Hz)": 432}
assert all(not any(c in k for c in './$#[]') for k in rec), "yasak anahtar"
from record_manager import complete_measurement
import ecg_processing, test_signal
m = ecg_processing.analyze_ecg_signal(test_signal.generate("Dengeli", 100.0), 100.0)
st.session_state.subject_records = []
r = complete_measurement("Ali", m, "Dinlenme (Baseline)")
assert all(not any(c in k for c in './$#[]') for k in r), [k for k in r if any(c in k for c in './$#[]')]
print("kayıt anahtarları Firebase uyumlu: OK")
