"""Fitur yang bisa dihitung dari URL saja, dengan encoding dataset (-1 = indikasi phishing)."""
import ipaddress
import re
from urllib.parse import urlsplit

NAMES = ["having_IPhaving_IP_Address", "URLURL_Length", "Shortining_Service", "having_At_Symbol",
         "double_slash_redirecting", "Prefix_Suffix", "having_Sub_Domain", "port", "HTTPS_token"]
SHORTENERS = {"bit.ly", "tinyurl.com", "goo.gl", "ow.ly", "is.gd", "buff.ly", "cutt.ly", "s.id", "rebrand.ly"}

def extract(url: str) -> dict:
    if "://" not in url:
        url = "http://" + url
    p = urlsplit(url)
    host = (p.hostname or "").removeprefix("www.")
    try:
        ipaddress.ip_address(host)
        ip = True
    except ValueError:
        ip = bool(re.fullmatch(r"0x[0-9a-f.x]+|\d{8,}", host))
    # akhiran dua tingkat (co.id, ac.id) tidak dihitung sebagai subdomain
    labels = re.sub(r"\.(co|ac|go|or|web|my|com)\.[a-z]{2}$", ".x", host).split(".")
    dots = len(labels) - 2
    try:
        port = p.port
    except ValueError:
        port = -1
    bad = lambda c: -1 if c else 1
    return dict(zip(NAMES, [
        bad(ip),
        1 if len(url) < 54 else 0 if len(url) <= 75 else -1,
        bad(host in SHORTENERS),
        bad("@" in url),
        bad(url.rfind("//") > 7),
        bad("-" in host),
        1 if ip or dots <= 0 else 0 if dots == 1 else -1,
        bad(port not in (None, 80, 443)),
        bad("https" in host),
    ]))
