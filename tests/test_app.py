import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
from fastapi.testclient import TestClient
import app as server

client = TestClient(server.app)

def post(monkeypatch, llm=None, **item):
    monkeypatch.setattr(server, "ask_llm", lambda _: llm)
    return client.post("/analyze", json=item).json()

def test_aman(monkeypatch):
    assert post(monkeypatch, text="Selamat pagi", urls=["https://github.com"])["action"] == "allow"

def test_teks_mencurigakan_tanpa_llm_hanya_warn(monkeypatch):
    assert post(monkeypatch, text="Segera kirim OTP anda")["action"] == "warn"

def test_llm_menentukan(monkeypatch):
    for risk, action in [("high", "block"), ("medium", "warn"), ("low", "allow")]:
        assert post(monkeypatch, {"risk": risk, "reasons": []}, text="Segera kirim OTP anda")["action"] == action

def test_fitur_url():
    f = server.extract("http://192.168.1.1:8080/a@b")
    assert f["having_IPhaving_IP_Address"] == f["port"] == f["having_At_Symbol"] == -1
    assert server.extract("https://unibba.ac.id")["having_Sub_Domain"] == 1

def test_url_ip_ditandai_aturan(monkeypatch):
    assert post(monkeypatch, urls=["http://192.168.0.1/login"])["action"] == "warn"
