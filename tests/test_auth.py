import sys, time, hashlib, base64, urllib.parse
sys.path.insert(0, "tests/stubs"); sys.path.insert(0, ".")
import auth
url = auth.google_start_url()
q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query))
state, challenge = q["state"], q["code_challenge"]
# "yeni oturum": session_state tamamen boş olsa da state doğrulanmalı
auth.st.session_state.clear()
nonce = auth._verify_state(state)
v = auth._verifier(nonce)
assert 43 <= len(v) <= 128
assert base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).decode().rstrip("=") == challenge
print("state+PKCE yeni oturumda geçerli: OK")
for bad in (state[:-2] + "xx", "a.b.c", "", state.replace(".", "-")):
    try: auth._verify_state(bad); raise SystemExit("KABUL EDİLDİ: " + bad)
    except RuntimeError as e: pass
print("kurcalanmış state reddedildi: OK")
old = f"{nonce}.{int(time.time())-3600}.{auth._b64(auth.hmac.new(auth._sign_key(), f'state|{nonce}|{int(time.time())-3600}'.encode(), auth.hashlib.sha256).digest())[:32]}"
try: auth._verify_state(old); raise SystemExit("eski state kabul")
except RuntimeError as e: print("süresi dolmuş state reddedildi:", e)
print(auth.ERRORS["WEAK_PASSWORD"], auth.EMAIL_RE.match("a@b.co") is not None, auth.EMAIL_RE.match("ab@c") is None)
# --- doğrulama kodu
uid, email = "u1", "A@b.co"
slot = int(time.time() // auth.OTP_SLOT)
c = auth._otp(uid, email, slot)
assert len(c) == 6 and auth._code_valid(uid, email, c) and auth._code_valid(uid, "a@b.co", c)
assert not auth._code_valid(uid, email, "000000" if c != "000000" else "111111")
assert not auth._code_valid("u2", email, c)
assert auth._code_valid(uid, email, auth._otp(uid, email, slot - 1)) and not auth._code_valid(uid, email, auth._otp(uid, email, slot - 2))
assert auth._verified_sig(uid, "A@b.co") == auth._verified_sig(uid, "a@b.co") != auth._verified_sig("u2", "a@b.co")
print("doğrulama kodu / imza: OK")

# Admin role is granted only to configured Firebase-verified email identities.
assert auth.admin_email_allowed("DEV1@example.com")
assert not auth.admin_email_allowed("visitor@example.com")
auth._set_user({"localId": "dev-uid", "email": "dev2@example.com", "idToken": "token", "refreshToken": "refresh"})
assert auth.st.session_state.auth_user["is_admin"] is True
auth._set_user({"localId": "user-uid", "email": "visitor@example.com", "idToken": "token", "refreshToken": "refresh"})
assert auth.st.session_state.auth_user["is_admin"] is False
print("admin allowlist / rol ataması: OK")

# Google authorization code exchange -> Firebase ID token exchange is server-side and carries PKCE.
class OAuthResponse:
    def __init__(self, body):
        self._body = body
        self.ok = True
        self.status_code = 200
        self.content = b"{}"
    def json(self):
        return self._body

calls = []
replies = iter([
    OAuthResponse({"id_token": "google-id-token"}),
    OAuthResponse({"localId": "google-uid", "idToken": "firebase-id-token", "refreshToken": "refresh",
                   "expiresIn": "3600", "email": "dev1@example.com", "emailVerified": True,
                   "displayName": "Dev One", "photoUrl": "https://example.com/avatar.png"}),
])
def fake_post(url, **kwargs):
    calls.append((url, kwargs))
    return next(replies)
auth.requests.post = fake_post
result = auth.google_finish("one-time-code", state)
assert result["idToken"] == "firebase-id-token"
assert len(calls) == 2 and "oauth2.googleapis.com/token" in calls[0][0]
assert calls[0][1]["data"]["code_verifier"] == v
assert calls[0][1]["data"]["client_secret"] == "gcs"
assert "identitytoolkit.googleapis.com/v1/accounts:signInWithIdp" in calls[1][0]
assert "google-id-token" in calls[1][1]["json"]["postBody"]
print("Google OAuth PKCE → Firebase token exchange: OK")
