# Spektral Nabız — TÜBİTAK 2204-A (Streamlit)

ESP32 + EKG + OLED → Firebase → Streamlit sitesi → BPM/HRV analizi → frekans ve günlük yaşam önerisi. Sesli asistan: **Zeta**.

## Dosyalar
| Dosya | Görev |
|---|---|
| `app.py` | Giriş noktası: doğrulama, Zeta, gezinme |
| `layout.py`, `sections/` | Banner, sol panel, altbilgi; Analiz / Raporlar / bilgi sayfaları |
| `team.py` | Ekip, görev tanımları, Atatürk sözü |
| `zeta_nlu.py` | Zeta'nın komut anlama motoru (fiil × nesne çözümleme, yazım hatası toleransı) |
| `zeta_assistant.py` | Komut yürütme, onay akışı, sesli yanıt (ElevenLabs → tarayıcı sesi yedeği), isteğe bağlı LLM yedeği |
| `zeta_component/index.html` | Mikrofon, alkış algılama, sürekli dinleme, animasyonlu panel |
| `zeta_player/index.html` | Rerun sırasında kesilmeyen kalıcı Zeta ses oynatıcısı |
| `sections/admin.py` | Yalnızca allowlist'teki geliştiricilere açık panel |
| `recommendations.py` | EKG sonucundan durum, frekans ve günlük yaşam önerisi |
| `content.py` | Bilimsel metinler, frekans rehberi, Zeta sunum metinleri |
| `ecg_processing.py` | Taban çizgisi giderme, R tepesi, BPM/SDNN/RMSSD |
| `auth.py`, `mailer.py` | Firebase girişi, e-posta doğrulama, Google OAuth, Gmail SMTP |
| `record_manager.py`, `database.py`, `ui_state.py` | Kayıtlar, Firebase, kalıcı arayüz ayarları |
| `tests/` | `bash tests/run_all.sh` |

## Kurulum
Python 3.10 veya üzeri gerekir. Gizli ayarlar önce Streamlit Secrets içinden, yoksa aynı isimli ortam değişkenlerinden okunur.
1. `pip install -r requirements.txt`
2. `.streamlit/secrets.toml.example` → Streamlit Cloud *Settings → Secrets* alanına gerçek değerlerle yapıştırın.
3. Firebase Authentication: **E-posta/Şifre** ve **Google** sağlayıcılarını açın; *Authorized domains* listesine `uygulamaniz.streamlit.app` ekleyin.
4. Dağıtımdan sonra uygulamayı **Reboot** edin.

## Google girişi
Google'a yönlendirme sonrası Streamlit oturumu değişse bile doğrulanabilmesi için `state` ve PKCE doğrulayıcısı imzalı ve durumsuz üretilir. Google giriş düğmesinde güncel çok renkli Google simgesi bulunur. Secrets'te şu üç değer zorunludur: `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REDIRECT_URI` (eski adlarla `GOOGLE_WEB_CLIENT_ID`, `GOOGLE_WEB_CLIENT_SECRET` ve `GOOGLE_CALLBACK_URL` da okunur).

- Firebase Console → Authentication → Sign-in method → Google açık olmalı.
- Google Cloud Console'da **Web application** OAuth istemcisini kullanın. Client ID ve Client Secret, Firebase Authentication içindeki Google sağlayıcısında gösterilen Web client ile aynı olmalı.
- `GOOGLE_REDIRECT_URI`, Google Cloud → Authorized redirect URIs alanındaki adresle karakter karakter aynı olmalı. `https`, alan adı, yol ve sondaki `/` farkı önemlidir.
- Firebase Authentication → Authorized domains içine `uygulamaniz.streamlit.app` alan adını ekleyin.
- `redirect_uri_mismatch`: yönlendirme adresleri farklı. `invalid_client`: Web Client ID/Secret yanlış. `INVALID_IDP_RESPONSE` veya `OPERATION_NOT_ALLOWED`: Firebase Google sağlayıcısı kapalı ya da başka OAuth istemcisiyle eşleşmiş.
- Google girişindeki hata mesajı artık OAuth/Firebase kaynaklı hata kodunu gösterir; gizli anahtarlar hata metnine eklenmez.

