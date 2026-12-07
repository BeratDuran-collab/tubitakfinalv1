from __future__ import annotations
import hashlib
from collections.abc import Mapping
import requests
import streamlit as st
from config import secret, ELEVENLABS_VOICE_ID

FALLBACK_VOICE = "21m00Tcm4TlvDq8ikWAM"   # ElevenLabs'in hazır seslerinden biri; Secrets'te ses kimliği yoksa kullanılır


def _voice_secret(primary: str, alternate: str, nested: str, default: str = "") -> str:
    """Farklı panel notasyonlarını destekler; gizli değer hiçbir zaman arayüze yazılmaz."""
    value = secret(primary) or secret(alternate)
    if value:
        return value
    try:
        section = st.secrets.get("elevenlabs", {})
        if isinstance(section, Mapping):
            value = str(section.get(nested, "") or "").strip()
    except Exception:
        value = ""
    return value or default


def voice_config() -> dict:
    key = _voice_secret("ELEVENLABS_API_KEY", "ELEVEN_LABS_API_KEY", "api_key")
    vid = _voice_secret("ELEVENLABS_VOICE_ID", "ELEVEN_LABS_VOICE_ID", "voice_id", ELEVENLABS_VOICE_ID)
    model = _voice_secret("ELEVENLABS_MODEL", "ELEVEN_LABS_MODEL", "model", "eleven_multilingual_v2")
    return {"has_key": bool(key), "voice_id": vid or FALLBACK_VOICE, "has_voice_id": bool(vid),
            "model": model, "key_source": "configured" if key else "missing"}


def _explain(response: requests.Response) -> str:
    try:
        detail = response.json().get("detail", {})
    except ValueError:
        detail = {}
    status = detail.get("status", "") if isinstance(detail, dict) else ""
    message = detail.get("message", "") if isinstance(detail, dict) else str(detail)
    if response.status_code == 401:
        return "API anahtarı geçersiz veya yetkisiz (ELEVENLABS_API_KEY'i kontrol edin)."
    if response.status_code == 402 or status in ("payment_required", "paid_plan_required"):
        return "ElevenLabs bu istek için hesap/plan yetkisi vermedi. Kredi bakiyesini, abonelik durumunu ve seçilen sesin API erişimini kontrol edin."
    if response.status_code == 404 or status == "voice_not_found":
        return "Ses kimliği (ELEVENLABS_VOICE_ID) bulunamadı. Kimliği ElevenLabs > Voices > ID kopyala ile yeniden alın."
    if response.status_code == 429 or "quota" in status:
        return "ElevenLabs kullanım kotası doldu veya çok fazla istek gönderildi."
    return f"HTTP {response.status_code}: {message or response.text[:160]}"


@st.cache_data(show_spinner=False, max_entries=48, ttl=24 * 3600)
def _synthesize_cached(text: str, voice_id: str, model: str, key_fingerprint: str) -> bytes:
    """Aynı metni aynı ses/model/anahtarla tekrar üretmez; gerçek anahtar cache anahtarına yazılmaz."""
    del key_fingerprint  # Cache invalidation için hash kullanılır; ham API anahtarı hiçbir zaman argüman/anahtar değildir.
    api_key = _voice_secret("ELEVENLABS_API_KEY", "ELEVEN_LABS_API_KEY", "api_key")
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY tanımlı değil; tarayıcının yerleşik sesi kullanılıyor.")
    try:
        response = requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
            params={"output_format": "mp3_44100_64"},
            headers={"xi-api-key": api_key, "Content-Type": "application/json", "Accept": "audio/mpeg"},
            json={"text": text[:2400], "model_id": model,
                  "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.2, "use_speaker_boost": True}},
            timeout=40)
    except requests.RequestException as exc:
        raise RuntimeError(f"ElevenLabs'e ulaşılamadı ({type(exc).__name__}).") from exc
    if not response.ok:
        raise RuntimeError(_explain(response))
    content_type = response.headers.get("Content-Type", "").lower()
    if not response.content:
        raise RuntimeError("ElevenLabs boş ses verisi döndürdü. Voice ID ve model ayarlarını kontrol edin.")
    if "audio/" not in content_type and not response.content.startswith((b"ID3", b"\xff\xfb", b"\xff\xf3", b"\xff\xf2")):
        preview = response.content[:180].decode("utf-8", errors="replace")
        raise RuntimeError("ElevenLabs ses yerine farklı bir yanıt döndürdü: " + preview)
    return response.content


def synthesize_turkish(text: str) -> bytes:
    """ElevenLabs API'sinden Türkçe MP3 üretir; hata durumunda açıklayıcı RuntimeError verir."""
    cfg = voice_config()
    api_key = _voice_secret("ELEVENLABS_API_KEY", "ELEVEN_LABS_API_KEY", "api_key")
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY tanımlı değil; tarayıcının yerleşik sesi kullanılıyor.")
    fingerprint = hashlib.sha256(api_key.encode("utf-8")).hexdigest()
    return _synthesize_cached(text, cfg["voice_id"], cfg["model"], fingerprint)
