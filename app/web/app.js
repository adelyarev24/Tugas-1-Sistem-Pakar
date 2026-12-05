"use strict";
// Antarmuka saja: seluruh penalaran dilakukan di server (engine/inference_engine.py).
const $ = (selector) => document.querySelector(selector);
const percent = (cf) => (cf * 100).toFixed(1).replace(".", ",") + "%";
const number = (cf) => cf.toFixed(3);
const list = (items, render) => items.map(render).join("");
let kb;

function nameOf(code) {
  const item = [...kb.gejala, ...kb.penyebab].find((x) => x.kode === code);
  return item ? item.teks || item.nama : kb.fakta_antara[code];
}

function table(headers, rows) {
  return `<div class="scroll"><table><thead><tr>${list(headers, (h) => `<th>${h}</th>`)}</tr></thead>
    <tbody>${list(rows, (r) => `<tr>${list(r, (c) => `<td>${c}</td>`)}</tr>`)}</tbody></table></div>`;
}

function renderForm() {
  const categories = [...new Set(kb.gejala.map((g) => g.kategori))];
  $("#form").innerHTML = list(categories, (category) => `
    <div class="card"><h3>${category}</h3>
      ${list(kb.gejala.filter((g) => g.kategori === category), (g) => `
        <div class="symptom"><fieldset>
          <p><b>${g.teks}</b></p><small>${g.petunjuk}</small>
          <div class="levels" role="radiogroup" aria-label="${g.teks}">
            ${list(kb.tingkat_keyakinan, (level) => `
              <label><input type="radio" name="${g.kode}" value="${level.cf}"
                ${level.cf === 0 ? "checked" : ""}><span>${level.label}</span></label>`)}
          </div>
        </fieldset></div>`)}
    </div>`);
}

function readAnswers() {
  const entries = [...new FormData($("#form"))].map(([code, value]) => [code, Number(value)]);
  return Object.fromEntries(entries);
}

function updateCounter() {
  const count = Object.values(readAnswers()).filter((v) => v > 0).length;
  $("#counter").textContent = `${count} gejala dipilih`;
}

function clearOutput() {
  $("#result").hidden = true;
  $("#error").hidden = true;
}

function showError(message) {
  $("#error").textContent = message;
  $("#error").hidden = false;
}

function renderResult(data) {
  const [top, ...others] = data.hasil;
  const tie = top && others.some((o) => Math.abs(o.cf - top.cf) < 1e-9);
  const summary = !top
    ? `<div class="card"><h3>Penyebab belum bisa disimpulkan</h3>
       <p>Gejala yang dipilih belum memenuhi aturan penyebab mana pun. Tambahkan gejala atau riwayat
       perawatan lain, atau periksakan motor ke bengkel.</p></div>`
    : `<div class="card hero">
         <div class="gauge" style="--value:${top.cf * 100}"><b>${percent(top.cf)}</b></div>
         <div><span class="muted">Penyebab paling mungkin</span><h2 style="margin:0">${top.nama}</h2>
           <p>${top.deskripsi}</p><ul>${list(top.solusi, (s) => `<li>${s}</li>`)}</ul>
           ${tie ? "<p><b>Ada penyebab lain dengan nilai sama, periksa keduanya.</b></p>" : ""}
         </div></div>`;

  const ranking = others.length ? `<h2>Kemungkinan lain</h2>
    ${list(others, (item) => `<details class="card">
      <summary><span>${item.nama} (${percent(item.cf)})</span></summary>
      <div class="bar"><i style="width:${item.cf * 100}%"></i></div>
      <p>${item.deskripsi}</p><ul>${list(item.solusi, (s) => `<li>${s}</li>`)}</ul></details>`)}` : "";

  const facts = Object.entries({ ...data.fakta_pengguna, ...data.fakta_antara });
  const steps = data.jejak.map((t) => [
    t.iterasi,
    `<b>${t.aturan}</b><br><span class="muted">${t.alasan}</span>`,
    `${t.operator === "AND" ? "min" : "max"}(${Object.entries(t.premis).map(([c, v]) => `${c}=${v}`).join(", ")}) = ${number(t.cf_premis)}`,
    `${number(t.cf_premis)} × ${t.cf_aturan} = ${number(t.cf_hasil)}`,
    t.kesimpulan,
    t.cf_sebelum === null ? number(t.cf_sesudah)
      : `${number(t.cf_sebelum)} + ${number(t.cf_hasil)} × (1 − ${number(t.cf_sebelum)}) = ${number(t.cf_sesudah)}`,
  ]);

  $("#result").innerHTML = `<h2>Hasil diagnosis</h2>${summary}${ranking}
    <h2>Mengapa hasilnya begitu?</h2>
    <div class="card"><h3>Fakta di memori kerja</h3><p>
      ${list(facts, ([code, cf]) => `<span class="chip"><b>${code}</b> ${nameOf(code)} (${number(cf)})</span>`)}
    </p></div>
    <div class="card"><h3>Aturan yang aktif</h3>
      ${steps.length
        ? table(["Iterasi", "Aturan", "CF premis", "CF aturan", "Ke", "CF gabungan"], steps)
          + `<p class="muted">Ke = kode kesimpulan: ${list([...new Set(data.jejak.map((t) => t.kesimpulan))],
              (c) => `<span class="chip">${c} ${nameOf(c)}</span>`)}</p>`
        : "<p>Tidak ada aturan yang aktif.</p>"}
    </div>`;
  $("#result").hidden = false;
  $("#result").scrollIntoView({ behavior: "smooth" });
}

function renderKnowledge() {
  const premise = (r) => r.jika.join(r.operator === "AND" ? " AND " : " OR ");
  $("#knowledge").innerHTML = `
    <h2>Aturan IF-THEN</h2><div class="card">${table(["Kode", "IF", "THEN", "CF"],
      kb.aturan.map((r) => [r.kode, premise(r), `${r.maka} ${nameOf(r.maka)}`, r.cf]))}</div>
    <h2>Gejala</h2><div class="card">${table(["Kode", "Gejala"], kb.gejala.map((g) => [g.kode, g.teks]))}</div>
    <h2>Sumber rujukan</h2><div class="card"><ul>
      ${list(kb.sumber, (s) => `<li><a href="${s.url}" target="_blank" rel="noopener">${s.judul}</a></li>`)}
    </ul><p class="muted">Nilai CF merupakan estimasi pengembang, belum divalidasi pakar.</p></div>`;
}

async function submit(event) {
  event.preventDefault();
  clearOutput();
  try {
    const response = await fetch("/api/diagnose", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(readAnswers()),
    });
    const data = await response.json();
    if (response.ok) renderResult(data);
    else showError(data.error);
  } catch {
    showError("Server tidak dapat dihubungi. Pastikan python app/main.py masih berjalan.");
  }
}

async function start() {
  try {
    kb = await (await fetch("/api/knowledge")).json();
  } catch {
    showError("Gagal memuat basis pengetahuan.");
    return;
  }
  renderForm();
  renderKnowledge();
  $("#form").addEventListener("submit", submit);
  $("#form").addEventListener("change", () => { clearOutput(); updateCounter(); });
  $("#reset").addEventListener("click", () => { $("#form").reset(); clearOutput(); updateCounter(); });
  document.querySelectorAll("nav button").forEach((button) => button.addEventListener("click", () => {
    document.querySelectorAll("nav button").forEach((b) => b.classList.toggle("active", b === button));
    document.querySelectorAll("main section").forEach((s) => { s.hidden = s.id !== button.dataset.view; });
  }));
}

start();
