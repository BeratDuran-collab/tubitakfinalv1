import sys; sys.path.insert(0, ".")
from zeta_nlu import parse

CASES = [
 # test sinyali: tüm fiiller
 ("mevcut test sinyali modunu aç", "test_on"),
 ("mevcut test sinyali modunu aktifleştir", "test_on"),
 ("mevcut test sinyali modunu başlat", "test_on"),
 ("mevcut test sinyali modunu etkinleştir", "test_on"),
 ("Zeta test sinyalini çalıştır", "test_on"),
 ("test modunu devreye al", "test_on"),
 ("mevcut test sinyali modunu kapat", "test_off"),
 ("mevcut test sinyali modunu devre dışı bırak", "test_off"),
 ("test sinyalini durdur", "test_off"),
 ("testi bitir", "test_off"),
 ("test modunu pasif yap", "test_off"),
 ("test sinyalini kapatır mısın", "test_off"),
 ("mevcut test sinyali modunu aktifleştirsene", "test_on"),
 # canlı akış
 ("canlı akışı otomatik yenile", "sync_on"),
 ("otomatik yenilemeyi kapat", "sync_off"),
 ("canlı akışı durdur", "sync_off"),
 ("yumuşatmayı aç", "smooth_on"),
 ("hafif yumuşatmayı kapat", "smooth_off"),
 ("veriyi şimdi çek", "fetch_now"),
 ("sensörden veri al", "fetch_now"),
 # sayfalar
 ("geçmiş raporları aç", "navigate"),
 ("raporlara git", "navigate"),
 ("frekans rehberini aç", "navigate"),
 ("donanım sayfasına geç", "navigate"),
 ("dosyadan analiz sayfasını aç", "navigate"),
 ("bilimsel notları göster", "navigate"),
 ("ana sayfaya dön", "navigate"),
 # veri
 ("veriyi analiz et", "analyze"),
 ("EKG'yi analiz et", "analyze"),
 ("ölçümü bitir ve sonraki veriye geç", "finish"),
 ("kaydı tamamla", "finish"),
 ("tüm kayıtları sil", "reset_records"),
 ("oturumu kapat", "logout"),
 # bilgi
 ("bana siteyi ve kendini anlatır mısın", "explain_both"),
 ("jüri karşısında kendini ve siteyi tanıt", "explain_both"),
 ("kendini anlat", "explain_self"),
 ("sen kimsin", "explain_self"),
 ("siteyi anlat", "explain_site"),
 ("sitenin amacı ne", "explain_purpose"),
 ("site nasıl yürütülüyor", "explain_run"),
 ("veri tabanından siteye aktarılan şeyi anlat", "explain_pipeline"),
 ("frekanslar hakkında bilgi ver", "explain_frequencies"),
 ("hangi frekans hangi duygulara etki ediyor", "explain_frequencies"),
 ("432 hertz ne işe yarar", "explain_frequencies"),
 # öneri
 ("bana bir frekans öner", "recommend"),
 ("şu anki durumum nasıl", "recommend"),
 ("bana tavsiye ver", "recommend"),
 ("önerilen frekansı çal", "play_tone"),
 ("proje katılımcıları hakkında bilgi ver", "explain_team"),
 ("projeyi yapanlar hakkında bilgi ver", "explain_team"),
 ("görevlendirmeleri söyle", "explain_team"),
 ("danışman öğretmen kim", "explain_team"),
 ("Berat Duran ne yaptı", "explain_team"),
 ("kim yaptı bu projeyi", "explain_team"),
 ("günlük yaşam önerilerini söyle", "recommend"),
 ("nefes önerisini söyle", "recommend"),
 ("frekans gerekçesini söyle", "recommend"),
 ("duygu durumumu söyle", "recommend"),
 ("hangi frekansı öneriyorsun", "recommend"),
 ("tümünü söyle", "recommend"),
 ("BPM'imi söyle", "metric"),
 ("SDNN değerim ne", "metric"),
 ("RMSSD'mi söyle", "metric"),
 ("Tony Stark bunu bir mağarada yapabildi", "play_anthem"),
 ("tonsel bunu yapabildi", "play_anthem"),
 # yardım
 ("neler yapabilirsin", "help"),
 ("tekrar et", "repeat"),
 ("bugün hava nasıl", "unknown"),
 ("blah blah", "unknown"),
]
bad = 0
for text, exp in CASES:
    got = parse(text).name
    flag = "OK " if got == exp else "FAIL"
    if got != exp: bad += 1
    print(f"{flag} {text!r:62} -> {got}  (beklenen {exp})")
n = parse("grubun adını Ali yap"); print(n)
assert n.name == "set_name" and n.params["value"] == "Ali", n
n = parse("adını Ayşe Yılmaz olarak değiştir"); print(n)
assert n.name == "set_name" and n.params["value"] == "Ayşe Yılmaz", n
n = parse("veri yolunu grup2 yap"); print(n); assert n.name == "set_path" and n.params["value"] == "grup2"
n = parse("yenileme aralığını 5 saniye yap"); print(n); assert n.name == "set_poll" and n.params["value"] == 5
n = parse("örnekleme frekansını 250 yap"); print(n); assert n.name == "set_fs" and n.params["value"] == 250
n = parse("deney aşamasını sakin doğa yap"); print(n); assert n.name == "set_stimulus"
assert parse("günlük yaşam önerilerini söyle").params["part"] == "daily"
assert parse("nefes önerisini söyle").params["part"] == "breath"
assert parse("frekans gerekçesini söyle").params["part"] == "reason"
assert parse("duygu durumumu söyle").params["part"] == "mood"
assert parse("hangi frekansı öneriyorsun").params["part"] == "freq"
assert parse("tümünü söyle").params["part"] == "all"
assert parse("bana öneri ver").params["part"] == "brief"
assert parse("SDNN'imi söyle").params["which"] == "sdnn" and parse("RMSSD'ini söyle").params["which"] == "rmssd"
assert parse("evet", awaiting_confirm=True).name == "confirm_yes"
assert parse("vazgeç", awaiting_confirm=True).name == "confirm_no"
print("hatalı:", bad)
sys.exit(1 if bad else 0)
