"""
CLPIX — single-file production-ready Flask app.

Run (development):   python app.py
Run (production):    python app.py --production
Open:                http://127.0.0.1:5000
"""

import os
import sys
import logging
from flask import Flask, Blueprint, render_template_string, jsonify

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
)
log = logging.getLogger("clpix")

# ──────────────────────────────────────────────
# Blueprint
# ──────────────────────────────────────────────
clpix_bp = Blueprint("clpix", __name__)

# ──────────────────────────────────────────────
# HTML / CSS / JS template (embedded)
# ──────────────────────────────────────────────
HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CLPIX</title>
<style>
  /* ── reset ─────────────────────────────── */
  *,*::before,*::after{box-sizing:border-box;margin:0;padding:0}

  /* ── base ──────────────────────────────── */
  :root{
    --bg:#000000;
    --surface:#000000;
    --surface2:#0a0a0a;
    --border:#222222;
    --border-hi:#ffffff;
    --accent:#ffffff;
    --accent-hover:#cccccc;
    --accent-dim:rgba(255,255,255,.08);
    --danger:#ff4757;
    --success:#2ed573;
    --text:#ffffff;
    --text-dim:#aaaaaa;
    --text-muted:#666666;
    --radius:10px;
    --font:'Comic Sans MS','Comic Sans',cursive;
  }

  html{-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}

  body{
    font-family:var(--font);
    background:var(--bg);
    color:var(--text);
    display:flex;flex-direction:column;
    align-items:center;justify-content:flex-start;
    min-height:100vh;padding:32px 16px 48px;
  }

  /* ── header ────────────────────────────── */
  .header{text-align:center;margin-bottom:28px}
  .header h1{
    font-size:2rem;letter-spacing:-.02em;
    color:#ffffff;
    margin-bottom:4px;
  }
  .header p{color:var(--text-dim);font-size:.95rem}
  .header kbd{
    display:inline-block;background:var(--surface2);
    border:1px solid var(--border);border-radius:5px;
    padding:1px 7px;font-family:var(--font);font-size:.85rem;
    color:var(--accent);margin:0 1px;
  }

  /* ── card ───────────────────────────────── */
  .card{
    width:100%;max-width:900px;
    background:var(--surface);
    border:1px solid var(--border);
    border-radius:14px;
    padding:32px 36px;
    box-shadow:0 8px 32px rgba(0,0,0,.6);
  }

  /* ── paste area ────────────────────────── */
  .paste-area{
    width:100%;min-height:220px;
    border:2px dashed var(--border);border-radius:var(--radius);
    display:flex;flex-direction:column;justify-content:center;align-items:center;
    color:var(--text-muted);font-size:1.05rem;
    cursor:default;transition:border-color .25s,background .25s;
    text-align:center;padding:24px;position:relative;
    background:var(--surface2);
  }
  .paste-area.active{border-color:var(--accent);background:var(--accent-dim)}
  .paste-area.has-image{
    border-style:solid;border-color:var(--border);
    min-height:auto;background:var(--surface2);
  }
  .paste-area img{
    max-width:100%;height:auto;display:block;border-radius:8px;
    image-rendering:auto;
  }
  .paste-hint-icon{font-size:2.4rem;margin-bottom:8px;display:block;opacity:.45}

  /* ── feature badges ────────────────────── */
  .features{
    display:flex;gap:10px;flex-wrap:wrap;justify-content:center;
    margin-top:10px;
  }
  .features span{
    display:inline-flex;align-items:center;gap:5px;
    background:var(--surface2);border:1px solid var(--border);
    padding:4px 12px;border-radius:20px;
    font-size:.78rem;color:var(--text-dim);
    letter-spacing:.02em;
  }
  .features span::before{content:'';display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--success)}

  /* ── image meta ────────────────────────── */
  .meta-bar{
    display:flex;gap:16px;flex-wrap:wrap;margin-top:12px;
    font-size:.82rem;color:var(--text-dim);
  }
  .meta-bar span{
    background:var(--surface2);border:1px solid var(--border);
    padding:3px 10px;border-radius:6px;
  }

  /* ── status / warning ──────────────────── */
  .toast{
    min-height:22px;margin-top:12px;font-size:.85rem;text-align:center;
    transition:opacity .3s;
  }
  .toast.warn{color:var(--danger)}
  .toast.ok{color:var(--success)}

  /* ── controls ──────────────────────────── */
  .controls{
    width:100%;display:flex;flex-wrap:wrap;gap:10px;
    margin-top:22px;align-items:center;
  }
  .controls input[type="text"]{
    flex:1 1 200px;padding:11px 14px;
    background:var(--surface2);border:1px solid var(--border);
    border-radius:var(--radius);color:var(--text);
    font-family:var(--font);font-size:.95rem;outline:none;
    transition:border-color .2s;
  }
  .controls input[type="text"]::placeholder{color:var(--text-muted)}
  .controls input[type="text"]:focus{border-color:var(--accent)}

  .btn{
    padding:11px 24px;border:none;border-radius:var(--radius);
    font-family:var(--font);font-size:.95rem;font-weight:700;
    cursor:pointer;transition:background .2s,transform .06s,box-shadow .2s;
    letter-spacing:.02em;
  }
  .btn:active{transform:scale(.96)}

  .btn-download{
    background:#ffffff;color:#000000;
    box-shadow:0 4px 18px rgba(255,255,255,.15);
  }
  .btn-download:hover:not(:disabled){background:#cccccc}
  .btn-download:disabled{opacity:.25;cursor:not-allowed;box-shadow:none}

  .btn-copy{
    background:transparent;color:var(--accent);
    border:1px solid var(--accent);
  }
  .btn-copy:hover:not(:disabled){background:var(--accent-dim)}
  .btn-copy:disabled{opacity:.25;cursor:not-allowed}

  .btn-clear{background:var(--surface2);color:var(--text-dim);border:1px solid var(--border)}
  .btn-clear:hover{background:var(--border);color:var(--text)}

  /* ── history panel ─────────────────────── */
  .history-header{
    display:flex;justify-content:space-between;align-items:center;
    margin-top:32px;margin-bottom:12px;
  }
  .history-header h2{font-size:1.05rem;color:var(--text-dim)}
  .history-header button{
    background:none;border:none;color:var(--text-muted);cursor:pointer;
    font-family:var(--font);font-size:.82rem;
  }
  .history-header button:hover{color:var(--danger)}

  .history-grid{
    display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));
    gap:10px;
  }
  .history-grid .thumb{
    position:relative;border-radius:8px;overflow:hidden;cursor:pointer;
    border:1px solid var(--border);transition:border-color .2s;
    aspect-ratio:16/10;background:var(--surface2);
  }
  .history-grid .thumb:hover{border-color:var(--accent)}
  .history-grid .thumb img{
    width:100%;height:100%;object-fit:cover;display:block;
  }
  .history-grid .thumb .badge{
    position:absolute;bottom:4px;right:4px;
    font-size:.65rem;background:rgba(0,0,0,.85);
    color:var(--text-dim);padding:1px 6px;border-radius:4px;
  }
  .empty-history{
    color:var(--text-muted);font-size:.85rem;text-align:center;padding:16px 0;
  }

  /* ── footer ────────────────────────────── */
  .footer{
    margin-top:28px;font-size:.78rem;color:var(--text-muted);text-align:center;
  }

  /* ── drag-over overlay ─────────────────── */
  .drag-overlay{
    display:none;position:fixed;inset:0;z-index:100;
    background:rgba(0,0,0,.92);
    justify-content:center;align-items:center;
    color:var(--accent);font-size:1.4rem;
    font-family:var(--font);
  }
  .drag-overlay.visible{display:flex}

  /* ── scrollbar ─────────────────────────── */
  ::-webkit-scrollbar{width:6px}
  ::-webkit-scrollbar-track{background:var(--bg)}
  ::-webkit-scrollbar-thumb{background:var(--border);border-radius:3px}
