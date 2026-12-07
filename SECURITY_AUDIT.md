# Güvenlik yapılandırması ve denetim notları

## Uygulamada etkinleştirilenler

- Streamlit XSRF koruması ve CORS denetimi açık; statik dosya sunumu kapalı.
- Hata ayrıntıları son kullanıcıya gösterilmez; gizli değerler arayüzde yazdırılmaz. Yapılandırma önce Streamlit Secrets, yoksa aynı isimli ortam değişkeninden okunur.
- E-posta/şifre doğrulaması ve Google OAuth sunucu tarafında Firebase Authentication üzerinden yapılır. Parolalar uygulama veritabanına yazılmaz; Firebase Authentication tarafından yönetilir.
- Admin rolü sadece `ADMIN_EMAILS` içindeki e-posta ile Firebase'de başarılı kimlik doğrulaması yapıldığında verilir. Admin sayfası sunucu tarafında ayrıca kontrol edilir.
- Ölçüm geçmişi ve profil işlemleri `/users/{uid}/...` yolundadır. Normal kullanıcılar eski ortak `/gruplar/{group_id}` yoluna istek göndermez; bu uyumluluk yolu yalnızca admin oturumlarında kullanılır.
- HTML içine yerleştirilen dinamik metinler kaçışlanır. Firebase anahtarları uygun olmayan karakterlerden temizlenir.
- Genel kullanıcı kullanımı için istek/adet limiti eklenmedi. E-posta doğrulama kodunun deneme/yeniden gönderme korumaları kimlik doğrulama güvenliğinin parçası olarak korunmuştur.

## Firebase Realtime Database kuralları

Aşağıdaki örnek, kullanıcı profili ve kayıtlarının yalnızca aynı UID tarafından okunmasına/yazılmasına izin verir. `DEVELOPER_UID_1` vb. değerlerini Firebase Authentication kullanıcı UID'leriyle değiştirin. ESP32'nin yazma iznini bu kurallara eklemeden önce cihazın kullandığı kimlik doğrulama yöntemini ayrıca doğrulayın; herkese açık yazma izni vermeyin.

```json
{
  "rules": {
    "users": {
      "$uid": {
        ".read": "auth != null && auth.uid === $uid",
        ".write": "auth != null && auth.uid === $uid"
      }
    },
    "gruplar": {
      "$groupId": {
        ".read": "auth != null && (auth.uid === 'DEVELOPER_UID_1' || auth.uid === 'DEVELOPER_UID_2' || auth.uid === 'DEVELOPER_UID_3')",
        ".write": false
      }
    }
  }
}
```

Bu örnek eski ortak ESP32 yolunu sadece üç geliştiriciye okutur. Son kullanıcıların da canlı EKG okuyabilmesi istenirse ESP32'nin veriyi kullanıcıya/cihaza özel bir yola, uygun Firebase kimliğiyle yazması ve ilgili kullanıcıya özel kuralların tanımlanması gerekir. Uygulama kodu tek başına Firebase Rules yerine geçmez.

## Dağıtım güvenlik başlıkları

`.streamlit/config.toml` içindeki CORS ve XSRF ayarları Streamlit'in kendi güvenlik korumalarıdır. `Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options`, `Referrer-Policy` ve `Permissions-Policy` gibi HTTP yanıt başlıkları Streamlit Cloud'da uygulama Python kodundan güvenilir biçimde eklenemez. Özel alan adı/reverse proxy kullanılıyorsa bu başlıkları Cloudflare, Nginx veya kullanılan proxy katmanında yapılandırın. HTTPS zorunlu olmalıdır.

## Depo ve Git geçmişi

Bu teslim edilen ZIP'in içinde `.git` klasörü bulunmuyor. Bu nedenle eski commit'ler veya Git geçmişinde daha önce paylaşılmış bir anahtar olup olmadığı bu dosya üzerinden doğrulanamaz. GitHub deposunun kökünde, geçmişi de kapsayacak şekilde şu araçları çalıştırın:

```bash
python -m pip install pip-audit bandit
pip-audit -r requirements.txt
bandit -r . -x ./tests,./.venv
# Gitleaks'i kurduktan sonra depo kökünde:
gitleaks detect --source . --redact --verbose
```

Gerçek bir anahtar geçmişte commit edildiyse yalnızca dosyadan silmek yeterli değildir: ilgili Google/Firebase/ElevenLabs/Gmail anahtarını sağlayıcısında yenileyin ve gerekirse Git geçmişini temizleyin. Anahtarları yalnızca Streamlit Secrets içinde tutun.