## Üç geliştirici için Admin girişi
1. Üç geliştirici için Firebase Authentication'da ayrı hesap oluşturun ve e-posta adreslerini doğrulayın. Normal e-posta/şifre hesabı oluşturabilir veya Google ile giriş yapabilirsiniz.
2. Streamlit Cloud → Settings → Secrets bölümündeki `ADMIN_EMAILS` listesine bu üç hesabın e-posta adresini ekleyin.
3. Uygulamada **Admin olarak giriş yap** sekmesini kullanın. E-posta/şifre girişi Firebase Authentication ile doğrulanır. Şifre, her geliştiricinin kendi Firebase hesabı şifresidir; uygulama parolayı saklamaz ve ayrıca ortak bir admin şifresi yoktur. Google hesabı kullanan geliştirici, Google düğmesiyle girerse allowlist sayesinde admin rolünü alır.
4. Admin hesabı sol menüde **Geliştirici Paneli** sayfasını görür. Sayfa ayrıca sunucu tarafında rol kontrolü yapar. Secrets içindeki admin e-posta listesinden çıkarılan hesap, sonraki uygulama çalıştırmasında admin yetkisini kaybeder.

`ADMIN_EMAILS` örneği:
```toml
ADMIN_EMAILS = [
  "berat@example.com",
  "cagdas@example.com",
  "ecrin@example.com",
]
```