</style>
</head>
<body>

<!-- drag-drop overlay -->
<div class="drag-overlay" id="dragOverlay">Drop image file here</div>

<div class="header">
  <h1>CLPIX</h1>
  <p>Press <kbd>Ctrl</kbd> + <kbd>V</kbd> to paste your screenshot</p>
  <div class="features">
    <span>Secure</span>
    <span>Lossless PNG</span>
    <span>4K Quality</span>
    <span>100% Client-Side</span>
    <span>No Upload</span>
  </div>
</div>

<div class="card">
  <!-- paste zone -->
  <div class="paste-area" id="pasteArea">
    <div>
      <span class="paste-hint-icon">&#128247;</span>
      <span id="pasteHint">Press <strong>Ctrl&nbsp;+&nbsp;V</strong> to paste your screenshot</span>
    </div>
  </div>

  <!-- image metadata -->
  <div class="meta-bar" id="metaBar" style="display:none">
    <span id="metaDims"></span>
    <span id="metaSize"></span>
    <span id="metaType">PNG</span>
  </div>

  <!-- toast -->
  <p class="toast" id="toast"></p>

  <!-- controls -->
  <div class="controls">
    <input type="text" id="filename" placeholder="Filename (auto-generates timestamp if empty)" maxlength="200">
    <button class="btn btn-download" id="downloadBtn" disabled>&#11015; Download PNG</button>
    <button class="btn btn-copy" id="copyBtn" disabled>&#128203; Copy</button>
    <button class="btn btn-clear" id="clearBtn">&#10060; Clear</button>
  </div>

  <!-- history -->
  <div class="history-header">
    <h2>&#128467;&#65039; Session History</h2>
    <button id="clearHistoryBtn">Clear history</button>
  </div>
  <div class="history-grid" id="historyGrid">
    <p class="empty-history" id="emptyHistory">No screenshots yet</p>
  </div>
