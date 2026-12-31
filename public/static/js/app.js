(() => {
  const root = document.getElementById('cipherApp');
  if (!root) return;
  const $ = (id) => document.getElementById(id);
  const slug = root.dataset.slug, isBinary = root.dataset.binary === 'true';
  const state = { src: 'text', file: null, fileId: null };
  const HIST_KEY = 'cryptoclassic.history';

  const mode = () => document.querySelector('input[name=mode]:checked').value;

  function toast(msg, type = 'ok') {
    const t = document.createElement('div');
    t.className = 'toast ' + type;
    t.innerHTML = `<span>${type === 'ok' ? '✓' : '!'}</span><div></div>`;
    t.lastChild.textContent = msg;
    $('toasts').appendChild(t);
    setTimeout(() => { t.classList.add('out'); setTimeout(() => t.remove(), 300); }, 4200);
  }

  function refreshMode() {
    const enc = mode() === 'encrypt';
    $('runBtn').textContent = enc ? '▶ Proses Enkripsi' : '▶ Proses Dekripsi';
    $('textLabel').textContent = enc ? 'Input teks (plainteks)' : 'Input teks (cipherteks)';
    if (isBinary) $('fmtRow').hidden = enc || state.src !== 'text';
  }

  function setSource(src) {
    state.src = src;
    document.querySelectorAll('.tab').forEach(b => b.classList.toggle('active', b.dataset.src === src));
    $('textBox').hidden = src !== 'text';
    $('fileBox').hidden = src !== 'file';
    refreshMode();
  }

  function setFile(f) {
    state.file = f || null;
    $('dropText').textContent = f ? `${f.name} (${f.size.toLocaleString('id-ID')} byte)` : 'Klik atau seret file ke sini';
    $('drop').classList.toggle('has-file', !!f);
  }

  document.querySelectorAll('input[name=mode]').forEach(r => r.addEventListener('change', refreshMode));
  document.querySelectorAll('.tab').forEach(b => b.addEventListener('click', () => setSource(b.dataset.src)));
  $('file').addEventListener('change', e => setFile(e.target.files[0]));
  const drop = $('drop');
  ['dragover', 'dragenter'].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.remove('over'); }));
  drop.addEventListener('drop', e => { if (e.dataTransfer.files[0]) setFile(e.dataTransfer.files[0]); });

  $('exampleBtn').onclick = () => {
    setSource('text');
    $('text').value = root.dataset.exampleText;
    $('key').value = root.dataset.exampleKey;
    document.getElementById('mEnc').checked = true;
    refreshMode();
    toast('Contoh dimuat. Klik "Proses" untuk menjalankan.');
  };

  function esc(s) { return String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }

  function showResult(r) {
    $('resultCard').hidden = false;
    $('resultTitle').textContent = `Hasil ${r.mode === 'encrypt' ? 'Enkripsi' : 'Dekripsi'}`;
    $('meta').innerHTML = [
      ['Algoritma', r.algorithm], ['Mode', r.mode === 'encrypt' ? 'Enkripsi' : 'Dekripsi'],
      ['Kunci', r.key], ['Sumber', r.source], ['Input', r.input_length + (isBinary ? ' byte' : ' huruf')],
      ['Output', r.output_length + (isBinary ? ' byte' : ' huruf')]
    ].map(([k, v]) => `<div><span>${k}</span><b>${esc(v)}</b></div>`).join('');
    $('notes').innerHTML = (r.notes || []).map(n => `<li>${esc(n)}</li>`).join('');
    const hex = r.output_kind === 'hex';
    $('outLabel').textContent = isBinary ? (hex ? 'Hasil (hex dump)' : 'Hasil (teks)') : 'Hasil (blok 5 huruf)';
    $('output').textContent = isBinary ? r.output : r.output_grouped;
    $('output').dataset.raw = isBinary ? r.output : r.output;
    $('extraOut').hidden = !(isBinary && r.output_base64);
    if (isBinary) $('outB64').textContent = r.output_base64 || '';
    $('details').innerHTML = Object.entries(r.details || {}).map(([k, v]) =>
      `<dt>${esc(k)}</dt><dd><pre>${esc(v)}</pre></dd>`).join('');
    if (state.blobUrl) { URL.revokeObjectURL(state.blobUrl); state.blobUrl = null; }
    if (r.file_b64) {  // unduh langsung dari data di browser (tidak bergantung penyimpanan server)
      const bin = atob(r.file_b64), bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      state.blobUrl = URL.createObjectURL(new Blob([bytes], { type: 'application/octet-stream' }));
      $('downloadBtn').href = state.blobUrl;
    } else {
      $('downloadBtn').href = r.download_url;
    }
    $('downloadBtn').setAttribute('download', r.filename);
    $('downloadBtn').textContent = '⬇ Unduh ' + r.filename;
    state.fileId = r.file_id;
    $('resultCard').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  // ---- riwayat (localStorage) ----
  const loadHist = () => { try { return JSON.parse(localStorage.getItem(HIST_KEY)) || []; } catch { return []; } };
  function addHistory(r, inputPreview) {
    const h = loadHist();
    h.unshift({ algo: r.algorithm, mode: r.mode, key: r.key, input: inputPreview,
      output: (isBinary ? (r.output_hex || '') : r.output).slice(0, 24), time: new Date().toLocaleString('id-ID') });
    try { localStorage.setItem(HIST_KEY, JSON.stringify(h.slice(0, 30))); } catch { /* abaikan */ }
    renderHistory();
  }
  function renderHistory() {
    const h = loadHist();
    $('historyEmpty').hidden = h.length > 0;
    $('historyBody').innerHTML = h.slice(0, 10).map((x, i) => `<tr><td>${i + 1}</td><td>${esc(x.algo)}</td>
      <td>${x.mode === 'encrypt' ? 'Enkripsi' : 'Dekripsi'}</td><td>${esc(x.key)}</td><td>${esc(x.input)}</td>
      <td>${esc(x.output)}</td><td>${esc(x.time)}</td></tr>`).join('');
  }
  $('clearHistory').onclick = () => { localStorage.removeItem(HIST_KEY); renderHistory(); toast('Riwayat dihapus.'); };

  // ---- proses ----
  $('runBtn').onclick = async () => {
    const fd = new FormData();
    fd.append('algorithm', slug);
    fd.append('mode', mode());
    fd.append('key', $('key').value);
    if (state.src === 'file') {
      if (!state.file) return toast('Pilih file terlebih dahulu.', 'err');
      fd.append('file', state.file);
    } else {
      fd.append('text', $('text').value);
      const f = document.querySelector('input[name=fmt]:checked');
      fd.append('input_format', isBinary && mode() === 'decrypt' && f ? f.value : 'text');
    }
    const btn = $('runBtn'); btn.disabled = true;
    try {
      const res = await fetch('/api/process', { method: 'POST', body: fd });
      const data = await res.json();
      if (!data.ok) { toast(data.error || 'Terjadi kesalahan.', 'err'); return; }
      showResult(data);
      addHistory(data, state.src === 'file' ? state.file.name : $('text').value.slice(0, 24));
      toast(`${data.mode === 'encrypt' ? 'Enkripsi' : 'Dekripsi'} berhasil.`);
    } catch (e) {
      toast('Gagal menghubungi server: ' + e.message, 'err');
    } finally { btn.disabled = false; }
  };

  $('copyBtn').onclick = async () => {
    try { await navigator.clipboard.writeText($('output').dataset.raw || $('output').textContent); toast('Hasil disalin ke clipboard.'); }
    catch { toast('Gagal menyalin. Salin manual dari kotak hasil.', 'err'); }
  };

  $('resetBtn').onclick = () => {
    if (state.fileId) fetch('/api/reset', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ file_id: state.fileId }) });
    state.fileId = null;
    $('text').value = ''; $('key').value = ''; $('file').value = ''; setFile(null);
    $('resultCard').hidden = true;
    document.getElementById('mEnc').checked = true;
    setSource('text');
    toast('Input dan hasil telah direset.');
  };

  refreshMode(); renderHistory();
})();
