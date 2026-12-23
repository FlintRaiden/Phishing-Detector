const gmail = location.hostname === "mail.google.com";
const SELECTOR = gmail ? "div.a3s" : 'article[data-testid="tweet"]';
const seen = new WeakMap();

function read(el) {
  const body = gmail ? el : el.querySelector('[data-testid="tweetText"]');
  const urls = [...el.querySelectorAll("a[href]")].map(a => {
    if (gmail) return a.href;
    // Tautan X dibungkus t.co; teks tautannya menampilkan tujuan asli
    if (!a.href.startsWith("https://t.co/")) return null;
    const t = a.textContent.replace(/…$/, "").trim();
    return /^(https?:\/\/)?[^\s\/]+\.[^\s]+$/.test(t) ? t : a.href;
  }).filter(u => u && !u.startsWith("mailto:"));
  return { text: (body?.innerText || "").slice(0, 8000), urls: [...new Set(urls)].slice(0, 30) };
}

function show(el, res) {
  const block = res.action === "block";
  const box = document.createElement("div");
  box.style.cssText = `padding:10px;margin:8px;border-radius:8px;font:13px sans-serif;color:#111;background:${block ? "#ffd6d6" : "#fff1c2"}`;
  const title = document.createElement("b");
  title.textContent = block ? "⛔ Konten diblokir: terindikasi phishing" : "⚠️ Hati-hati: indikasi phishing";
  const why = document.createElement("details");
  why.append(Object.assign(document.createElement("summary"), { textContent: "Alasan" }));
  for (const r of res.reasons) why.append(Object.assign(document.createElement("div"), { textContent: "• " + r }));
  box.append(title, why);
  box.onclick = e => e.stopPropagation();
  el.before(box);
  if (block) {
    el.style.display = "none";
    const open = Object.assign(document.createElement("button"), { textContent: "Tampilkan tetap" });
    open.onclick = () => { el.style.display = ""; open.remove(); };
    box.append(open);
  }
}

async function scan() {
  const { enabled = true } = await chrome.storage.local.get("enabled");
  if (!enabled) return;
  for (const el of document.querySelectorAll(SELECTOR)) {
    if (el.style.display === "none") continue; // sudah diblokir
    const item = read(el);
    const key = JSON.stringify(item);
    if (seen.get(el) === key || (!item.text && !item.urls.length)) continue;
    seen.set(el, key);
    chrome.runtime.sendMessage(item, res => {
      if (!res) return seen.delete(el); // backend mati: coba lagi nanti
      if (res.action !== "allow" && el.isConnected && seen.get(el) === key) show(el, res);
    });
  }
}

let timer;
new MutationObserver(() => { clearTimeout(timer); timer = setTimeout(scan, 600); })
  .observe(document.body, { childList: true, subtree: true });
scan();