</div>

<p class="footer">PNG &bull; Lossless &bull; 4K Quality &bull; 100 % client-side</p>

<!-- ──────────────────────────────────────── -->
<script>
(function(){
  "use strict";

  /* ── DOM refs ──────────────────────────── */
  const pasteArea     = document.getElementById('pasteArea');
  const toast         = document.getElementById('toast');
  const filenameIn    = document.getElementById('filename');
  const downloadBtn   = document.getElementById('downloadBtn');
  const copyBtn       = document.getElementById('copyBtn');
  const clearBtn      = document.getElementById('clearBtn');
  const metaBar       = document.getElementById('metaBar');
  const metaDims      = document.getElementById('metaDims');
  const metaSize      = document.getElementById('metaSize');
  const historyGrid   = document.getElementById('historyGrid');
  const emptyHistory  = document.getElementById('emptyHistory');
  const clearHistBtn  = document.getElementById('clearHistoryBtn');
  const dragOverlay   = document.getElementById('dragOverlay');

  let currentBlob = null;
  let originalW = 0, originalH = 0;
  let history = [];           /* {blob, url, w, h, ts} */
  const MAX_HISTORY = 20;

  /* ── helpers ───────────────────────────── */
  function tsFilename(){
    const d = new Date();
    const p = n => String(n).padStart(2,'0');
    return 'screenshot_'+d.getFullYear()+p(d.getMonth()+1)+p(d.getDate())
           +'_'+p(d.getHours())+p(d.getMinutes())+p(d.getSeconds())+'.png';
  }

  function fmtBytes(b){
    if(b<1024) return b+' B';
    if(b<1048576) return (b/1024).toFixed(1)+' KB';
    return (b/1048576).toFixed(2)+' MB';
  }

  function showToast(msg,type){
    toast.textContent=msg;
    toast.className='toast '+(type||'');
    if(type==='ok'){setTimeout(()=>{if(toast.textContent===msg) toast.textContent='';},3000);}
  }

  /* ── 4K target ─────────────────────────── */
  const TARGET_4K_W = 3840;
  const TARGET_4K_H = 2160;

  /* ── render preview (4K-upscaled download) ── */
  function renderImage(blob){
    currentBlob = blob;
    const url = URL.createObjectURL(blob);
    const img = new Image();
    img.onload = function(){
      originalW = img.naturalWidth;
      originalH = img.naturalHeight;

      /* Compute output size: upscale to 4K if smaller, keep original if already >= 4K */
      let outW = originalW, outH = originalH;
      if(originalW < TARGET_4K_W || originalH < TARGET_4K_H){
        const scaleW = TARGET_4K_W / originalW;
        const scaleH = TARGET_4K_H / originalH;
        const scale  = Math.max(scaleW, scaleH);
        if(scale > 1){
          outW = Math.round(originalW * scale);
          outH = Math.round(originalH * scale);
        }
      }

      /* Lossless PNG at 4K (or original if larger) via off-screen canvas */
      const c = document.createElement('canvas');
      c.width = outW;
      c.height = outH;
      const ctx = c.getContext('2d');
      ctx.imageSmoothingEnabled = true;
      ctx.imageSmoothingQuality = 'high';
      ctx.drawImage(img, 0, 0, outW, outH);
      c.toBlob(function(pngBlob){
        currentBlob = pngBlob;

        /* preview */
        const preview = document.createElement('img');
        preview.src = url;
        preview.alt = 'Screenshot preview';
        pasteArea.innerHTML = '';
        pasteArea.classList.add('has-image');
        pasteArea.appendChild(preview);

        /* meta */
        const label = (outW !== originalW || outH !== originalH)
          ? originalW + ' \u00d7 ' + originalH + ' \u2192 ' + outW + ' \u00d7 ' + outH + ' (4K)'
          : outW + ' \u00d7 ' + outH + ' px';
        metaDims.textContent = label;
        metaSize.textContent = fmtBytes(pngBlob.size);
        metaBar.style.display = 'flex';

        downloadBtn.disabled = false;
        copyBtn.disabled = false;
        const msg = (outW !== originalW || outH !== originalH)
          ? 'Screenshot ready \u2014 upscaled to ' + outW + '\u00d7' + outH + ' (4K)'
          : 'Screenshot ready \u2014 ' + outW + '\u00d7' + outH + ' full resolution';
        showToast(msg,'ok');

        /* add to session history */
        addHistory(pngBlob, url, outW, outH);
      },'image/png');
    };
    img.onerror = function(){
      showToast('Failed to load pasted image.','warn');
      URL.revokeObjectURL(url);
    };
    img.src = url;
  }

  /* ── paste handler ─────────────────────── */
  document.addEventListener('paste', function(e){
    const items = (e.clipboardData || window.clipboardData).items;
    let found = null;
    for(let i=0;i<items.length;i++){
      if(items[i].type.indexOf('image')!==-1){found=items[i];break;}
    }
    if(!found){showToast('No image detected in clipboard.','warn');return;}
    const blob = found.getAsFile();
    if(!blob){showToast('Could not read clipboard image.','warn');return;}
    renderImage(blob);
  });

  /* ── drag & drop handler ───────────────── */
  let dragCounter = 0;
  document.addEventListener('dragenter',function(e){
    e.preventDefault();dragCounter++;dragOverlay.classList.add('visible');
  });
  document.addEventListener('dragleave',function(e){
    e.preventDefault();dragCounter--;if(dragCounter<=0){dragCounter=0;dragOverlay.classList.remove('visible');}
  });
  document.addEventListener('dragover',function(e){e.preventDefault();});
  document.addEventListener('drop',function(e){
    e.preventDefault();dragCounter=0;dragOverlay.classList.remove('visible');
    const files = e.dataTransfer.files;
    if(!files.length){showToast('No file detected.','warn');return;}
    const f = files[0];
    if(!f.type.startsWith('image/')){showToast('Dropped file is not an image.','warn');return;}
    renderImage(f);
  });

  /* ── download (full resolution PNG) ────── */
  downloadBtn.addEventListener('click', function(){
    if(!currentBlob) return;
    let name = filenameIn.value.trim();
    if(!name) name = tsFilename();
    if(!name.toLowerCase().endsWith('.png')) name += '.png';
    const a = document.createElement('a');
    a.href = URL.createObjectURL(currentBlob);
    a.download = name;
    document.body.appendChild(a);a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(a.href);
    showToast('Downloaded: ' + name + ' (' + originalW + '\u00d7' + originalH + ')','ok');
  });

  /* ── copy to clipboard ─────────────────── */
  copyBtn.addEventListener('click', async function(){
    if(!currentBlob) return;
    try{
      await navigator.clipboard.write([
        new ClipboardItem({'image/png': currentBlob})
      ]);
      showToast('Copied to clipboard!','ok');
    }catch(err){
      showToast('Copy failed \u2014 browser may not support ClipboardItem.','warn');
    }
  });

  /* ── clear ─────────────────────────────── */
  clearBtn.addEventListener('click', function(){
    currentBlob = null;
    originalW = 0; originalH = 0;
    pasteArea.classList.remove('has-image');
    pasteArea.innerHTML = '<div><span class="paste-hint-icon">&#128247;</span>'
      +'<span id="pasteHint">Press <strong>Ctrl&nbsp;+&nbsp;V</strong> to paste your screenshot</span></div>';
    downloadBtn.disabled = true;
    copyBtn.disabled = true;
    filenameIn.value = '';
    metaBar.style.display = 'none';
    toast.textContent = '';
  });

  /* ── session history ───────────────────── */
  function addHistory(blob, url, w, h){
    if(history.length >= MAX_HISTORY){
      const old = history.shift();
      URL.revokeObjectURL(old.url);
    }
    const entry = {blob, url, w, h, ts: new Date()};
    history.push(entry);
    renderHistory();
  }

  function renderHistory(){
    historyGrid.innerHTML = '';
    if(!history.length){
      historyGrid.appendChild(emptyHistory);
      emptyHistory.style.display='';
      return;
    }
    emptyHistory.style.display='none';
    history.slice().reverse().forEach(function(e,i){
      const div = document.createElement('div');
      div.className='thumb';
      div.title = e.w+'\u00d7'+e.h+' \u2014 click to restore';
      const img = document.createElement('img');
      img.src = e.url;
      const badge = document.createElement('span');
      badge.className='badge';
      badge.textContent = e.w+'\u00d7'+e.h;
      div.appendChild(img);
      div.appendChild(badge);
      div.addEventListener('click',function(){
        renderImage(e.blob);
      });
      historyGrid.appendChild(div);
    });
  }

  clearHistBtn.addEventListener('click',function(){
    history.forEach(function(e){URL.revokeObjectURL(e.url);});
    history=[];
    renderHistory();
  });

  /* ── keyboard visual feedback ──────────── */
  document.addEventListener('keydown',function(e){
    if((e.ctrlKey||e.metaKey)&&e.key==='v') pasteArea.classList.add('active');
  });
  document.addEventListener('keyup',function(){pasteArea.classList.remove('active');});

})();
</script>
</body>
</html>
"""

# ──────────────────────────────────────────────
# Routes (on the blueprint)
# ──────────────────────────────────────────────
@clpix_bp.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@clpix_bp.route("/health")
def health():
    return jsonify(status="ok")


# ──────────────────────────────────────────────
# Application factory
# ──────────────────────────────────────────────
def create_app():
    """Create and configure the Flask application."""
    application = Flask(__name__)
    application.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50 MB
    application.register_blueprint(clpix_bp)
    return application


# Module-level app instance so WSGI servers can import  app:app
app = create_app()

# ──────────────────────────────────────────────
# Application startup (local development)
# ──────────────────────────────────────────────
if __name__ == "__main__":
    production = "--production" in sys.argv

    if production:
        try:
            from waitress import serve
        except ImportError:
            log.error("Install waitress for production mode:  pip install waitress")
            sys.exit(1)
        port = int(os.environ.get("PORT", 5000))
        log.info("Starting production server (waitress) on 0.0.0.0:%s", port)
        serve(app, host="0.0.0.0", port=port, threads=4)
    else:
        log.info("Starting development server on http://127.0.0.1:5000")
        app.run(host="127.0.0.1", port=5000, debug=True)
