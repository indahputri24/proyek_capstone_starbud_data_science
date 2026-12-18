from __future__ import annotations

import logging
import threading
import time

import jwt

import db

AUDIENCE = "starbud-dashboard"
ISSUER = "starbud-website"
MAKS_UMUR_TIKET_DETIK = 120
TOLERANSI_JAM_DETIK = 10
SESI_MAKS_DETIK = 8 * 3600
CEK_ULANG_DETIK = 300
PESAN_TOLAK_POSTMESSAGE = "starbud:dashboard-akses-ditolak"

_log = logging.getLogger("akses")

_dipakai: dict[str, float] = {}
_kunci = threading.Lock()


class AksesDitolak(Exception):
    pass


def _rahasia() -> str:
    s = db.secret("DASHBOARD_TICKET_SECRET")
    if not s or len(s) < 32:
        raise db.KonfigurasiError("DASHBOARD_TICKET_SECRET belum diatur atau kurang dari 32 karakter.")
    return s


def _role_admin() -> str:
    return db.secret("ADMIN_ROLE", "admin") or "admin"


def _sumber_role() -> str:
    return db.secret("ADMIN_ROLE_SOURCE", "app_metadata") or "app_metadata"


def verifikasi_tiket(tiket: str) -> dict:
    try:
        p = jwt.decode(tiket, _rahasia(), algorithms=["HS256"], audience=AUDIENCE, issuer=ISSUER,
                       leeway=TOLERANSI_JAM_DETIK, options={"require": ["exp", "iat", "sub", "jti", "aud", "iss"]})
    except jwt.PyJWTError as e:
        _log.warning("tiket ditolak: %s", type(e).__name__)
        raise AksesDitolak("Tiket tidak valid atau kedaluwarsa.") from e
    if p["exp"] - p["iat"] > MAKS_UMUR_TIKET_DETIK:
        _log.warning("tiket ditolak: umur tiket melebihi %s detik", MAKS_UMUR_TIKET_DETIK)
        raise AksesDitolak("Tiket tidak valid.")
    if p.get("role") != _role_admin():
        _log.warning("tiket ditolak: role pada tiket tidak cocok (%r)", p.get("role"))
        raise AksesDitolak("Akun tidak memiliki izin admin.")
    now = time.time()
    with _kunci:
        for j in [j for j, e in _dipakai.items() if e < now]:
            del _dipakai[j]
        if p["jti"] in _dipakai:
            _log.warning("tiket ditolak: sudah pernah dipakai")
            raise AksesDitolak("Tiket sudah pernah dipakai.")
        _dipakai[p["jti"]] = p["exp"] + TOLERANSI_JAM_DETIK
    return p


def _cek_db(sub: str) -> str:
    try:
        email = db.cek_admin(db.get_engine(), sub, _role_admin(), _sumber_role())
    except Exception as e:  # noqa: BLE001 - fail closed
        _log.warning("cek_admin gagal: %s", type(e).__name__)
        raise AksesDitolak("Tidak dapat memverifikasi akses saat ini.") from e
    if not email:
        _log.warning("cek_admin: sub tidak terdaftar sebagai admin di database")
        raise AksesDitolak("Akun tidak memiliki izin admin.")
    return email


def _sesi():
    import streamlit as st
    return st.session_state


def _bersihkan_sesi():
    _sesi().pop("_admin", None)


def admin_aktif(paksa_cek: bool = False) -> dict | None:
    a = _sesi().get("_admin")
    if not a:
        return None
    now = time.time()
    if now - a["mulai"] > SESI_MAKS_DETIK:
        _bersihkan_sesi()
        return None
    if paksa_cek or now - a["cek"] > CEK_ULANG_DETIK:
        try:
            a["email"] = _cek_db(a["sub"])
        except AksesDitolak:
            _bersihkan_sesi()
            return None
        a["cek"] = now
    return a


def wajib_admin() -> dict:
    a = admin_aktif(paksa_cek=True)
    if not a:
        raise PermissionError("Akses admin tidak berlaku. Muat ulang halaman dashboard dari website Starbud.")
    return a


def masuk_dari_tiket() -> dict | None:
    import streamlit as st
    tiket = st.query_params.get("tiket")
    if not tiket:
        _log.warning("tidak ada tiket di URL")
        # setdefault: jangan menimpa alasan nyata dari percobaan sebelumnya pada sesi yang sama
        st.session_state.setdefault("_alasan_tolak", "tidak ada tiket di URL")
        return None
    st.query_params.pop("tiket", None)
    try:
        p = verifikasi_tiket(tiket)
        email = _cek_db(p["sub"])
    except (AksesDitolak, db.KonfigurasiError) as e:
        penyebab = e.__cause__ or e
        _log.warning("masuk gagal: %s", type(penyebab).__name__)
        st.session_state["_alasan_tolak"] = f"{type(e).__name__} | penyebab: {type(penyebab).__name__}"
        return None
    now = time.time()
    st.session_state.pop("_alasan_tolak", None)
    st.session_state["_admin"] = {"sub": p["sub"], "email": email, "mulai": now, "cek": now}
    return st.session_state["_admin"]


def tampilkan_ditolak():
    import streamlit as st
    import streamlit.components.v1 as components
    st.error("Akses ditolak. Dashboard Analisis Produk hanya untuk admin Starbud dan dibuka melalui website Starbud setelah login.")
    if db.secret("DEBUG_AKSES") == "1":  # SEMENTARA: hapus setelah masalah selesai
        st.code(st.session_state.get("_alasan_tolak", "alasan tidak tercatat"))
    origin = db.secret("STARBUD_WEBSITE_ORIGIN")
    if origin:
        components.html(f'<script>window.top.postMessage({{type:"{PESAN_TOLAK_POSTMESSAGE}"}}, {origin!r});</script>', height=0)

def pastikan_admin() -> dict:
    import streamlit as st
    a = admin_aktif() or masuk_dari_tiket()
    if a is None:
        tampilkan_ditolak()
        st.stop()
    return a