## E-posta doğrulama ve Gmail
- **Gmail yapılandırılmışsa** (`SMTP_USER`, `SMTP_APP_PASSWORD`): hesap açılınca adrese **kendi Gmail hesabınızdan** (gönderen: *Spektral Nabız <hesabınız@gmail.com>*) 6 haneli doğrulama kodu gider; kod siteye girilir. Doğrulama sunucu sırrıyla imzalanarak kaydedilir, istemci sahte üretemez. Doğrulanmadan siteye girilemez.
- **Gmail yapılandırılmamışsa** Firebase bağlantısı kullanılır (gönderen `noreply@…firebaseapp.com` olur; bu adres Firebase'in kendi kısıtıdır, kodla değiştirilemez).
- Doğrulanmış ilk girişte Gmail'den marka uyumlu *hoş geldiniz* e-postası gider.
- **Şifre sıfırlama** e-postası yalnızca Firebase'in kendi bağlantısıyla çalışabildiği için Firebase'den gelir. Gönderen adını/konu/metni Firebase Console > Authentication > Templates > *Password reset* bölümünden (kalem simgesi) Türkçe ve resmi hâle getirin.
- Realtime Database kurallarında kullanıcı geçmişi/profili yalnızca kendi UID'sinden okunup yazılmalıdır. Eski ortak `/gruplar/{group_id}` ESP32 yolu uygulama tarafında yalnızca admin oturumlarına açıldı; Firebase Rules tarafında da yalnızca üç geliştirici UID'sini okuyacak şekilde izin verilmelidir. ESP32 yazma izinlerini herkese açmayın. Tam kural örneği ve cihaz yolu notları için `SECURITY_AUDIT.md` dosyasına bakın.
- Kullanıcının **profil fotoğrafı** Google ile girişte otomatik gelir. E-posta/şifre ile girenlerde Google fotoğrafı alınamaz; baş harfli metalik daire gösterilir.

## Bulut kaydı hatası (düzeltildi)
Kayıt anahtarlarından biri `/` içeriyordu (Firebase anahtarlarında `. $ # [ ] /` yasak), bu yüzden Firebase kaydı reddediyordu. Anahtar `Grup Adı` oldu ve kayıtlar yazılmadan önce yasak karakterlerden arındırılıyor. Başka bir sorun olursa ekranda artık Firebase'in gerçek hata gövdesi görünür (ör. kural reddi).

## Tema ayarı
`.streamlit/config.toml` dosyasının, `streamlit run` komutunun çalıştığı **depo kökünde** durması gerekir. Zip'teki `spektral_nabiz_final/` klasörünü olduğu gibi yüklerseniz dosyalar bir alt klasörde kalır; içindekileri depo köküne taşıyın. Gümüş renkler yine de CSS ile zorlanır.

## Zeta
- Mikrofonu etkinleştir → **iki alkış** → Zeta kapatana kadar **sürekli dinler**; komuttan sonra veya anlayamazsa alkışa dönmez. "Mikrofonu kapat" (düğme ya da sesle) → yeniden açınca iki alkış beklenir. "Alkışsız başlat" düğmesi alkış beklemeden dinletir.
- Komutlardan sonra *"Komut algılandı. …yapıyorum"*; anlaşılmazsa *"Komutu algılayamadım, lütfen tekrar söyleyiniz."*
- Konuşma tanıma, `network` hatasında otomatik yeniden denenir. Zeta kendi yanıtını çalarken mikrofonu geçici olarak duraklatır; yanıt tamamlanınca yeniden dinlemeye geçer. Chrome/Edge'in Web Speech servisi internet bağlantısı gerektirir. Mikrofon izni HTTPS üzerinden verilmiş olmalı.
- Ekip: *proje katılımcıları hakkında bilgi ver*, *projeyi yapanlar*, *görevlendirmeleri söyle*, *Berat Duran kimdir* (sitenin altında da yazar).
- Öneriler parça parça: *günlük yaşam önerilerini söyle*, *nefes önerisini söyle*, *frekans gerekçesini söyle*, *duygu durumumu söyle*, *BPM'imi / SDNN'imi / RMSSD'imi söyle*, *tümünü söyle*. *Bana öneri ver* yalnızca kısa özet verir.
- *Tony Stark bunu bir mağarada yapabildi* → Zeta konuşmadan `assets/audio/tony_stark.mp3` dosyasını çalar. Ses, sayfa yenilemelerinde iframe'i yeniden oluşturulmayan kalıcı bir bileşende oynatılır. Dosyayı değiştirmek için aynı adla üzerine yazın. (Kamuya açık yayında kullanım hakkını kontrol edin.)
- Örnek komutlar: *test sinyali modunu aç/aktifleştir/başlat/kapat/durdur*, *canlı akışı otomatik yenile*, *veriyi şimdi çek*, *raporlara git*, *grubun adını Ali yap*, *ölçümü bitir ve sonraki veriye geç*, *bana öneri ver*, *önerilen frekansı çal*, *kendini anlat*, *siteyi anlat*, *bana siteyi ve kendini anlatır mısın*, *veri tabanından siteye aktarılan şeyi anlat*, *hangi frekans hangi duyguya etki ediyor*, *kayıtları sil* (onay ister).
- Ses duyulmuyorsa: Zeta panelinin altındaki **"Zeta · yazıyla komut ve ses tanılama"** bölümünde API anahtarı/Voice ID varlığı ve hata nedeni görünür. `ELEVENLABS_API_KEY` ve `ELEVENLABS_VOICE_ID` (alternatif yazımlar: `ELEVEN_LABS_API_KEY`, `ELEVEN_LABS_VOICE_ID`) değerlerini Streamlit Secrets'te tanımlayın ve uygulamayı Reboot edin. Voice ID'nin aynı ElevenLabs hesabına ait ve API ile kullanılabilir olduğundan emin olun. `401` anahtar/izin, `404` Voice ID, `402` plan/erişim, `429` kota/servis yanıtıdır. ElevenLabs başarısızsa tarayıcının Türkçe sesi yedek olarak denenir.
- `ANTHROPIC_API_KEY` tanımlarsanız kural tabanlı motorun anlamadığı cümleler güvenli bir niyet listesine eşlenir (isteğe bağlı, gerçek anahtarla ayrıca denenmelidir).

## Güvenlik
- CORS ve XSRF koruması açık, statik dosya sunumu kapalı, kullanıcıya teknik traceback gösterimi kapalıdır. Dinamik HTML alanları kaçışlanır; gizli değerler arayüzde gösterilmez.
- Kullanıcı kayıtları `/users/{uid}/subject_records` ve profiller `/users/{uid}/profile` yolunda tutulur. Normal kullanıcı yalnızca kendi UID yolunu okur. ESP32 hâlâ eski `/gruplar/{group_id}` yoluna yazıyorsa bu canlı akış admin hesabında çalışır; normal kullanıcıların canlı veriyi görmesi için ESP32 tarafı da kullanıcı/cihaz UID’sine özel `/users/{uid}/groups/{group_id}` yoluna ve kimlik doğrulamasına geçirilmelidir. ESP32 kaynak kodu bu ZIP içinde olmadığı için donanım tarafındaki geçiş burada yapılamadı.
- Genel kullanım için ziyaretçi/istek kotası veya rate limit eklenmedi. Kimlik doğrulama kodunun hatalı deneme koruması yalnızca hesabı korumak içindir.
- Güvenlik yapılandırması, Firebase Rules örneği ve yapılması gereken depo taramaları `SECURITY_AUDIT.md` içinde. ZIP paketinde `.git` klasörü olmadığı için eski Git commit geçmişi bu teslimatta taranamadı.

## Önemli
- Zeta'nın kural tabanlı motoru ve öneri etiketleri araştırma prototipidir; tıbbi tanı değildir. Frekans eşleşmeleri deneysel hipotezdir (bkz. *Proje & Bilimsel Notlar*).
- Kaynakçayı jüriden önce orijinallerinden doğrulayın.
- Logo: yeni logoyu `assets/logo.png` ve `zeta_component/logo.png` üzerine kopyalayın.
