INDEX_HTML = """<!DOCTYPE html>
<html lang="en" style="color-scheme:dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<meta name="theme-color" content="#09090b">
<title>Code Debugger — AI Debug Agent</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600;14..32,700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{margin:0;padding:0;box-sizing:border-box}
:root{--bg:#09090b;--surface:#111113;--elevated:#1a1a1e;--border:#27272a;--text:#fafafa;--secondary:#a1a1aa;--muted:#52525b;--accent:#10b981;--accent-dim:rgba(16,185,129,0.08);--accent-glow:rgba(16,185,129,0.12);--accent-b:rgba(16,185,129,0.06);--danger:#ef4444;--font:'Inter',sans-serif;--mono:'JetBrains Mono',monospace;--radius:14px;--sm:8px;--ease:0.2s cubic-bezier(0.16,1,0.3,1)}
body{font-family:var(--font);background:var(--bg);color:var(--text);min-height:100vh;font-size:14px;line-height:1.6;-webkit-font-smoothing:antialiased;display:flex;flex-direction:column;position:relative;overflow-x:hidden}
body::before{content:'';position:fixed;inset:0;background-image:radial-gradient(ellipse at 50% 0%,rgba(16,185,129,0.03) 0%,transparent 60%),repeating-linear-gradient(0deg,transparent,transparent 40px,rgba(255,255,255,0.008) 40px,rgba(255,255,255,0.008) 41px),repeating-linear-gradient(90deg,transparent,transparent 40px,rgba(255,255,255,0.008) 40px,rgba(255,255,255,0.008) 41px);pointer-events:none;z-index:0}
::selection{background:var(--accent);color:#09090b}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:6px}
.container{max-width:720px;margin:0 auto;padding:48px 24px 32px;width:100%;flex:1;position:relative;z-index:1}
header{display:flex;align-items:center;justify-content:space-between;margin-bottom:40px}
.header-left{display:flex;align-items:center;gap:12px}
.logo-icon{width:36px;height:36px;border-radius:10px;background:linear-gradient(135deg,var(--accent),rgba(16,185,129,0.6));display:flex;align-items:center;justify-content:center;font-size:14px;color:#09090b;font-weight:700;font-family:var(--mono)}
.logo-text{font-size:1.05rem;font-weight:600;letter-spacing:-0.02em}
.header-right{display:flex;align-items:center;gap:10px}
.header-right a{padding:7px 14px;border:1px solid var(--border);border-radius:8px;font-size:0.65rem;color:var(--muted);text-decoration:none;transition:all var(--ease);font-weight:500}
.header-right a:hover{color:var(--accent);border-color:var(--accent);background:var(--accent-b)}
.input-shell{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);transition:border-color 0.3s ease,box-shadow 0.3s ease}
.input-shell:focus-within{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent-dim),0 0 30px var(--accent-glow)}
.input-shell .prompt{display:flex;align-items:center;gap:8px;padding:14px 16px 0;font-size:0.6rem;color:var(--muted);font-family:var(--mono)}
.input-shell .prompt .caret{color:var(--accent);font-weight:600}
textarea{width:100%;background:transparent;border:none;padding:12px 16px 10px;font-family:var(--mono);font-size:0.82rem;color:var(--text);resize:vertical;min-height:80px;max-height:320px;line-height:1.6}
textarea:focus{outline:none}
textarea::placeholder{color:var(--muted)}
.input-footer{display:flex;align-items:center;justify-content:space-between;padding:4px 16px 10px}
.input-footer .hint{font-size:0.58rem;color:var(--muted);font-family:var(--mono)}
.input-footer .hint kbd{display:inline-flex;padding:1px 5px;background:var(--elevated);border:1px solid var(--border);border-radius:3px;font-family:var(--mono);font-size:0.55rem;color:var(--secondary);margin:0 2px}
.send-btn{width:32px;height:32px;border-radius:8px;border:none;background:var(--accent);color:#09090b;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:all var(--ease)}
.send-btn:hover{box-shadow:0 0 20px var(--accent-glow);transform:translateY(-1px)}
.send-btn:disabled{opacity:0.2;cursor:default;transform:none;box-shadow:none}
.send-btn svg{width:15px;height:15px}
.result-card{display:none;margin-top:16px;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);overflow:hidden}
.result-card.show{display:block;animation:rs 0.35s cubic-bezier(0.16,1,0.3,1)}
@keyframes rs{0%{opacity:0;transform:translateY(8px)}100%{opacity:1;transform:translateY(0)}}
.result-header{display:flex;align-items:center;justify-content:space-between;padding:14px 20px;border-bottom:1px solid var(--border)}
.result-header .left span{font-size:0.6rem;color:var(--muted);font-family:var(--mono)}
.result-header .right{display:flex;align-items:center;gap:8px}
.pill{display:inline-flex;align-items:center;gap:4px;padding:3px 12px;border-radius:20px;font-size:0.6rem;font-weight:600}
.pill svg{width:10px;height:10px}
.pill.pass{background:var(--accent-dim);color:var(--accent);border:1px solid rgba(16,185,129,0.25)}
.pill.fail{background:rgba(239,68,68,0.1);color:var(--danger);border:1px solid rgba(239,68,68,0.25)}
.pill.running{background:var(--accent-dim);color:var(--accent);border:1px solid rgba(16,185,129,0.25)}
.pill.running .sp{width:8px;height:8px;border:1.5px solid var(--accent);border-top-color:transparent;border-radius:50%;animation:s 0.6s linear infinite}
@keyframes s{to{transform:rotate(360deg)}}
.result-body{padding:16px 20px 20px}
.result-pre{background:var(--elevated);border:1px solid var(--border);border-radius:8px;padding:16px;font-family:var(--mono);font-size:0.68rem;line-height:1.6;white-space:pre-wrap;max-height:420px;overflow-y:auto;color:var(--secondary)}
.result-pre::-webkit-scrollbar{width:4px}
.result-pre::-webkit-scrollbar-track{background:transparent}
.result-pre::-webkit-scrollbar-thumb{background:var(--border);border-radius:2px}
.result-meta{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.result-meta span{display:inline-flex;align-items:center;gap:4px;padding:3px 10px;background:var(--elevated);border:1px solid var(--border);border-radius:6px;font-size:0.58rem;color:var(--muted);font-family:var(--mono)}
.result-meta span i{font-style:normal;color:var(--secondary);font-weight:500}
.error-box{display:none;margin-top:12px;align-items:flex-start;gap:8px;padding:10px 14px;background:rgba(239,68,68,0.08);border:1px solid rgba(239,68,68,0.2);border-radius:8px;font-size:0.68rem;color:var(--danger);font-family:var(--mono)}
.error-box.show{display:flex}
.error-box svg{width:14px;height:14px;flex-shrink:0;margin-top:1px}
.agents-strip{display:flex;align-items:center;gap:6px;margin-top:16px;padding:10px 14px;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);flex-wrap:wrap}
.agents-strip .as-label{font-size:0.55rem;color:var(--muted);text-transform:uppercase;letter-spacing:0.06em;margin-right:4px}
.agents-strip .atag{font-size:0.55rem;padding:2px 8px;background:var(--elevated);border:1px solid var(--border);border-radius:4px;color:var(--muted);font-family:var(--mono);transition:all var(--ease);animation:ta 0.35s cubic-bezier(0.16,1,0.3,1) backwards}
.agents-strip .atag:nth-child(2){animation-delay:0.03s}
.agents-strip .atag:nth-child(3){animation-delay:0.06s}
.agents-strip .atag:nth-child(4){animation-delay:0.09s}
.agents-strip .atag:nth-child(5){animation-delay:0.12s}
.agents-strip .atag:nth-child(6){animation-delay:0.15s}
.agents-strip .atag:nth-child(7){animation-delay:0.18s}
.agents-strip .atag:nth-child(8){animation-delay:0.21s}
.agents-strip .atag:nth-child(9){animation-delay:0.24s}
.agents-strip .atag:nth-child(10){animation-delay:0.27s}
.agents-strip .atag:nth-child(11){animation-delay:0.30s}
@keyframes ta{0%{opacity:0;transform:translateY(6px)}100%{opacity:1;transform:translateY(0)}}
.agents-strip .atag.active{border-color:var(--accent);color:var(--accent);background:var(--accent-dim)}
footer{margin-top:auto;padding:20px 24px;text-align:center;font-size:0.55rem;color:var(--muted);border-top:1px solid var(--border);position:relative;z-index:1}
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);border:0}
@media(max-width:640px){.container{padding:24px 14px 20px}header{margin-bottom:28px}.logo-text{font-size:0.9rem}.header-links a{font-size:0.6rem;padding:5px 10px}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:0.01ms!important;animation-iteration-count:1!important;transition-duration:0.01ms!important}}
</style>
</head>
<body>
<div class="container">
<header>
<div class="header-left">
<div class="logo-icon">{/}</div>
<div class="logo-text">Code Debugger</div>
</div>
<div class="header-right">
<a href="/infrastructure">Infrastructure</a>
<a href="/v2/">Advanced</a>
</div>
</header>
<div class="input-shell">
<div class="prompt"><span class="caret">$</span> <span>debug <span style="color:var(--muted)">&lt;paste trace&gt;</span></span></div>
<textarea id="input" rows="3" placeholder="Paste stack trace here..." autocomplete="off" spellcheck="false"></textarea>
<div class="input-footer">
<span class="hint"><kbd>Ctrl</kbd> + <kbd>Enter</kbd> to debug</span>
<button class="send-btn" id="sendBtn" aria-label="Debug">
<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="M12 15l-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/><path d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0"/><path d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5"/></svg>
</button>
</div>
</div>
<div class="error-box" id="errorBox"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg><span id="errorText"></span></div>
<div class="result-card" id="resultCard">
<div class="result-header">
<div class="left"><span>// report</span></div>
<div class="right"><span class="pill running" id="statusPill"><span class="sp"></span> Analyzing</span></div>
</div>
<div class="result-body">
<pre class="result-pre" id="resultPre"></pre>
<div class="result-meta" id="resultMeta"></div>
</div>
</div>
<div class="agents-strip"><span class="as-label">agents</span><span class="atag">trace</span><span class="atag">deps</span><span class="atag">runtime</span><span class="atag">dataflow</span><span class="atag">fix</span><span class="atag">validate</span><span class="atag">regression</span><span class="atag">security</span><span class="atag">perf</span><span class="atag">refactor</span></div>
</div>
<footer>code debugger &middot; multi-agent debugging system</footer>
<script>
const input=document.getElementById('input'),sendBtn=document.getElementById('sendBtn'),errorBox=document.getElementById('errorBox'),errorText=document.getElementById('errorText'),resultCard=document.getElementById('resultCard'),resultPre=document.getElementById('resultPre'),resultMeta=document.getElementById('resultMeta'),statusPill=document.getElementById('statusPill');
function autoResize(){input.style.height='auto';input.style.height=Math.min(input.scrollHeight,320)+'px'}
input.addEventListener('input',autoResize);
sendBtn.addEventListener('click',debug);
input.addEventListener('keydown',e=>{if(e.key==='Enter'&&(e.metaKey||e.ctrlKey)){e.preventDefault();debug()}});
async function debug(){
const text=input.value.trim();if(!text)return;
sendBtn.disabled=true;errorBox.classList.remove('show');resultCard.classList.remove('show');resultPre.textContent='';resultMeta.textContent='';
try{
const r=await fetch('/debug',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({error_trace:text,failing_file:'',failing_line:null})});
const d=await r.json();
if(d.success){
statusPill.className='pill '+(d.validation_passed?'pass':'fail');
statusPill.innerHTML=(d.validation_passed?'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg> PASS':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg> FAIL');
resultPre.textContent=d.final_report||'No report generated.';
                const meta=[];
                if(d.agents_used)meta.push('<span>agents <i>'+d.agents_used.length+'</i></span>');
                if(d.validation_passed!==undefined)meta.push('<span>status <i>'+(d.validation_passed?'pass':'fail')+'</i></span>');
                resultMeta.innerHTML=meta.join('');
resultCard.classList.add('show');resultCard.scrollIntoView({behavior:'smooth',block:'nearest'})
}else{errorText.textContent=d.error||'Debugging failed';errorBox.classList.add('show')}
}catch(e){errorText.textContent='Connection error';errorBox.classList.add('show')}
finally{sendBtn.disabled=false;input.focus()}}
</script>
</body>
</html>"""

