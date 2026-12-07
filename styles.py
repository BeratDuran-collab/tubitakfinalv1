import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@300;400;500;600&family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;1,400&display=swap');
:root{
 --chrome:linear-gradient(135deg,#f4f6f9 0%,#9097a1 16%,#e3e6ea 32%,#5f666f 50%,#cfd4da 66%,#737a84 82%,#eef1f4 100%);
 --silver:linear-gradient(150deg,#eceff2 0%,#c3c8ce 22%,#8e949d 48%,#b9bec6 70%,#7b828b 100%);
 --glass:linear-gradient(160deg,#1d2025 0%,#101215 55%,#16191d 100%);
 --gloss:linear-gradient(115deg,rgba(255,255,255,.20) 0%,rgba(255,255,255,.05) 22%,transparent 38%,transparent 70%,rgba(255,255,255,.07) 100%);
}
html,body,[class*="css"]{font-family:'Manrope',sans-serif;font-weight:300;letter-spacing:.012em}
/* ---------- yansımalı metalik siyah zemin ---------- */
.stApp{background:
 linear-gradient(115deg,transparent 0 36%,rgba(255,255,255,.05) 42%,transparent 48%,transparent 100%),
 linear-gradient(65deg,transparent 0 58%,rgba(190,200,215,.045) 64%,transparent 70%),
 radial-gradient(1100px 520px at 12% -8%,rgba(255,255,255,.10),transparent 62%),
 radial-gradient(900px 480px at 100% 0%,rgba(165,175,190,.08),transparent 60%),
 repeating-linear-gradient(90deg,rgba(255,255,255,.012) 0 1px,transparent 1px 3px),
 linear-gradient(180deg,#0e0f12 0%,#050506 40%,#0b0c0f 72%,#030304 100%);
 background-attachment:fixed;color:#e7e9ed}
.block-container{max-width:1660px;padding-top:1.25rem;padding-bottom:3rem}
[data-testid="stHeader"]{background:transparent}
/* ---------- sol panel ---------- */
[data-testid="stSidebar"]{background:
 linear-gradient(115deg,transparent 0 40%,rgba(255,255,255,.05) 48%,transparent 56%),
 repeating-linear-gradient(90deg,rgba(255,255,255,.014) 0 1px,transparent 1px 3px),
 linear-gradient(180deg,#1a1d21,#0a0b0d 85%);
 border-right:1px solid transparent;border-image:linear-gradient(180deg,#d9dde3,#5b626b 30%,#aeb4bc 60%,#4a5058) 1;box-shadow:6px 0 40px #000a}
[data-testid="stSidebar"] *{font-weight:300}
/* bölüm listesi: düğmelerle yapılır (yuvarlak yok); seçili bölüm gümüş metalik kutuda, diğerleri koyu cam */
[data-testid="stSidebar"] .stButton>button[kind="secondary"],[data-testid="stSidebar"] .stButton>button[data-testid="stBaseButton-secondary"]{
 background:var(--glass);color:#d6dbe1;border:1px solid #3b4047;box-shadow:inset 0 1px 0 #ffffff12;justify-content:flex-start;text-align:left;font-weight:300}
[data-testid="stSidebar"] .stButton>button[kind="secondary"]:hover,[data-testid="stSidebar"] .stButton>button[data-testid="stBaseButton-secondary"]:hover{
 border-color:#a9b0b9;background:linear-gradient(160deg,#2a2e34,#15181b);color:#fff}
[data-testid="stSidebar"] .stButton>button{padding:.62rem .9rem;margin-bottom:2px}
[data-testid="stSidebar"] .stButton>button[kind="primary"],[data-testid="stSidebar"] .stButton>button[data-testid="stBaseButton-primary"]{
 justify-content:flex-start;font-weight:600;border-color:#f6f8fa;box-shadow:inset 0 1px 0 #fff,inset 0 -10px 18px #0003,0 6px 22px #000b}
/* kırmızı vurguları (anahtar, kaydırıcı, onay kutusu) yansımalı gümüşe çevir; tema ayarı uygulanmasa da çalışır */
[data-testid="stToggle"],[data-testid="stCheckbox"],[data-testid="stSlider"]{filter:grayscale(1) brightness(1.75) contrast(1.08) drop-shadow(0 0 3px #ffffff30)}
[data-testid="stSlider"] [role="slider"]{background:var(--silver)!important;box-shadow:0 0 0 1px #fff8,0 2px 8px #000a!important}
.sn-avatar{border-radius:50%;object-fit:cover;border:2px solid #eef1f4;box-shadow:0 0 0 1px #0008,0 4px 14px #000a;display:inline-block;vertical-align:middle}
.sn-avatar-fallback{display:inline-flex;align-items:center;justify-content:center;background:var(--silver);color:#0b0c0e;font-weight:600}
.sn-banner-right{display:flex;align-items:center;gap:16px;position:relative;z-index:2}
[data-testid="stSidebar"] .sn-avatar{margin:2px 0 4px}
/* altbilgi: ekip, danışman ve söz */
.sn-footer{margin-top:2.2rem;padding:26px 22px 18px;border-radius:10px;border:1.5px solid transparent;text-align:center;
 background:linear-gradient(160deg,#17191d,#0b0c0e) padding-box,var(--chrome) border-box;box-shadow:0 14px 40px #000b}
.sn-footer-title{letter-spacing:.38em;font-size:11px;color:#b8bfc8;margin-bottom:16px}
.sn-members{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;text-align:left}
.sn-member{position:relative;overflow:hidden;border-radius:8px;padding:14px 16px;background:linear-gradient(150deg,#1f2226,#111316);border:1px solid #4a5159;box-shadow:inset 0 1px 0 #ffffff14}
.sn-member:before{content:"";position:absolute;inset:0;background:var(--gloss);opacity:.45;pointer-events:none}
.sn-member-name{font-family:'Cormorant Garamond',serif;font-size:1.35rem;letter-spacing:.05em;background:var(--silver);-webkit-background-clip:text;background-clip:text;color:transparent}
.sn-member-role{font-size:.7rem;letter-spacing:.16em;text-transform:uppercase;color:#aab2bc;margin:2px 0 8px}
.sn-member p{font-size:.84rem;color:#c3c9d0;line-height:1.55;margin:0}
.sn-advisor{margin:18px 0 4px;font-size:.9rem;color:#c9ced5}.sn-advisor span{letter-spacing:.14em;text-transform:uppercase;font-size:.7rem;color:#97a0ab;margin-right:8px}
.sn-advisor b{font-family:'Cormorant Garamond',serif;font-size:1.25rem;font-weight:500;color:#f1f3f5}
.sn-quote{margin:20px auto 10px;max-width:720px;font-family:'Cormorant Garamond',serif;font-style:italic;font-size:1.7rem;letter-spacing:.04em;
 background:var(--silver);-webkit-background-clip:text;background-clip:text;color:transparent}
.sn-quote small{display:block;font-family:Manrope,sans-serif;font-style:normal;font-size:.72rem;letter-spacing:.2em;color:#8f98a3;margin-top:4px;-webkit-text-fill-color:#8f98a3}
.sn-disclaimer{margin-top:14px;font-size:.72rem;color:#7d858f}
/* ---------- bannerlar ve kutucuklar: gümüş-gri yansımalı metal ---------- */
.sn-banner{position:relative;overflow:hidden;display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;border-radius:10px;padding:24px 28px;margin-bottom:18px;
 border:1px solid #f1f3f6;background:var(--silver);color:#0c0d0f;box-shadow:inset 0 1px 0 #fff,inset 0 -18px 30px #0003,0 18px 50px #000c}
.sn-banner:before{content:"";position:absolute;inset:0;background:var(--gloss);pointer-events:none}
.sn-banner:after{content:"";position:absolute;top:-40%;bottom:-40%;width:18%;left:-30%;transform:skewX(-20deg);background:linear-gradient(90deg,transparent,#ffffff77,transparent);animation:snsheen 8s ease-in-out infinite}
@keyframes snsheen{0%,60%{left:-30%}100%{left:130%}}
.sn-title{font-family:'Cormorant Garamond',serif;font-size:2.3rem;font-weight:400;letter-spacing:.14em;margin:0;color:#0a0b0d!important;text-shadow:0 1px 0 #ffffffaa}
.sn-desc{color:#1d2126;margin:5px 0 0;font-weight:400;letter-spacing:.03em}
.sn-tag{color:#16191d;letter-spacing:.22em;font-weight:600}
[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stPopover"]{position:relative;border:1.5px solid transparent!important;border-radius:9px!important;
 background:linear-gradient(160deg,#1b1e22,#0f1113 60%,#15181b) padding-box,var(--chrome) border-box!important;box-shadow:inset 0 1px 0 #ffffff14,0 14px 36px #000a}
div[data-testid="stMetric"]{position:relative;overflow:hidden;background:var(--silver);border:1px solid #f0f2f5;padding:14px 16px;border-radius:7px;box-shadow:inset 0 1px 0 #fff,inset 0 -12px 20px #0002,0 8px 22px #000a}
div[data-testid="stMetric"]:before{content:"";position:absolute;inset:0;background:var(--gloss);pointer-events:none}
div[data-testid="stMetric"] *{color:#0b0c0e!important}
[data-testid="stExpander"]{border:1.5px solid transparent!important;border-radius:8px!important;background:linear-gradient(160deg,#1b1e22,#0f1113) padding-box,var(--chrome) border-box!important}
[data-testid="stAlert"]{border-radius:7px;border:1px solid #646c76;background:linear-gradient(160deg,#23272c,#131518)}
[data-testid="stDataFrame"]{border:1px solid #626a73;border-radius:6px}
.sn-card{position:relative;overflow:hidden;border-radius:9px;padding:16px 18px;margin:0 0 12px;border:1.5px solid transparent;
 background:linear-gradient(160deg,#1d2024,#101214) padding-box,var(--chrome) border-box;box-shadow:inset 0 1px 0 #ffffff14,0 10px 28px #000a}
.sn-card:before{content:"";position:absolute;inset:0;background:var(--gloss);opacity:.5;pointer-events:none}
.sn-hz{font-family:'Cormorant Garamond',serif;font-size:2rem;letter-spacing:.06em;background:var(--silver);-webkit-background-clip:text;background-clip:text;color:transparent}
.sn-chip{display:inline-block;padding:2px 10px;border-radius:20px;font-size:10px;letter-spacing:.14em;text-transform:uppercase;margin-left:10px;color:#0b0c0e;background:var(--silver)}
.sn-card p{margin:.35rem 0;color:#cfd4da;font-size:.9rem;line-height:1.55}.sn-card b{color:#f0f2f4;font-weight:500}
/* ---------- düğmeler / girişler ---------- */
.stButton>button,.stDownloadButton>button,[data-testid="stLinkButton"] a,[data-testid="stFormSubmitButton"]>button{position:relative;overflow:hidden;background:var(--silver);color:#0c0e11;border:1px solid #f4f6f8;border-radius:5px;font-weight:500;letter-spacing:.04em;box-shadow:inset 0 1px 0 #fff,0 5px 16px #000a}
.stButton>button:hover,.stDownloadButton>button:hover,[data-testid="stLinkButton"] a:hover{border-color:#fff;filter:brightness(1.12);color:#000}
.stButton>button:disabled{opacity:.45}
.stTextInput input,.stNumberInput input,.stSelectbox>div>div,.stTextArea textarea{background:linear-gradient(160deg,#1d2024,#0f1113);color:#eceff2;border:1px solid #565e68;border-radius:5px}
[data-testid="stToggle"] [data-checked="true"]{background:#c5cbd2!important}
hr{border-color:#3a4047}
h1,h2,h3{font-family:'Cormorant Garamond',serif!important;font-weight:400!important;letter-spacing:.045em}
p,small{font-weight:300}
.auth-shell{text-align:center;margin:4vh auto 1.1rem;max-width:560px}
.auth-kicker{font-size:10px;letter-spacing:.35em;color:#c3cad2}
.auth-heading{font-family:'Cormorant Garamond',serif;font-size:2.6rem;color:#f0f2f4;margin-top:9px;font-weight:300}
.auth-sub{font-size:12px;color:#9da5af;letter-spacing:.035em;line-height:1.7}
.auth-or{text-align:center;color:#8f98a3;font-size:11px;margin:13px 0}
.auth-or:before,.auth-or:after{content:"";display:inline-block;width:35%;height:1px;background:#424950;vertical-align:middle;margin:0 10px}
.sn-google-login{display:flex;align-items:center;justify-content:center;gap:12px;width:100%;padding:10px 14px;border:1px solid #777f89;border-radius:5px;
 background:linear-gradient(160deg,#f5f6f8,#c7cdd5);color:#16191d!important;text-decoration:none!important;font-size:.92rem;font-weight:600;
 box-shadow:inset 0 1px 0 #fff,0 5px 16px #0008;transition:filter .15s ease}
.sn-google-login:hover{filter:brightness(1.08);color:#050607!important}.sn-google-login svg{flex:0 0 20px}
</style>"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)
