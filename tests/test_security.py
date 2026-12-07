"""Temel erişim ayrımı, Secrets çözümleme ve güvenlik yapılandırması regresyon testleri."""
import os
import sys
from pathlib import Path
sys.path.insert(0, "tests/stubs")
sys.path.insert(0, ".")

import streamlit as st
import database
import config
import voice_service
from voice_service import voice_config


class Response:
    def __init__(self, status_code, data=None):
        self.status_code = status_code
        self._data = data or {}

    def json(self):
        return self._data


# Normal kullanıcı sadece kendi UID ağacına istek atabilmeli.
seen = []
def only_user_path(path, id_token, timeout):
    seen.append(path)
    return Response(200, {"samples": [1, 2, 3], "fs": 100})

database._get = only_user_path
packet, _, live = database.fetch_group_data("grup1", uid="user-123", id_token="id-token")
assert live and packet["samples"] == [1, 2, 3]
assert seen == ["/users/user-123/groups/grup1.json"], seen

# Eski ortak ESP32 yolu sadece açıkça admin yetkisi verilmiş çağrıda denenir.
seen.clear()
def admin_fallback(path, id_token, timeout):
    seen.append(path)
    return Response(404) if path.startswith("/users/") else Response(200, {"samples": [4, 5], "fs": 100})

database._get = admin_fallback
packet, _, live = database.fetch_group_data("grup1", uid="dev-1", id_token="id-token", allow_legacy_shared=True)
assert live and packet["samples"] == [4, 5]
assert seen == ["/users/dev-1/groups/grup1.json", "/gruplar/grup1.json"], seen

# ElevenLabs secret alias ve iç içe TOML biçimi okunur; secret içeriği UI modeline taşınmaz.
st.secrets["ELEVEN_LABS_API_KEY"] = "test-private-key"
st.secrets["ELEVEN_LABS_VOICE_ID"] = "test-voice-id"
voice = voice_config()
assert voice["has_key"] and voice["has_voice_id"] and voice["voice_id"] == "test-voice-id"
assert "key" not in voice and "test-private-key" not in str(voice)
st.secrets.pop("ELEVEN_LABS_API_KEY", None)
st.secrets.pop("ELEVEN_LABS_VOICE_ID", None)
st.secrets["elevenlabs"] = {"api_key": "nested-private-key", "voice_id": "nested-voice"}
voice = voice_config()
assert voice["has_key"] and voice["has_voice_id"] and voice["voice_id"] == "nested-voice"
assert "nested-private-key" not in str(voice)

# TTS isteği, yapılandırılan voice ID/model ve gizli API anahtarıyla sunucu tarafından yapılır.
class AudioResponse:
    status_code = 200
    ok = True
    headers = {"Content-Type": "audio/mpeg"}
    content = b"ID3-test-audio"
    text = ""

captured = {}
def fake_tts(url, **kwargs):
    captured["url"] = url
    captured.update(kwargs)
    return AudioResponse()
voice_service.requests.post = fake_tts
audio = voice_service.synthesize_turkish("Zeta ses testi")
assert audio.startswith(b"ID3")
assert captured["url"].endswith("/nested-voice")
assert captured["headers"]["xi-api-key"] == "nested-private-key"
assert captured["json"]["model_id"] == "eleven_multilingual_v2"
st.secrets.pop("elevenlabs", None)

# Streamlit Secrets dışında ortam değişkenleri de yerel/alternatif dağıtımda okunur.
os.environ["SN_TEST_SECRET"] = "value-from-env"
os.environ["SN_TEST_LIST"] = "Dev1@example.com, Dev2@example.com"
assert config.secret("SN_TEST_SECRET") == "value-from-env"
assert config.secret_list("SN_TEST_LIST") == ["dev1@example.com", "dev2@example.com"]
for env_name in ("SN_TEST_SECRET", "SN_TEST_LIST"):
    os.environ.pop(env_name, None)

# CORS/XSRF/static-serving ve detaylı hata ayarları beklenen şekilde.
config = Path(".streamlit/config.toml").read_text(encoding="utf-8")
assert "enableCORS = true" in config
assert "enableXsrfProtection = true" in config
assert "enableStaticServing = false" in config
assert 'showErrorDetails = "none"' in config
assert ".streamlit/secrets.toml" in Path(".gitignore").read_text(encoding="utf-8")
print("kullanıcı verisi izolasyonu / Secrets / Streamlit güvenlik ayarları: OK")