INFRASTRUCTURE_HTML = """<!DOCTYPE html>
<html lang="en" style="color-scheme:dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<meta name="theme-color" content="#09090b">
<title>Infrastructure — Multi-Agent Management</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600;14..32,700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{margin:0;padding:0;box-sizing:border-box}
:root{--bg:#09090b;--surface:#111113;--elevated:#1a1a1e;--border:#27272a;--text:#fafafa;--secondary:#a1a1aa;--muted:#52525b;--accent:#10b981;--accent-dim:rgba(16,185,129,0.08);--accent-glow:rgba(16,185,129,0.12);--accent-b:rgba(16,185,129,0.06);--danger:#ef4444;--danger-dim:rgba(239,68,68,0.08);--warning:#f59e0b;--info:#06b6d4;--font:'Inter',sans-serif;--mono:'JetBrains Mono',monospace;--radius:14px;--sm:8px;--ease:0.2s cubic-bezier(0.16,1,0.3,1)}
body{font-family:var(--font);background:var(--bg);color:var(--text);min-height:100vh;font-size:14px;line-height:1.6;-webkit-font-smoothing:antialiased;padding:0;position:relative;overflow-x:hidden}
body::before{content:'';position:fixed;inset:0;background:radial-gradient(ellipse at 50% 0%,rgba(16,185,129,0.025) 0%,transparent 60%),radial-gradient(ellipse at 100% 100%,rgba(6,182,212,0.015) 0%,transparent 50%);pointer-events:none;z-index:0}
::selection{background:var(--accent);color:#09090b}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:6px}
.container{max-width:1000px;margin:0 auto;padding:48px 28px 32px;position:relative;z-index:1}
nav{display:flex;align-items:center;justify-content:space-between;margin-bottom:44px}
.nav-left{display:flex;align-items:center;gap:12px}
.nav-icon{width:36px;height:36px;border-radius:10px;background:linear-gradient(135deg,var(--accent),rgba(16,185,129,0.6));display:flex;align-items:center;justify-content:center;font-size:13px;color:#09090b;font-weight:700;font-family:var(--mono)}
.nav-text{font-size:1.05rem;font-weight:600;letter-spacing:-0.02em}
.nav-links{display:flex;gap:10px}
.nav-links a{padding:7px 14px;border:1px solid var(--border);border-radius:8px;font-size:0.65rem;color:var(--muted);text-decoration:none;transition:all var(--ease);font-weight:500}
.nav-links a:hover{color:var(--accent);border-color:var(--accent);background:var(--accent-b)}
.page-header{margin-bottom:28px}
.page-header h1{font-size:1.2rem;font-weight:600;letter-spacing:-0.01em;margin-bottom:4px}
.page-header h1 span{color:var(--accent)}
.page-header p{font-size:0.68rem;color:var(--muted);font-family:var(--mono)}
.agent-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin-bottom:20px}
.agent-card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);overflow:hidden;transition:all var(--ease);cursor:pointer}
.agent-card:hover{border-color:rgba(16,185,129,0.3);transform:translateY(-2px);box-shadow:0 8px 30px rgba(0,0,0,0.2)}
.agent-card.selected{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent-dim),0 8px 30px rgba(0,0,0,0.2)}
.agent-card-head{display:flex;align-items:center;gap:12px;padding:16px 18px;border-bottom:1px solid var(--border)}
.agent-card-icon{width:32px;height:32px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:13px;flex-shrink:0}
.agent-card-icon.green{background:var(--accent-dim);color:var(--accent)}
.agent-card-icon.blue{background:rgba(6,182,212,0.1);color:var(--info)}
.agent-card-icon.amber{background:rgba(245,158,11,0.1);color:var(--warning)}
.agent-card-icon.red{background:var(--danger-dim);color:var(--danger)}
.agent-card-info{min-width:0}
.agent-card-info .name{font-size:0.78rem;font-weight:600;color:var(--text);letter-spacing:-0.01em}
.agent-card-info .role{font-size:0.6rem;color:var(--muted);margin-top:1px}
.agent-card-body{padding:14px 18px}
.agent-card-body .desc{font-size:0.62rem;color:var(--secondary);line-height:1.5;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.agent-card-body .tools{margin-top:8px;display:flex;gap:4px;flex-wrap:wrap}
.agent-card-body .tools span{font-size:0.5rem;padding:1px 6px;background:var(--elevated);border:1px solid var(--border);border-radius:3px;color:var(--muted);font-family:var(--mono)}
.action-bar{display:flex;align-items:center;gap:10px;margin-bottom:20px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:7px;padding:13px 20px;border:none;border-radius:8px;font-family:var(--font);font-size:0.72rem;font-weight:600;cursor:pointer;transition:all var(--ease);min-height:44px}
.btn svg{width:14px;height:14px}
.btn-primary{background:var(--accent);color:#09090b}
.btn-primary:hover{box-shadow:0 0 24px var(--accent-glow);transform:translateY(-1px)}
.btn-primary:active{transform:translateY(0)}
.btn-primary:disabled{opacity:0.25;cursor:default;transform:none;box-shadow:none}
.btn-secondary{background:var(--elevated);color:var(--secondary);border:1px solid var(--border)}
.btn-secondary:hover{border-color:var(--accent);color:var(--accent);background:var(--accent-b)}
.btn-secondary:disabled{opacity:0.25;cursor:default}
.agent-select{background:var(--elevated);color:var(--text);border:1px solid var(--border);border-radius:8px;padding:0 14px;font-family:var(--font);font-size:0.72rem;font-weight:500;cursor:pointer;transition:all var(--ease);min-width:180px;height:44px;-webkit-appearance:none;appearance:none;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' fill='none'%3E%3Cpath d='M1 1l4 4 4-4' stroke='%23a1a1aa' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 12px center;padding-right:32px}
.agent-select:hover{border-color:var(--accent)}
.agent-select:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 2px var(--accent-dim)}
.result-panel{display:none;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);overflow:hidden;margin-bottom:14px}
.result-panel.show{display:block;animation:rp 0.35s cubic-bezier(0.16,1,0.3,1)}
@keyframes rp{0%{opacity:0;transform:translateY(8px)}100%{opacity:1;transform:translateY(0)}}
.result-panel-head{display:flex;align-items:center;justify-content:space-between;padding:14px 18px;border-bottom:1px solid var(--border)}
.result-panel-head .left{display:flex;align-items:center;gap:8px}
.result-panel-head .left .rp-label{font-size:0.6rem;color:var(--muted);font-family:var(--mono)}
.result-panel-head .left .rp-agent{font-size:0.68rem;font-weight:600;color:var(--accent)}
.result-panel-head .right{display:flex;align-items:center;gap:8px}
.result-panel-head .right .dur{font-size:0.58rem;color:var(--muted);font-family:var(--mono)}
.status-badge{display:inline-flex;align-items:center;gap:4px;padding:2px 8px;border-radius:10px;font-size:0.55rem;font-weight:600}
.status-badge.success{background:var(--accent-dim);color:var(--accent)}
.status-badge.error{background:var(--danger-dim);color:var(--danger)}
.status-badge.running{background:var(--accent-dim);color:var(--accent)}
.status-badge.running .sp{width:6px;height:6px;border:1.5px solid var(--accent);border-top-color:transparent;border-radius:50%;animation:s 0.6s linear infinite}
@keyframes s{to{transform:rotate(360deg)}}
.result-panel-body{padding:14px 18px 18px;max-height:400px;overflow-y:auto}
.result-panel-body::-webkit-scrollbar{width:4px}
.result-panel-body::-webkit-scrollbar-track{background:transparent}
.result-panel-body::-webkit-scrollbar-thumb{background:var(--border);border-radius:2px}
.result-pre{background:var(--elevated);border:1px solid var(--border);border-radius:8px;padding:14px;font-family:var(--mono);font-size:0.65rem;line-height:1.5;white-space:pre-wrap;color:var(--secondary)}
.full-audit-results{display:none;flex-direction:column;gap:10px;margin-bottom:14px}
.full-audit-results.show{display:flex}
.audit-item{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:12px 16px;display:flex;align-items:center;gap:12px;transition:all var(--ease)}
.audit-item:hover{border-color:rgba(16,185,129,0.2)}
.audit-item .ai-icon{width:24px;height:24px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:10px;flex-shrink:0;color:#09090b}
.audit-item .ai-icon.done{background:var(--accent)}
.audit-item .ai-icon.fail{background:var(--danger)}
.audit-item .ai-icon.pending{background:var(--elevated);border:1px solid var(--border);color:var(--muted)}
.audit-item .ai-icon.running{background:var(--accent-dim);color:var(--accent);animation:pu 1s ease-in-out infinite}
@keyframes pu{0%,100%{opacity:1}50%{opacity:0.4}}
.audit-item .ai-name{font-size:0.72rem;font-weight:500;color:var(--text);flex:1}
.audit-item .ai-status{font-size:0.58rem;color:var(--muted);font-family:var(--mono)}
footer{margin-top:24px;padding:20px 24px;text-align:center;font-size:0.55rem;color:var(--muted);border-top:1px solid var(--border)}
@media(max-width:768px){.container{padding:28px 14px 20px}nav{margin-bottom:28px}.action-bar{flex-wrap:wrap}.agent-select{min-width:100%}.btn{padding:8px 14px;font-size:0.68rem}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:0.01ms!important;animation-iteration-count:1!important;transition-duration:0.01ms!important}}
</style>
</head>
<body>
<div class="container">
<nav>
<div class="nav-left">
<div class="nav-icon">{ }</div>
<div class="nav-text">Infrastructure</div>
</div>
<div class="nav-links">
<a href="/">Debugger</a>
</div>
</nav>
<div class="page-header">
<h1>infrastructure <span>management</span></h1>
<p>5 specialized agents &middot; system health &middot; security &middot; performance &middot; cost &middot; incident response</p>
</div>
<div class="action-bar">
<select id="agentSelect" class="agent-select" aria-label="Select infrastructure agent">
<option value="infrastructure">Infrastructure Analyzer</option>
<option value="security">Security Auditor</option>
<option value="performance">Performance Optimizer</option>
<option value="cost">Cost Manager</option>
<option value="incident">Incident Responder</option>
</select>
<button class="btn btn-primary" id="runBtn"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="5 3 19 12 5 21 5 3"/></svg> Run Selected</button>
<button class="btn btn-secondary" id="auditBtn"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg> Full Audit</button>
</div>
<div class="result-panel" id="resultPanel">
<div class="result-panel-head">
<div class="left"><span class="rp-label">//</span> <span class="rp-agent" id="rpAgent">Select an agent</span></div>
<div class="right"><span class="dur" id="rpDuration"></span></div>
</div>
<div class="result-panel-body"><pre class="result-pre" id="rpOutput">Select an agent and click Run, or run a Full Audit.</pre></div>
</div>
<footer>// infrastructure management &middot; 5 agents &middot; openai agents sdk</footer>
</div>
<script>
const runBtn=document.getElementById('runBtn'),auditBtn=document.getElementById('auditBtn'),resultPanel=document.getElementById('resultPanel'),rpOutput=document.getElementById('rpOutput'),rpAgent=document.getElementById('rpAgent'),rpDuration=document.getElementById('rpDuration');
const currentAgent=function(){const s=document.getElementById('agentSelect');return s?s.value:'infrastructure'};
runBtn.addEventListener('click',()=>runAgent(currentAgent()));
auditBtn.addEventListener('click',runFullAudit);
async function runAgent(agent){
const names={infrastructure:'Infrastructure Analyzer',security:'Security Auditor',performance:'Performance Optimizer',cost:'Cost Manager',incident:'Incident Responder'};
runBtn.disabled=true;auditBtn.disabled=true;
rpAgent.textContent=names[agent]||agent;rpDuration.textContent='';rpOutput.textContent='Running...';resultPanel.classList.add('show');
const start=performance.now();
try{const r=await fetch('/api/infrastructure/'+agent,{method:'POST'});const d=await r.json();const e=((performance.now()-start)/1000).toFixed(1)+'s';rpDuration.textContent=e;rpOutput.textContent=d.success?JSON.stringify(d.result?.output||d.result||d,null,2):'Error: '+(d.error||'')}
catch(e){rpDuration.textContent=((performance.now()-start)/1000).toFixed(1)+'s';rpOutput.textContent='Error: '+e.message}
finally{runBtn.disabled=false;auditBtn.disabled=false}}
async function runFullAudit(){runBtn.disabled=true;auditBtn.disabled=true;resultPanel.classList.remove('show');rpOutput.textContent='Running all agents...';rpAgent.textContent='Full Audit';rpDuration.textContent='';resultPanel.classList.add('show');const a=['infrastructure','security','performance','cost','incident'];const n={infrastructure:'Infrastructure Analyzer',security:'Security Auditor',performance:'Performance Optimizer',cost:'Cost Manager',incident:'Incident Responder'};let r='';for(const ag of a){r+='=== '+n[ag]+' ===\\n';const s=performance.now();try{const x=await fetch('/api/infrastructure/'+ag,{method:'POST'});const d=await x.json();const e=((performance.now()-s)/1000).toFixed(1)+'s';r+=d.success?JSON.stringify(d.result?.output||d.result||d,null,2):'Error: '+(d.error||'');r+='\\n['+e+']\\n\\n'}catch(e){r+='Error: '+e.message+'\\n\\n'}}rpOutput.textContent=r;runBtn.disabled=false;auditBtn.disabled=false}
</script>
</body>
</html>"""
