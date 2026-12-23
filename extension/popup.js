const on = document.getElementById("on"), status = document.getElementById("status");
chrome.storage.local.get("enabled").then(({ enabled = true }) => on.checked = enabled);
on.onchange = () => chrome.storage.local.set({ enabled: on.checked });
fetch("http://127.0.0.1:8000/health").then(r => r.json())
  .then(h => status.textContent = `Backend aktif, LLM ${h.llm ? "siap" : "belum ada API key"}`)
  .catch(() => status.textContent = "Backend tidak berjalan");
