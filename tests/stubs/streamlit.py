"""Streamlit olmayan ortamda auth/ayar modüllerini test etmek için asgari sahte modül."""
class _SS(dict):
    __getattr__ = dict.get
    def __setattr__(self, k, v): self[k] = v
session_state = _SS()
secrets = {"GOOGLE_CLIENT_SECRET": "gcs", "FIREBASE_API_KEY": "key", "GOOGLE_CLIENT_ID": "cid.apps.googleusercontent.com",
           "GOOGLE_REDIRECT_URI": "https://x.streamlit.app", "ADMIN_EMAILS": ["dev1@example.com", "dev2@example.com", "dev3@example.com"]}
query_params = {}
def rerun(): pass
def cache_data(*a, **k):
    return (lambda f: f) if not (a and callable(a[0])) else a[0]
