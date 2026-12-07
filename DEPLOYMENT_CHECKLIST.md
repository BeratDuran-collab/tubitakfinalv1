# Dağıtım kontrol listesi

1. ZIP içindeki `spektral_nabiz_final/` klasörünün **içeriğini** GitHub deposunun köküne yükleyin (`app.py`, `assets/`, `zeta_component/`, `zeta_player/`, `sections/` aynı kökte). Klasörü tek parça alt klasör olarak bırakmayın.
2. Streamlit Cloud → Settings → Secrets: `.streamlit/secrets.toml.example` içeriğini gerçek değerlerle doldurun. Gerçek `secrets.toml` dosyasını GitHub'a yüklemeyin.
3. `ADMIN_EMAILS` listesine üç geliştiricinin Firebase Authentication'da kayıtlı ve doğrulanmış e-posta adreslerini ekleyin. E-posta/şifre admin girişi Firebase şifresini kullanır; ortak admin parolası kodda tutulmaz.
4. Firebase Authentication'da E-posta/Şifre ve Google sağlayıcılarını etkinleştirin; Authorized domains listesine uygulamanın `*.streamlit.app` alan adını ekleyin.
5. Google Cloud OAuth Web Client ID/Secret, Firebase Google sağlayıcısındaki Web Client ile aynı olmalı. `GOOGLE_REDIRECT_URI`, Google Cloud Authorized redirect URI ile birebir aynı olmalı.
6. Firebase Realtime Database Rules için `SECURITY_AUDIT.md` dosyasını izleyin. `users/{uid}` yalnızca aynı UID'ye açık olsun. Eski `/gruplar/{group_id}` yoluna erişimi yalnızca üç geliştirici UID'siyle sınırlayın. ESP32 yazma iznini mevcut cihaz kimlik doğrulama yöntemine göre ayrıca tanımlayın.
7. ElevenLabs için `ELEVENLABS_API_KEY` ve `ELEVENLABS_VOICE_ID` alanlarını girin. Model belirtilmezse `eleven_multilingual_v2` kullanılır. Ekrandaki tanılamada her ikisi de tanımlı görünmeli.
8. Gmail doğrulama kodları için `SMTP_USER`, `SMTP_APP_PASSWORD` ve isteğe bağlı `SMTP_FROM_NAME` ekleyin.
9. Uygulamada Reboot yapın. Chrome/Edge ile HTTPS üzerinden açın; site mikrofon iznini verin.
10. Yerel kontrol: `bash tests/run_all.sh`. GitHub deposu kökünde güvenlik taraması için `SECURITY_AUDIT.md` içindeki `pip-audit`, `bandit` ve `gitleaks` komutlarını çalıştırın.
11. `.git` geçmişinde daha önce anahtar commit edilmişse ilgili sağlayıcıdan anahtarı yenileyin. ZIP dosyasında `.git` bulunmadığı için geçmiş taraması bu teslimatın içinde yapılamaz.
