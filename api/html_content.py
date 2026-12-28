"""Static HTML pages served by the V1 Flask app.

Generated from public/index.html — edit public/index.html and sync this file.
"""

INDEX_HTML = r"""<!DOCTYPE html>
<html lang="en" style="color-scheme:dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<meta name="theme-color" content="#09090b">
<title>Code Debugger — AI Debug &amp; Infrastructure Platform</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600;14..32,700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{margin:0;padding:0;box-sizing:border-box}
:root{
  --bg:#09090b;--surface:#101012;--surface-2:#141417;--elevated:#1a1a1e;--border:#232327;--border-strong:#303036;
  --text:#f4f4f5;--secondary:#a1a1aa;--muted:#71717a;--dim:#52525b;
  --accent:#10b981;--accent-strong:#34d399;--accent-dim:rgba(16,185,129,.09);--accent-b:rgba(16,185,129,.06);--accent-glow:rgba(16,185,129,.16);
  --danger:#ef4444;--danger-dim:rgba(239,68,68,.09);--warning:#f59e0b;--warning-dim:rgba(245,158,11,.1);--info:#22d3ee;--info-dim:rgba(34,211,238,.1);--violet:#a78bfa;
  --font:'Inter',system-ui,sans-serif;--mono:'JetBrains Mono',ui-monospace,monospace;
  --radius:14px;--sm:9px;--ease:.18s cubic-bezier(.16,1,.3,1);
}
html,body{height:100%}
body{font-family:var(--font);background:var(--bg);color:var(--text);font-size:16px;line-height:1.65;-webkit-font-smoothing:antialiased;display:flex;flex-direction:column;min-height:100vh;overflow-x:hidden}
body::before{content:'';position:fixed;inset:0;pointer-events:none;z-index:0;background:
  radial-gradient(1000px 420px at 50% -140px,rgba(16,185,129,.075),transparent 70%),
  radial-gradient(800px 400px at 100% 100%,rgba(34,211,238,.035),transparent 70%)}
::selection{background:var(--accent);color:#052e1c}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:6px}
a{color:inherit}
button{font-family:inherit}
::-webkit-scrollbar{width:9px;height:9px}
::-webkit-scrollbar-track{background:transparent}
::-webkit-scrollbar-thumb{background:#2a2a30;border-radius:6px;border:2px solid var(--bg)}
::-webkit-scrollbar-thumb:hover{background:#3a3a43}

/* top bar */
.topbar{position:sticky;top:0;z-index:50;background:rgba(9,9,11,.82);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border-bottom:1px solid var(--border)}
.topbar-inner{max-width:1320px;margin:0 auto;padding:16px 28px;display:flex;align-items:center;gap:26px}
.brand{display:flex;align-items:center;gap:12px;text-decoration:none;flex-shrink:0}
.brand-icon{width:42px;height:42px;border-radius:12px;background:linear-gradient(135deg,#10b981,#059669);display:grid;place-items:center;font-family:var(--mono);font-weight:700;font-size:15px;color:#04261a;box-shadow:0 0 0 1px rgba(16,185,129,.35),0 6px 18px rgba(16,185,129,.18)}
.brand-text{font-weight:650;font-size:1.28rem;letter-spacing:-.02em;line-height:1.1}
.brand-sub{font-family:var(--mono);font-size:.72rem;color:var(--muted);letter-spacing:.08em;text-transform:uppercase;display:block;margin-top:2px}
.nav{display:flex;align-items:center;gap:4px;margin-left:4px;overflow-x:auto;scrollbar-width:none}
.nav::-webkit-scrollbar{display:none}
.nav-btn{display:inline-flex;align-items:center;gap:8px;border:1px solid transparent;background:transparent;color:var(--secondary);padding:10px 16px;border-radius:10px;font-size:.96rem;font-weight:500;cursor:pointer;white-space:nowrap;transition:all var(--ease)}
.nav-btn svg{width:17px;height:17px;opacity:.75}
.nav-btn:hover{color:var(--text);background:var(--surface-2)}
.nav-btn.active{color:var(--accent-strong);background:var(--accent-dim);border-color:rgba(16,185,129,.22)}
.nav-btn.active svg{opacity:1}
.topbar-right{margin-left:auto;display:flex;align-items:center;gap:12px;flex-shrink:0}
.health-chip{display:inline-flex;align-items:center;gap:7px;font-family:var(--mono);font-size:.8rem;color:var(--muted);padding:7px 14px;border:1px solid var(--border);border-radius:99px;background:var(--surface)}
.health-chip .dot{width:8px;height:8px;border-radius:50%;background:var(--dim)}
.health-chip.ok .dot{background:var(--accent);box-shadow:0 0 8px var(--accent)}
.health-chip.bad .dot{background:var(--danger);box-shadow:0 0 8px var(--danger)}
.ghost-link{font-size:.88rem;color:var(--muted);text-decoration:none;padding:9px 15px;border:1px solid var(--border);border-radius:10px;transition:all var(--ease);white-space:nowrap}
.ghost-link:hover{color:var(--accent-strong);border-color:rgba(16,185,129,.4);background:var(--accent-b)}

/* layout */
.main{flex:1;width:100%;max-width:1320px;margin:0 auto;padding:42px 28px 56px;position:relative;z-index:1}
.view{display:none;animation:viewIn .28s cubic-bezier(.16,1,.3,1)}
.view.active{display:block}
@keyframes viewIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
.page-head{margin-bottom:30px}
.page-head h1{font-size:1.95rem;font-weight:650;letter-spacing:-.025em;display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.page-head h1 .tag{font-family:var(--mono);font-size:.8rem;font-weight:500;letter-spacing:.08em;text-transform:uppercase;color:var(--accent-strong);background:var(--accent-dim);border:1px solid rgba(16,185,129,.22);border-radius:99px;padding:3px 9px}
.page-head p{color:var(--muted);font-size:1.02rem;margin-top:8px;max-width:760px;line-height:1.6}
.grid{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:24px;align-items:start}
.stack{display:flex;flex-direction:column;gap:20px;min-width:0}
@media(max-width:960px){.grid{grid-template-columns:1fr}}

/* cards */
.card{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);overflow:hidden;transition:border-color var(--ease)}
.card-head{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:15px 22px;border-bottom:1px solid var(--border);flex-wrap:wrap}
.card-title{display:flex;align-items:center;gap:8px;font-family:var(--mono);font-size:.84rem;letter-spacing:.07em;text-transform:uppercase;color:var(--muted)}
.card-title .accent{color:var(--accent)}
.card-body{padding:22px}

/* inputs */
textarea,input[type=text],input[type=number],select{font-family:var(--mono);font-size:1.04rem;color:var(--text);background:var(--surface-2);border:1px solid var(--border);border-radius:10px;padding:13px 15px;transition:border-color var(--ease),box-shadow var(--ease)}
textarea{width:100%;resize:vertical;line-height:1.65;min-height:150px;max-height:520px}
textarea:focus,input:focus,select:focus{outline:none;border-color:var(--accent);box-shadow:0 0 0 3px var(--accent-dim)}
textarea::placeholder,input::placeholder{color:var(--dim)}
select{cursor:pointer;appearance:none;padding-right:32px;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' viewBox='0 0 10 6'%3E%3Cpath d='M1 1l4 4 4-4' stroke='%2371717a' stroke-width='1.5' fill='none' stroke-linecap='round'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:right 10px center}
.field-row{display:flex;gap:14px;flex-wrap:wrap;margin-top:18px}
.field{display:flex;flex-direction:column;gap:6px}
.field label{font-family:var(--mono);font-size:.74rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.field input,.field select{width:160px}
.field.grow{flex:1;min-width:200px}
.field.grow input{width:100%}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px}
.chip{font-family:var(--mono);font-size:.82rem;color:var(--secondary);background:var(--surface-2);border:1px solid var(--border);border-radius:99px;padding:6px 14px;cursor:pointer;transition:all var(--ease)}
.chip:hover{color:var(--accent-strong);border-color:rgba(16,185,129,.4);background:var(--accent-b)}
.actions{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-top:18px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;padding:12px 22px;border-radius:10px;border:1px solid transparent;font-size:.96rem;font-weight:600;cursor:pointer;transition:all var(--ease);white-space:nowrap}
.btn svg{width:17px;height:17px}
.btn-primary{background:linear-gradient(135deg,#10b981,#059669);color:#032219;box-shadow:0 6px 18px rgba(16,185,129,.16)}
.btn-primary:hover{filter:brightness(1.08);transform:translateY(-1px)}
.btn-primary:active{transform:none}
.btn-secondary{background:var(--elevated);color:var(--secondary);border-color:var(--border)}
.btn-secondary:hover{color:var(--text);border-color:var(--border-strong)}
.btn-outline{background:transparent;color:var(--secondary);border-color:var(--border)}
.btn-outline:hover{color:var(--accent-strong);border-color:rgba(16,185,129,.4);background:var(--accent-b)}
.btn-icon{padding:9px;border-radius:9px;background:transparent;color:var(--muted);border:1px solid var(--border);cursor:pointer;display:inline-flex;transition:all var(--ease)}
.btn-icon:hover{color:var(--accent-strong);border-color:rgba(16,185,129,.4)}
.btn-icon svg{width:16px;height:16px}
.btn:disabled{opacity:.45;cursor:not-allowed;transform:none;filter:none}
.kbd-hint{font-family:var(--mono);font-size:.78rem;color:var(--dim);margin-left:auto}
.kbd-hint kbd{display:inline-flex;padding:2px 7px;background:var(--elevated);border:1px solid var(--border);border-radius:4px;font-family:var(--mono);font-size:.76rem;color:var(--secondary)}

/* pipeline */
.pipeline{display:flex;flex-wrap:wrap;gap:8px}
.pstep{display:inline-flex;align-items:center;gap:7px;padding:7px 12px;border-radius:8px;font-family:var(--mono);font-size:.78rem;color:var(--muted);border:1px solid var(--border);background:var(--surface-2);opacity:.5;transition:all .25s ease}
.pstep .dot{width:7px;height:7px;border-radius:50%;background:currentColor}
.pstep.active{opacity:1;color:var(--accent-strong);border-color:rgba(16,185,129,.4);background:var(--accent-dim)}
.pstep.active .dot{animation:pulse 1s ease-in-out infinite}
.pstep.done{opacity:1;color:var(--secondary);border-color:rgba(16,185,129,.22)}
.pstep.done .dot{background:var(--accent)}
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(.65)}}

/* pills / badges */
.pill{display:inline-flex;align-items:center;gap:6px;padding:5px 12px;border-radius:99px;font-family:var(--mono);font-size:.78rem;font-weight:600;letter-spacing:.04em;white-space:nowrap}
.pill svg{width:12px;height:12px}
.pill.pass{background:var(--accent-dim);color:var(--accent-strong);border:1px solid rgba(16,185,129,.28)}
.pill.fail{background:var(--danger-dim);color:#f87171;border:1px solid rgba(239,68,68,.28)}
.pill.warn{background:var(--warning-dim);color:#fbbf24;border:1px solid rgba(245,158,11,.28)}
.pill.info{background:var(--info-dim);color:var(--info);border:1px solid rgba(34,211,238,.25)}
.pill.neutral{background:var(--elevated);color:var(--secondary);border:1px solid var(--border)}
.pill.running .sp{width:10px;height:10px;border:1.5px solid currentColor;border-top-color:transparent;border-radius:50%;animation:spin .6s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}

/* result tabs */
.tabs{display:flex;gap:4px;padding:10px 16px 0;border-bottom:1px solid var(--border);overflow-x:auto;scrollbar-width:none}
.tabs::-webkit-scrollbar{display:none}
.tab{border:none;background:transparent;color:var(--muted);font-size:.94rem;font-weight:500;padding:12px 16px;border-bottom:2px solid transparent;margin-bottom:-1px;cursor:pointer;transition:all var(--ease);white-space:nowrap}
.tab:hover{color:var(--text)}
.tab.active{color:var(--accent-strong);border-bottom-color:var(--accent)}
.tabpane{display:none;padding:22px}
.tabpane.active{display:block}
.empty{color:var(--muted);font-family:var(--mono);font-size:.94rem;padding:26px;text-align:center}

/* markdown */
.md{font-size:1.04rem;color:#d4d4d8;line-height:1.75;word-break:break-word}
.md h2{font-size:1.22rem;font-weight:650;color:var(--text);margin:20px 0 8px;padding-bottom:6px;border-bottom:1px solid var(--border);letter-spacing:-.01em}
.md h2:first-child{margin-top:0}
.md h3{font-size:1.04rem;font-weight:600;color:var(--accent-strong);margin:16px 0 6px;letter-spacing:.01em}
.md h4,.md h5{font-size:1rem;font-weight:600;color:var(--text);margin:12px 0 4px}
.md p{margin:6px 0}
.md ul,.md ol{margin:6px 0 10px;padding-left:20px}
.md li{margin:3px 0}
.md strong{color:var(--text);font-weight:600}
.md em{color:var(--secondary)}
.md a{color:var(--accent-strong)}
.md hr{border:none;border-top:1px solid var(--border);margin:16px 0}
.md blockquote{border-left:2px solid var(--accent);padding:4px 12px;margin:8px 0;color:var(--secondary);background:var(--accent-b);border-radius:0 6px 6px 0}
.md code{font-family:var(--mono);font-size:.96rem;background:var(--elevated);border:1px solid var(--border);border-radius:4px;padding:1px 5px;color:#6ee7b7}
.md pre.code{background:#0c0c0e;border:1px solid var(--border);border-radius:10px;padding:16px 18px;overflow-x:auto;margin:10px 0 14px;position:relative}
.md pre.code code{background:none;border:none;padding:0;color:#cbd5e1;font-size:.96rem;line-height:1.65;white-space:pre}
.md .table-wrap{overflow-x:auto;margin:8px 0 12px;border:1px solid var(--border);border-radius:9px}
.md table{width:100%;border-collapse:collapse;font-size:.96rem}
.md th{text-align:left;font-family:var(--mono);font-size:.8rem;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);padding:11px 14px;background:var(--surface-2);border-bottom:1px solid var(--border)}
.md td{padding:10px 14px;border-bottom:1px solid var(--border);color:var(--secondary)}
.md tr:last-child td{border-bottom:none}

/* meta row */
.meta{display:flex;gap:9px;flex-wrap:wrap;margin-top:16px}
.meta span{display:inline-flex;align-items:center;gap:6px;padding:5px 12px;background:var(--surface-2);border:1px solid var(--border);border-radius:6px;font-family:var(--mono);font-size:.78rem;color:var(--muted)}
.meta span i{font-style:normal;color:var(--secondary);font-weight:500}

/* alert */
.alert{display:none;align-items:flex-start;gap:10px;padding:13px 16px;border-radius:10px;font-size:.96rem;line-height:1.55;margin-top:16px;font-family:var(--mono)}
.alert.show{display:flex}
.alert svg{width:17px;height:17px;flex-shrink:0;margin-top:2px}
.alert.error{background:var(--danger-dim);border:1px solid rgba(239,68,68,.25);color:#fca5a5}
.alert.warn{background:var(--warning-dim);border:1px solid rgba(245,158,11,.25);color:#fcd34d}

/* explanation cards */
.explain-head{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:16px}
.err-type{font-family:var(--mono);font-size:1.04rem;font-weight:600;color:#f87171}
.loc{font-family:var(--mono);font-size:.86rem;color:var(--muted)}
.section{border:1px solid var(--border);border-radius:12px;overflow:hidden;margin-top:14px;background:var(--surface-2)}
.section-head{display:flex;align-items:center;gap:8px;padding:11px 16px;font-family:var(--mono);font-size:.8rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);border-bottom:1px solid var(--border);background:var(--surface)}
.section-head .num{width:22px;height:22px;border-radius:6px;display:grid;place-items:center;font-size:.72rem;font-weight:700;color:#032219;background:var(--accent)}
.section-head.why .num{background:#f59e0b}
.section-head.fix .num{background:#10b981}
.section-head.prevent .num{background:#22d3ee}
.section-body{padding:15px 18px}
.section-body .md{font-size:1.02rem}
.code-snippet{margin-top:10px}

/* history sidebar */
.side{display:flex;flex-direction:column;gap:18px;position:sticky;top:92px}
@media(max-width:960px){.side{position:static}}
.hist-list{display:flex;flex-direction:column;max-height:440px;overflow-y:auto}
.hist-item{padding:13px 18px;border-bottom:1px solid var(--border);cursor:pointer;transition:background var(--ease);display:flex;flex-direction:column;gap:3px}
.hist-item:last-child{border-bottom:none}
.hist-item:hover{background:var(--surface-2)}
.hist-item .hi-top{display:flex;align-items:center;gap:6px}
.hist-item .hi-dot{width:8px;height:8px;border-radius:50%;background:var(--accent);flex-shrink:0}
.hist-item .hi-dot.fail{background:var(--danger)}
.hist-item .hi-title{font-family:var(--mono);font-size:.84rem;color:var(--secondary);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hist-item .hi-time{font-family:var(--mono);font-size:.72rem;color:var(--dim)}
.feat-list{display:flex;flex-direction:column;gap:12px;padding:18px 22px}
.feat{display:flex;gap:10px;align-items:flex-start;font-size:.9rem;color:var(--secondary)}
.feat svg{width:16px;height:16px;color:var(--accent);flex-shrink:0;margin-top:2px}
.feat b{color:var(--text);font-weight:550}

/* scanner */
.issue{display:flex;gap:12px;padding:15px 18px;border-bottom:1px solid var(--border);align-items:flex-start}
.issue:last-child{border-bottom:none}
.sev{width:10px;height:10px;border-radius:50%;margin-top:7px;flex-shrink:0}
.sev.error{background:var(--danger);box-shadow:0 0 8px rgba(239,68,68,.5)}
.sev.warning{background:var(--warning)}
.sev.style,.sev.info{background:var(--info)}
.issue-main{flex:1;min-width:0}
.issue-title{font-family:var(--mono);font-size:.92rem;color:var(--text);display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.issue-line{font-family:var(--mono);font-size:.78rem;color:var(--muted);background:var(--surface-2);border:1px solid var(--border);border-radius:5px;padding:2px 8px}
.issue-msg{font-size:.96rem;color:var(--secondary);margin-top:4px;line-height:1.5}
.issue-fix{font-family:var(--mono);font-size:.82rem;color:#6ee7b7;margin-top:6px;line-height:1.55}
.upload-btn{position:relative;overflow:hidden;display:inline-flex}
.upload-btn input{position:absolute;inset:0;opacity:0;cursor:pointer}

/* infrastructure */
.infra-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}
.icard{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:20px;cursor:pointer;text-align:left;transition:all var(--ease);color:inherit}
.icard:hover{border-color:var(--border-strong);transform:translateY(-1px)}
.icard.selected{border-color:var(--accent);background:var(--accent-b);box-shadow:0 0 0 1px var(--accent-dim)}
.icard-top{display:flex;align-items:center;gap:11px;margin-bottom:10px}
.icard-ico{width:40px;height:40px;border-radius:10px;display:grid;place-items:center;flex-shrink:0}
.icard-ico svg{width:20px;height:20px}
.icard-ico.green{background:var(--accent-dim);color:var(--accent-strong)}
.icard-ico.red{background:var(--danger-dim);color:#f87171}
.icard-ico.blue{background:var(--info-dim);color:var(--info)}
.icard-ico.amber{background:var(--warning-dim);color:var(--warning)}
.icard-name{font-size:1rem;font-weight:600;letter-spacing:-.01em}
.icard-role{font-family:var(--mono);font-size:.74rem;color:var(--muted);margin-top:1px}
.icard-desc{font-size:.88rem;color:var(--secondary);line-height:1.55;margin-top:6px}
.audit-row{border:1px solid var(--border);border-radius:12px;background:var(--surface);overflow:hidden;margin-top:12px}
.audit-head{display:flex;align-items:center;gap:12px;padding:15px 18px;cursor:pointer;user-select:none}
.audit-head .ai-ico{width:30px;height:30px;border-radius:8px;display:grid;place-items:center;font-size:13px;font-weight:700;flex-shrink:0;font-family:var(--mono)}
.audit-head .ai-ico.done{background:var(--accent);color:#032219}
.audit-head .ai-ico.fail{background:var(--danger);color:#fff}
.audit-head .ai-ico.running{background:var(--accent-dim);color:var(--accent-strong)}
.audit-head .ai-ico.pending{background:var(--elevated);color:var(--muted);border:1px solid var(--border)}
.audit-head .ai-name{font-size:.96rem;font-weight:550;flex:1}
.audit-head .dur{font-family:var(--mono);font-size:.78rem;color:var(--muted)}
.audit-body{display:none;padding:0 18px 18px;border-top:1px solid var(--border)}
.audit-row.open .audit-body{display:block;padding-top:16px}
.audit-body .md{font-size:.98rem}

/* api view */
.endpoint-table{width:100%;border-collapse:collapse;font-size:.96rem}
.endpoint-table td{padding:14px 18px;border-bottom:1px solid var(--border);vertical-align:top}
.endpoint-table tr:last-child td{border-bottom:none}
.endpoint-table .method{font-family:var(--mono);font-size:.74rem;font-weight:600;padding:4px 9px;border-radius:6px;letter-spacing:.04em}
.method.get{background:var(--info-dim);color:var(--info)}
.method.post{background:var(--accent-dim);color:var(--accent-strong)}
.endpoint-path{font-family:var(--mono);font-size:.94rem;color:var(--text)}
.endpoint-desc{color:var(--secondary);font-size:.92rem}

/* toast */
.toasts{position:fixed;bottom:24px;right:24px;z-index:200;display:flex;flex-direction:column;gap:8px}
.toast{display:flex;align-items:center;gap:9px;background:var(--elevated);border:1px solid var(--border-strong);color:var(--text);font-size:.94rem;padding:13px 18px;border-radius:10px;box-shadow:0 12px 32px rgba(0,0,0,.45);animation:toastIn .22s ease}
.toast.ok{border-color:rgba(16,185,129,.4)}
.toast.err{border-color:rgba(239,68,68,.4)}
@keyframes toastIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}

/* loading overlay */
.overlay{display:none;position:fixed;inset:0;z-index:120;background:rgba(9,9,11,.8);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);place-items:center}
.overlay.show{display:grid}
.overlay-card{background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:34px 40px;text-align:center;min-width:330px;box-shadow:0 20px 60px rgba(0,0,0,.5)}
.spinner{width:44px;height:44px;margin:0 auto 18px;border:2.5px solid var(--border);border-top-color:var(--accent);border-radius:50%;animation:spin .75s linear infinite}
.overlay-title{font-size:1.08rem;font-weight:550}
.overlay-sub{font-family:var(--mono);font-size:.82rem;color:var(--muted);margin-top:4px}
.overlay-sub b{color:var(--accent-strong);font-weight:500}
.bar{width:260px;height:4px;border-radius:99px;background:var(--elevated);margin:12px auto 0;overflow:hidden}
.bar-fill{height:100%;width:0;background:var(--accent);border-radius:99px;transition:width .4s ease}

footer{margin-top:auto;border-top:1px solid var(--border);padding:22px 28px;text-align:center;font-family:var(--mono);font-size:.78rem;color:var(--dim);position:relative;z-index:1;letter-spacing:.03em}
@media(max-width:720px){
  .topbar-inner{padding:12px 16px;gap:10px;flex-wrap:wrap;row-gap:10px}
  .brand-sub{display:none}
  .health-chip{display:none}
  .nav{order:3;width:100%;margin-left:0;padding-bottom:2px}
  .nav-btn{padding:9px 13px}
  .brand-text{font-size:1.15rem}
  .main{padding:26px 16px 36px}
  .page-head h1{font-size:1.5rem}
  .field input,.field select{width:130px}
}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}}
</style>
</head>
<body>

<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="#debugger" aria-label="Code Debugger home">
      <div class="brand-icon">{/}</div>
      <div>
        <span class="brand-text">Code Debugger</span>
        <span class="brand-sub">AI debug platform</span>
      </div>
    </a>
    <nav class="nav" role="tablist" aria-label="Main sections">
      <button class="nav-btn active" data-view="debugger" role="tab" aria-selected="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/></svg>
        Debugger
      </button>
      <button class="nav-btn" data-view="explainer" role="tab" aria-selected="false">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
        Error Explainer
      </button>
      <button class="nav-btn" data-view="scanner" role="tab" aria-selected="false">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7V4h3"/><path d="M20 7V4h-3"/><path d="M4 17v3h3"/><path d="M20 17v3h-3"/><line x1="7" y1="12" x2="17" y2="12"/></svg>
        Bug Scanner
      </button>
      <button class="nav-btn" data-view="infrastructure" role="tab" aria-selected="false">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="7" rx="2"/><rect x="2" y="14" width="20" height="7" rx="2"/><line x1="6" y1="6.5" x2="6.01" y2="6.5"/><line x1="6" y1="17.5" x2="6.01" y2="17.5"/></svg>
        Infrastructure
      </button>
      <button class="nav-btn" data-view="api" role="tab" aria-selected="false">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
        API &amp; Docs
      </button>
    </nav>
    <div class="topbar-right">
      <span class="health-chip" id="healthChip"><span class="dot"></span><span id="healthText">checking…</span></span>
      <a class="ghost-link" href="/v2/" title="Async V2 pipeline UI">Advanced ↗</a>
    </div>
  </div>
</header>

<main class="main">

  <!-- ============ DEBUGGER ============ -->
  <section class="view active" id="view-debugger" role="tabpanel">
    <div class="page-head">
      <h1>Debugger <span class="tag">multi-agent</span></h1>
      <p>Paste any stack trace or error. AI agents find the root cause, propose a fix and validate it. If the AI service is unavailable, you still get an offline explanation.</p>
    </div>
    <div class="grid">
      <div class="stack">
        <div class="card">
          <div class="card-head">
            <div class="card-title"><span class="accent">$</span> debug —error-trace</div>
            <div class="pipelineline" style="display:flex;gap:6px;flex-wrap:wrap">
              <span class="pill neutral" id="dbgModePill">ready</span>
            </div>
          </div>
          <div class="card-body">
            <div class="chips" id="dbgExamples"></div>
            <textarea id="dbgInput" rows="5" placeholder="Paste a stack trace or error message here..." autocomplete="off" spellcheck="false"></textarea>
            <div class="field-row">
              <div class="field grow"><label for="dbgFile">Failing file</label><input id="dbgFile" type="text" placeholder="app.py" autocomplete="off" spellcheck="false"></div>
              <div class="field"><label for="dbgLine">Line</label><input id="dbgLine" type="number" placeholder="42" min="1"></div>
              <div class="field"><label for="dbgLang">Language</label>
                <select id="dbgLang"><option value="">Auto-detect</option></select>
              </div>
            </div>
            <div class="actions">
              <button class="btn btn-primary" id="dbgRun">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="5 3 19 12 5 21 5 3"/></svg>
                Run Debugger
              </button>
              <button class="btn btn-outline" id="dbgClear">Clear</button>
              <span class="kbd-hint"><kbd>Ctrl</kbd> + <kbd>Enter</kbd></span>
            </div>
            <div class="alert error" id="dbgAlert">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
              <span id="dbgAlertText"></span>
            </div>
            <div class="alert warn" id="dbgWarn">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
              <span id="dbgWarnText"></span>
            </div>
          </div>
        </div>

        <div class="card" id="dbgPipelineCard" style="display:none">
          <div class="card-head"><div class="card-title"><span class="accent">//</span> execution pipeline</div></div>
          <div class="card-body"><div class="pipeline" id="dbgPipeline"></div></div>
        </div>

        <div class="card" id="dbgResult" style="display:none">
          <div class="card-head">
            <div class="card-title"><span class="accent">//</span> report</div>
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
              <span class="pill running" id="dbgStatus"><span class="sp"></span> Analyzing</span>
              <button class="btn-icon" id="dbgCopy" title="Copy report as markdown" aria-label="Copy report">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
              </button>
              <button class="btn-icon" id="dbgDownload" title="Download report" aria-label="Download report">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
              </button>
            </div>
          </div>
          <div class="tabs" id="dbgTabs">
            <button class="tab active" data-tab="overview">Overview</button>
            <button class="tab" data-tab="explanation">Explanation</button>
            <button class="tab" data-tab="agents">Agent Output</button>
          </div>
          <div class="tabpane active" id="dbgPane-overview"><div class="md" id="dbgOverview"></div><div class="meta" id="dbgMeta"></div></div>
          <div class="tabpane" id="dbgPane-explanation"><div id="dbgExplanation"></div></div>
          <div class="tabpane" id="dbgPane-agents"><div id="dbgAgents"></div></div>
        </div>
      </div>

      <aside class="side">
        <div class="card">
          <div class="card-head">
            <div class="card-title"><span class="accent">//</span> history</div>
            <button class="btn-icon" id="histClear" title="Clear history" aria-label="Clear history">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
            </button>
          </div>
          <div class="hist-list" id="histList"><div class="empty">No runs yet</div></div>
        </div>
        <div class="card">
          <div class="card-head"><div class="card-title">what you get</div></div>
          <div class="feat-list">
            <div class="feat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg><span><b>10 AI agents</b> for trace, runtime, data flow, fix and validation.</span></div>
            <div class="feat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg><span><b>Offline fallback</b> explains the error even without an API key.</span></div>
            <div class="feat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg><span><b>Saved locally</b> — last 15 runs stay in your browser.</span></div>
          </div>
        </div>
      </aside>
    </div>
  </section>

  <!-- ============ EXPLAINER ============ -->
  <section class="view" id="view-explainer" role="tabpanel">
    <div class="page-head">
      <h1>Error Explainer <span class="tag">offline · 11 languages</span></h1>
      <p>Explains any error in plain words: what happened, why, how to fix it and how to prevent it. Runs fully offline with no API key.</p>
    </div>
    <div class="grid">
      <div class="stack">
        <div class="card">
          <div class="card-head">
            <div class="card-title"><span class="accent">$</span> explain —error</div>
            <span class="pill info">no API key needed</span>
          </div>
          <div class="card-body">
            <div class="chips" id="expExamples"></div>
            <textarea id="expInput" rows="5" placeholder="Paste an error message, traceback or compiler error..." autocomplete="off" spellcheck="false"></textarea>
            <div class="field-row">
              <div class="field"><label for="expLang">Language</label><select id="expLang"><option value="">Auto-detect</option></select></div>
              <div class="field grow"><label for="expFile">File (optional)</label><input id="expFile" type="text" placeholder="src/app.py" autocomplete="off" spellcheck="false"></div>
              <div class="field"><label for="expLine">Line (optional)</label><input id="expLine" type="number" placeholder="12" min="1"></div>
            </div>
            <div class="field" style="margin-top:10px">
              <label for="expContext">Code context (optional — shows the failing line)</label>
              <textarea id="expContext" rows="2" placeholder="items = [1, 2, 3]&#10;print(items[5])" autocomplete="off" spellcheck="false" style="min-height:54px"></textarea>
            </div>
            <div class="actions">
              <button class="btn btn-primary" id="expRun">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
                Explain Error
              </button>
              <button class="btn btn-outline" id="expClear">Clear</button>
              <span class="kbd-hint"><kbd>Ctrl</kbd> + <kbd>Enter</kbd></span>
            </div>
            <div class="alert error" id="expAlert"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg><span id="expAlertText"></span></div>
          </div>
        </div>
        <div class="card" id="expResult" style="display:none">
          <div class="card-head">
            <div class="card-title"><span class="accent">//</span> explanation</div>
            <div style="display:flex;gap:8px;align-items:center">
              <span class="pill pass" id="expConf">high confidence</span>
              <button class="btn-icon" id="expCopy" title="Copy as markdown" aria-label="Copy explanation">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
              </button>
            </div>
          </div>
          <div class="card-body" id="expBody"></div>
        </div>
      </div>
      <aside class="side">
        <div class="card">
          <div class="card-head"><div class="card-title">supported languages</div></div>
          <div class="card-body" id="expLangs" style="display:flex;flex-wrap:wrap;gap:6px"><span class="empty">loading…</span></div>
        </div>
      </aside>
    </div>
  </section>

  <!-- ============ SCANNER ============ -->
  <section class="view" id="view-scanner" role="tabpanel">
    <div class="page-head">
      <h1>Bug Scanner <span class="tag">offline · python</span></h1>
      <p>No stack trace? Paste Python code or upload a .py file. The scanner finds bugs, undefined names and common mistakes, then shows fixed code.</p>
    </div>
    <div class="grid">
      <div class="stack">
        <div class="card">
          <div class="card-head">
            <div class="card-title"><span class="accent">$</span> scan —source</div>
            <label class="btn btn-outline upload-btn" style="padding:9px 15px;font-size:.84rem">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
              Upload .py
              <input type="file" id="scanFile" accept=".py,.txt" aria-label="Upload Python file">
            </label>
          </div>
          <div class="card-body">
            <div class="chips" id="scanExamples"></div>
            <textarea id="scanInput" rows="9" placeholder="def calculate(items):&#10;    total = 0&#10;    for i in range(len(items) + 1):&#10;        total += items[i]&#10;    return total" autocomplete="off" spellcheck="false"></textarea>
            <div class="actions">
              <button class="btn btn-primary" id="scanRun">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
                Scan Code
              </button>
              <button class="btn btn-outline" id="scanClear">Clear</button>
              <span class="kbd-hint"><kbd>Ctrl</kbd> + <kbd>Enter</kbd></span>
            </div>
            <div class="alert error" id="scanAlert"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg><span id="scanAlertText"></span></div>
          </div>
        </div>
      </div>
      <aside class="side">
        <div class="card">
          <div class="card-head"><div class="card-title">checks</div></div>
          <div class="feat-list">
            <div class="feat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg><span>Undefined variables &amp; typos</span></div>
            <div class="feat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg><span>Mutable default arguments</span></div>
            <div class="feat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg><span>Bare except &amp; shadowed names</span></div>
            <div class="feat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg><span>Syntax errors with auto-fix</span></div>
            <div class="feat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg><span>Corrected code output</span></div>
          </div>
        </div>
      </aside>
    </div>
    <div class="card" id="scanResult" style="display:none;margin-top:16px">
      <div class="card-head">
        <div class="card-title"><span class="accent">//</span> scan results</div>
        <div style="display:flex;gap:6px;flex-wrap:wrap" id="scanBadges"></div>
      </div>
      <div class="tabs" id="scanTabs">
        <button class="tab active" data-tab="issues">Issues</button>
        <button class="tab" data-tab="fixed">Fixed Code</button>
        <button class="tab" data-tab="summary">Summary</button>
      </div>
      <div class="tabpane active" id="scanPane-issues"></div>
      <div class="tabpane" id="scanPane-fixed"></div>
      <div class="tabpane" id="scanPane-summary"><div class="md" id="scanSummary"></div></div>
    </div>
  </section>

  <!-- ============ INFRASTRUCTURE ============ -->
  <section class="view" id="view-infrastructure" role="tabpanel">
    <div class="page-head">
      <h1>Infrastructure <span class="tag">5 agents</span></h1>
      <p>System health, security, performance, cost and incident analysis. Uses AI agents when the LLM is available, and local system checks as a fallback.</p>
    </div>
    <div class="infra-grid" id="infraGrid"></div>
    <div class="card" style="margin-top:14px">
      <div class="card-body" style="display:flex;gap:10px;flex-wrap:wrap;align-items:flex-end">
        <div class="field grow" style="min-width:240px">
          <label for="infraIncident">Incident description (for Incident Responder)</label>
          <input id="infraIncident" type="text" placeholder="Production API returns 500 since last deploy" autocomplete="off" style="width:100%">
        </div>
        <div class="actions" style="margin-top:0">
          <button class="btn btn-primary" id="infraRun">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="5 3 19 12 5 21 5 3"/></svg>
            Run Selected
          </button>
          <button class="btn btn-secondary" id="infraAudit">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
            Full Audit
          </button>
        </div>
      </div>
    </div>
    <div id="infraResults" style="margin-top:14px"></div>
  </section>

  <!-- ============ API ============ -->
  <section class="view" id="view-api" role="tabpanel">
    <div class="page-head">
      <h1>API &amp; Docs <span class="tag">v2.0</span></h1>
      <p>HTTP endpoints for debugging, offline explanations, source scanning and infrastructure checks. The async V2 pipeline is available under <code style="font-family:var(--mono);color:var(--accent-strong)">/v2/</code>.</p>
    </div>
    <div class="grid">
      <div class="stack">
        <div class="card">
          <div class="card-head"><div class="card-title"><span class="accent">//</span> endpoints</div></div>
          <div style="overflow-x:auto"><table class="endpoint-table" id="apiTable"><tbody><tr><td><span class="endpoint-desc">loading…</span></td></tr></tbody></table></div>
        </div>
      </div>
      <aside class="side">
        <div class="card">
          <div class="card-head"><div class="card-title">service status</div></div>
          <div class="card-body" id="apiHealth" style="font-family:var(--mono);font-size:.88rem;color:var(--secondary);line-height:1.8">loading…</div>
        </div>
        <div class="card">
          <div class="card-head"><div class="card-title">links</div></div>
          <div class="feat-list">
            <div class="feat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg><span><a href="/api" target="_blank" rel="noopener" style="color:var(--accent-strong)">/api</a> — raw JSON docs</span></div>
            <div class="feat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg><span><a href="/v2/" style="color:var(--accent-strong)">/v2/</a> — async pipeline UI</span></div>
            <div class="feat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg><span><a href="/v2/health" target="_blank" rel="noopener" style="color:var(--accent-strong)">/v2/health</a> — V2 health</span></div>
            <div class="feat"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg><span><a href="/v2/agents" target="_blank" rel="noopener" style="color:var(--accent-strong)">/v2/agents</a> — agent catalog</span></div>
          </div>
        </div>
      </aside>
    </div>
  </section>

</main>

<footer>Code Debugger v2.0 &middot; multi-agent debugging &amp; infrastructure platform &middot; built on OpenAI Agents SDK</footer>

<div class="overlay" id="overlay" role="status" aria-live="polite">
  <div class="overlay-card">
    <div class="spinner"></div>
    <div class="overlay-title" id="ovTitle">Debugging</div>
    <div class="overlay-sub" id="ovSub">Running <b>StackTraceAgent</b></div>
    <div class="bar"><div class="bar-fill" id="ovBar"></div></div>
  </div>
</div>
<div class="toasts" id="toasts" aria-live="polite"></div>

<script>
(function(){
'use strict';
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));

/* ---------- helpers ---------- */
function esc(s){
  return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
function toast(msg, kind){
  const t = document.createElement('div');
  t.className = 'toast ' + (kind || '');
  t.textContent = msg;
  $('#toasts').appendChild(t);
  setTimeout(() => { t.style.opacity = '0'; t.style.transition = 'opacity .2s'; setTimeout(() => t.remove(), 220); }, 2000);
}
function copyText(text, label){
  const done = () => toast((label || 'Copied') + ' to clipboard', 'ok');
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(done).catch(() => fallbackCopy(text, done));
  } else fallbackCopy(text, done);
}
function fallbackCopy(text, done){
  const ta = document.createElement('textarea');
  ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
  document.body.appendChild(ta); ta.select();
  try { document.execCommand('copy'); done(); } catch(e){ toast('Copy failed', 'err'); }
  ta.remove();
}
function download(name, text){
  const blob = new Blob([text], {type:'text/markdown;charset=utf-8'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob); a.download = name;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function fmtTime(ts){
  const d = new Date(ts), now = new Date();
  if (d.toDateString() === now.toDateString()) return d.toLocaleTimeString([], {hour:'2-digit', minute:'2-digit'});
  return d.toLocaleDateString([], {month:'short', day:'numeric'});
}
function fmtDur(ms){
  return ms < 1000 ? Math.round(ms) + 'ms' : (ms / 1000).toFixed(1) + 's';
}

/* ---------- markdown renderer (safe, no external lib) ---------- */
function mdToHtml(md){
  const src = String(md == null ? '' : md).replace(/\r\n?/g, '\n');
  const lines = src.split('\n');
  const out = [];
  let i = 0;
  const inline = t => esc(t)
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[\s(])\*([^*\n]+)\*/g, '$1<em>$2</em>')
    .replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
  const splitRow = r => r.trim().replace(/^\|/, '').replace(/\|$/, '').split('|').map(c => c.trim());

  while (i < lines.length) {
    const line = lines[i];
    const fence = line.match(/^\s*```([\w+-]*)\s*$/);
    if (fence) {
      const lang = fence[1] || '';
      const buf = []; i++;
      while (i < lines.length && !/^\s*```\s*$/.test(lines[i])) { buf.push(lines[i]); i++; }
      i++;
      out.push('<pre class="code"' + (lang ? ' data-lang="' + esc(lang) + '"' : '') + '><code>' + esc(buf.join('\n')) + '</code></pre>');
      continue;
    }
    if (/^\s*$/.test(line)) { i++; continue; }
    const h = line.match(/^(#{1,6})\s+(.*)$/);
    if (h) {
      const lvl = Math.min(h[1].length + 1, 5);
      out.push('<h' + lvl + '>' + inline(h[2]) + '</h' + lvl + '>');
      i++; continue;
    }
    if (/^\s*(---|\*\*\*|___)\s*$/.test(line)) { out.push('<hr>'); i++; continue; }
    if (line.indexOf('|') !== -1 && i + 1 < lines.length && /^\s*\|?\s*:?-{2,}/.test(lines[i + 1])) {
      const header = splitRow(line); i += 2;
      const body = [];
      while (i < lines.length && lines[i].indexOf('|') !== -1 && lines[i].trim() !== '') { body.push(splitRow(lines[i])); i++; }
      out.push('<div class="table-wrap"><table><thead><tr>' + header.map(c => '<th>' + inline(c) + '</th>').join('') +
        '</tr></thead><tbody>' + body.map(r => '<tr>' + r.map(c => '<td>' + inline(c) + '</td>').join('') + '</tr>').join('') + '</tbody></table></div>');
      continue;
    }
    if (/^\s*([-*+]|\d+\.)\s+/.test(line)) {
      const ordered = /^\s*\d+\./.test(line);
      const items = [];
      while (i < lines.length && /^\s*([-*+]|\d+\.)\s+/.test(lines[i])) {
        items.push(lines[i].replace(/^\s*([-*+]|\d+\.)\s+/, '')); i++;
      }
      const tag = ordered ? 'ol' : 'ul';
      out.push('<' + tag + '>' + items.map(t => '<li>' + inline(t.replace(/^\[[ xX]\]\s*/, '')) + '</li>').join('') + '</' + tag + '>');
      continue;
    }
    if (/^\s*>\s?/.test(line)) {
      const buf = [];
      while (i < lines.length && /^\s*>\s?/.test(lines[i])) { buf.push(lines[i].replace(/^\s*>\s?/, '')); i++; }
      out.push('<blockquote>' + inline(buf.join(' ')) + '</blockquote>');
      continue;
    }
    const para = [line]; i++;
    while (i < lines.length && lines[i].trim() !== '' &&
           !/^\s*(```|#{1,6}\s|>|[-*+]\s|\d+\.\s|---)/.test(lines[i]) &&
           lines[i].indexOf('|') === -1) {
      para.push(lines[i]); i++;
    }
    out.push('<p>' + inline(para.join(' ')) + '</p>');
  }
  return out.join('\n');
}

/* ---------- view switching ---------- */
const views = ['debugger', 'explainer', 'scanner', 'infrastructure', 'api'];
function showView(name){
  if (views.indexOf(name) === -1) name = 'debugger';
  $$('.nav-btn').forEach(b => {
    const on = b.dataset.view === name;
    b.classList.toggle('active', on);
    b.setAttribute('aria-selected', on ? 'true' : 'false');
  });
  $$('.view').forEach(v => v.classList.toggle('active', v.id === 'view-' + name));
  if (location.hash !== '#' + name) history.replaceState(null, '', '#' + name);
}
$$('.nav-btn').forEach(b => b.addEventListener('click', () => showView(b.dataset.view)));
window.addEventListener('hashchange', () => showView(location.hash.slice(1)));
if (location.pathname.replace(/\/+$/, '') === '/infrastructure') showView('infrastructure');
else showView(location.hash.slice(1) || 'debugger');

/* ---------- health chip ---------- */
async function checkHealth(){
  const chip = $('#healthChip'), txt = $('#healthText');
  try {
    const r = await fetch('/health', {cache:'no-store'});
    const d = await r.json();
    chip.classList.add('ok'); chip.classList.remove('bad');
    txt.textContent = d.status === 'healthy' ? 'API online' : 'API issue';
  } catch(e) {
    chip.classList.add('bad'); chip.classList.remove('ok');
    txt.textContent = 'API offline';
  }
}
checkHealth(); setInterval(checkHealth, 60000);

/* ---------- overlay ---------- */
const ovSteps = ['StackTraceAgent','DependencyAgent','RuntimeAgent','DataFlowAgent','FixGenerationAgent','ValidationAgent','RegressionAgent','SecurityImpactAgent','PerformanceImpactAgent','RefactorAgent'];
let ovTimer = null, ovIdx = 0;
function showOverlay(title, steps){
  ovIdx = 0;
  $('#ovTitle').textContent = title;
  const list = steps || ovSteps;
  const tick = () => {
    $('#ovSub').innerHTML = 'Running <b>' + esc(list[ovIdx % list.length]) + '</b>';
    $('#ovBar').style.width = Math.min(95, Math.round(((ovIdx + 1) / list.length) * 100)) + '%';
    ovIdx++;
  };
  tick();
  $('#ovBar').style.width = '6%';
  clearInterval(ovTimer);
  ovTimer = setInterval(tick, 900);
  $('#overlay').classList.add('show');
}
function hideOverlay(){
  clearInterval(ovTimer); ovTimer = null;
  $('#ovBar').style.width = '100%';
  $('#overlay').classList.remove('show');
}

/* ---------- shared: render explanation ---------- */
function renderExplanation(exp, container){
  if (!exp) { container.innerHTML = '<div class="empty">No explanation available.</div>'; return; }
  const loc = exp.file ? (exp.file + (exp.line != null ? ':' + exp.line : '') + (exp.column != null ? ':' + exp.column : '')) : 'unknown location';
  const confCls = exp.confidence === 'high' ? 'pass' : exp.confidence === 'medium' ? 'warn' : 'neutral';
  let html = '<div class="explain-head">' +
    '<span class="err-type">' + esc(exp.error_type || 'Error') + (exp.message ? ': ' + esc(exp.message) : '') + '</span>' +
    '<span class="pill neutral">' + esc(exp.language || 'unknown') + '</span>' +
    '<span class="loc">' + esc(loc) + '</span>' +
    '<span class="pill ' + confCls + '">' + esc(exp.confidence || 'medium') + ' confidence</span>' +
    '</div>';
  if (exp.code_snippet) {
    html += '<div class="md code-snippet"><pre class="code"><code>' + esc(exp.code_snippet) + '</code></pre></div>';
  }
  html += '<div class="section"><div class="section-head why"><span class="num">?</span> why it happened</div><div class="section-body"><div class="md">' + mdToHtml(exp.why || 'No specific explanation.') + '</div></div></div>';
  html += '<div class="section"><div class="section-head fix"><span class="num">!</span> how to fix it</div><div class="section-body"><div class="md">' + mdToHtml(exp.fix || 'No fix available.') + '</div></div></div>';
  if (exp.prevention) html += '<div class="section"><div class="section-head prevent"><span class="num">✓</span> prevent it next time</div><div class="section-body"><div class="md">' + mdToHtml(exp.prevention) + '</div></div></div>';
  container.innerHTML = html;
}

/* ---------- examples ---------- */
const DBG_EXAMPLES = [
  {label:'Python IndexError', text:'Traceback (most recent call last):\n  File "app.py", line 5, in process_data\n    return items[index] + items[index + 1]\nIndexError: list index out of range', file:'app.py', line:'5'},
  {label:'JS TypeError', text:"TypeError: Cannot read properties of undefined (reading 'map')\n    at UserList (src/UserList.jsx:12:18)", file:'src/UserList.jsx', line:'12'},
  {label:'Java NPE', text:'Exception in thread "main" java.lang.NullPointerException: Cannot invoke "String.length()" because "name" is null\n    at com.acme.UserService.greet(UserService.java:27)', file:'UserService.java', line:'27'},
  {label:'Go panic', text:'panic: runtime error: assignment to entry in nil map\n\ngoroutine 1 [running]:\nmain.main()\n\t/app/main.go:14 +0x1d', file:'main.go', line:'14'},
  {label:'SQL error', text:'ERROR: syntax error at or near "FORM" at character 17\nLINE 1: SELECT id, name FORM users WHERE id = 5', file:'query.sql', line:''},
  {label:'KeyError', text:'Traceback (most recent call last):\n  File "server.py", line 40, in get_user\n    return users[user_id]\nKeyError: 42', file:'server.py', line:'40'}
];
const EXP_EXAMPLES = [
  {label:'Python IndexError', text:'Traceback (most recent call last):\n  File "app.py", line 5, in process_data\n    return items[index] + items[index + 1]\nIndexError: list index out of range', lang:'python'},
  {label:'Python AttributeError', text:"AttributeError: 'NoneType' object has no attribute 'strip'", lang:'python'},
  {label:'JS ReferenceError', text:'ReferenceError: user is not defined\n    at App.js:10:5', lang:'javascript'},
  {label:'TypeScript TS2345', text:"error TS2345: Argument of type 'string' is not assignable to parameter of type 'number'", lang:'typescript'},
  {label:'Java NPE', text:'java.lang.NullPointerException: Cannot invoke "String.length()" because "name" is null', lang:'java'},
  {label:'Go nil map', text:'panic: assignment to entry in nil map', lang:'go'},
  {label:'Rust borrow error', text:"error[E0382]: borrow of moved value: `s`", lang:'rust'},
  {label:'C\C++ segfault', text:'Segmentation fault (core dumped)', lang:'c'},
  {label:'C# NullReference', text:'System.NullReferenceException: Object reference not set to an instance of an object.', lang:'csharp'},
  {label:'SQL syntax', text:'ERROR: syntax error at or near "FORM"', lang:'sql'},
  {label:'Bash command not found', text:'bash: pyhton: command not found', lang:'bash'}
];
const SCAN_EXAMPLES = [
  {label:'Undefined variable + typo', code:'def calculate_sum(items):\n    total = 0\n    for item in items:\n        total += value\n    return totla\n\nprint(calculate_sum([1, 2, 3]))'},
  {label:'Mutable default argument', code:'def add_item(item, bucket=[]):\n    bucket.append(item)\n    return bucket\n\nprint(add_item(1))\nprint(add_item(2))'},
  {label:'Bare except', code:'def parse(value):\n    try:\n        return int(value)\n    except:\n        return 0\n\nprint(parse("abc"))'},
  {label:'Syntax error', code:'def greet(name)\n    print("Hello " + name)\n\ngreet("Sam")'}
];

/* ---------- populate examples ---------- */
function fillExamples(container, list, onPick){
  container.innerHTML = '';
  list.forEach(ex => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'chip'; b.textContent = ex.label;
    b.addEventListener('click', () => onPick(ex));
    container.appendChild(b);
  });
}
fillExamples($('#dbgExamples'), DBG_EXAMPLES, ex => {
  $('#dbgInput').value = ex.text;
  $('#dbgFile').value = ex.file || '';
  $('#dbgLine').value = ex.line || '';
  $('#dbgLang').value = '';
});
fillExamples($('#expExamples'), EXP_EXAMPLES, ex => {
  $('#expInput').value = ex.text;
  $('#expLang').value = ex.lang || '';
  $('#expFile').value = ''; $('#expLine').value = ''; $('#expContext').value = '';
});
fillExamples($('#scanExamples'), SCAN_EXAMPLES, ex => { $('#scanInput').value = ex.code; });

/* load language list */
async function loadLanguages(){
  try {
    const r = await fetch('/api/languages');
    const d = await r.json();
    const langs = d.languages || [];
    const sel1 = $('#dbgLang'), sel2 = $('#expLang');
    langs.forEach(l => {
      const o1 = document.createElement('option'); o1.value = l; o1.textContent = l; sel1.appendChild(o1);
      const o2 = document.createElement('option'); o2.value = l; o2.textContent = l; sel2.appendChild(o2);
    });
    const box = $('#expLangs');
    box.innerHTML = langs.map(l => '<span class="pill neutral">' + esc(l) + '</span>').join('');
  } catch(e) {}
}
loadLanguages();

/* ---------- DEBUGGER ---------- */
const dbgSteps = ['trace','deps','runtime','dataflow','fix','validate','regression','security','perf','refactor'];
const dbgPipeline = $('#dbgPipeline');
dbgPipeline.innerHTML = dbgSteps.map(s => '<div class="pstep" data-step="' + s + '"><span class="dot"></span>' + s + '</div>').join('');
function setSteps(activeIdx){
  $$('.pstep', dbgPipeline).forEach((p, idx) => {
    p.classList.remove('active', 'done');
    if (idx < activeIdx) p.classList.add('done');
    else if (idx === activeIdx) p.classList.add('active');
  });
}
let lastDbg = null;

function renderDebugResult(d, inputText){
  lastDbg = d;
  const res = $('#dbgResult'), status = $('#dbgStatus');
  res.style.display = '';
  const offline = d.mode === 'offline' || !d.success;
  if (d.success) {
    status.className = 'pill ' + (d.validation_passed ? 'pass' : 'fail');
    status.innerHTML = d.validation_passed
      ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg> PASS'
      : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg> FAIL';
    $('#dbgWarn').classList.remove('show');
    $('#dbgAlert').classList.remove('show');
  } else {
    status.className = 'pill warn';
    status.textContent = 'OFFLINE EXPLANATION';
    if (d.error) {
      $('#dbgWarnText').textContent = d.error + ' — showing offline explanation instead.';
      $('#dbgWarn').classList.add('show');
    }
    $('#dbgAlert').classList.remove('show');
  }
  const reportMd = d.final_report || (d.explanation ? '' : 'No report generated.');
  $('#dbgOverview').innerHTML = reportMd ? mdToHtml(reportMd) : '<div class="empty">No report text. Open the Explanation tab.</div>';

  const meta = [];
  if (d.confidence_score != null && typeof d.confidence_score === 'number') meta.push('<span>confidence <i>' + Math.round(d.confidence_score * 100) + '%</i></span>');
  if (d.agents_used) meta.push('<span>agents <i>' + d.agents_used.length + '</i></span>');
  if (d.repair_iterations != null) meta.push('<span>repair iterations <i>' + d.repair_iterations + '</i></span>');
  if (d.mode) meta.push('<span>mode <i>' + esc(d.mode) + '</i></span>');
  $('#dbgMeta').innerHTML = meta.join('');

  renderExplanation(d.explanation, $('#dbgExplanation'));

  let agentsHtml = '';
  const pushBlock = (title, text) => {
    if (!text) return;
    agentsHtml += '<div class="section"><div class="section-head"><span class="num">›</span> ' + esc(title) + '</div><div class="section-body"><div class="md">' + mdToHtml(text) + '</div></div></div>';
  };
  pushBlock('root cause analysis', d.root_cause_analysis);
  pushBlock('solution architecture', d.solution_architecture);
  pushBlock('reliability validation', d.reliability_validation);
  if (Array.isArray(d.agents_used) && d.agents_used.length) {
    agentsHtml += '<div class="meta" style="margin-top:12px">' + d.agents_used.map(a => '<span>' + esc(a) + '</span>').join('') + '</div>';
  }
  $('#dbgAgents').innerHTML = agentsHtml || '<div class="empty">No agent output for this run.</div>';

  // switch to explanation tab automatically when the AI pipeline did not succeed
  if (offline && d.explanation) switchTab('#dbgTabs', 'explanation');
  else switchTab('#dbgTabs', 'overview');

  // history
  if (inputText) addHistory({ts: Date.now(), input: inputText, ok: !!d.success, result: d});
}

function switchTab(tabsSel, name){
  const tabs = $(tabsSel);
  if (!tabs) return;
  $$('.tab', tabs).forEach(t => t.classList.toggle('active', t.dataset.tab === name));
  const container = tabs.closest('.card');
  $$('.tabpane', container).forEach(p => p.classList.toggle('active', p.id.endsWith('-' + name)));
}
$$('.tabs').forEach(tabs => {
  tabs.addEventListener('click', e => {
    const t = e.target.closest('.tab');
    if (t) switchTab('#' + tabs.id, t.dataset.tab);
  });
});

async function runDebugger(){
  const text = $('#dbgInput').value.trim();
  const alertBox = $('#dbgAlert');
  alertBox.classList.remove('show');
  if (!text) { $('#dbgAlertText').textContent = 'Paste an error trace first.'; alertBox.classList.add('show'); return; }
  const btn = $('#dbgRun'); btn.disabled = true;
  $('#dbgPipelineCard').style.display = '';
  $('#dbgResult').style.display = 'none';
  $('#dbgModePill').textContent = 'running';
  showOverlay('Debugging', ovSteps);
  let stepTimer = setInterval(() => {
    const idx = $$('.pstep.active', dbgPipeline).length ? Array.from($$('.pstep', dbgPipeline)).findIndex(p => p.classList.contains('active')) : -1;
    setSteps(Math.min(idx + 1, dbgSteps.length - 1));
  }, 900);
  setSteps(0);
  try {
    const r = await fetch('/debug', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        error_trace: text,
        failing_file: $('#dbgFile').value.trim() || 'unknown',
        failing_line: $('#dbgLine').value ? parseInt($('#dbgLine').value, 10) : null,
        language: $('#dbgLang').value || null
      })
    });
    const d = await r.json();
    if (!r.ok) throw new Error(d.error || ('Server error ' + r.status));
    if (d.mode === 'offline' || d.success || d.explanation) {
      renderDebugResult(d, text);
      $('#dbgModePill').textContent = d.success ? 'ai pipeline' : 'offline';
      setSteps(dbgSteps.length);
    } else {
      throw new Error(d.error || 'Debugging failed');
    }
  } catch(err) {
    $('#dbgAlertText').textContent = err.message || 'Connection error — server may be offline';
    alertBox.classList.add('show');
    $('#dbgModePill').textContent = 'error';
  } finally {
    clearInterval(stepTimer);
    hideOverlay(); btn.disabled = false;
  }
}
$('#dbgRun').addEventListener('click', runDebugger);
$('#dbgInput').addEventListener('keydown', e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); runDebugger(); } });
$('#dbgClear').addEventListener('click', () => {
  $('#dbgInput').value = ''; $('#dbgFile').value = ''; $('#dbgLine').value = '';
  $('#dbgResult').style.display = 'none'; $('#dbgPipelineCard').style.display = 'none';
  $('#dbgWarn').classList.remove('show'); $('#dbgAlert').classList.remove('show');
  $('#dbgModePill').textContent = 'ready';
});
$('#dbgCopy').addEventListener('click', () => {
  if (!lastDbg) return;
  const md = lastDbg.final_report || lastDbg.explanation_markdown || '';
  copyText(md, 'Report copied');
});
$('#dbgDownload').addEventListener('click', () => {
  if (!lastDbg) return;
  const md = lastDbg.final_report || lastDbg.explanation_markdown || '';
  download('debug-report-' + new Date().toISOString().slice(0,19).replace(/[:T]/g,'-') + '.md', md);
});

/* history (localStorage) */
const HIST_KEY = 'cd_debug_history_v1';
const MAX_HIST = 15;
function getHistory(){ try { return JSON.parse(localStorage.getItem(HIST_KEY) || '[]'); } catch(e){ return []; } }
function saveHistory(list){ try { localStorage.setItem(HIST_KEY, JSON.stringify(list.slice(0, MAX_HIST))); } catch(e){} }
function addHistory(entry){
  const list = getHistory().filter(h => !(h.input === entry.input && h.ts === entry.ts));
  list.unshift(entry); saveHistory(list); renderHistory();
}
function renderHistory(){
  const list = getHistory(), box = $('#histList');
  if (!list.length) { box.innerHTML = '<div class="empty">No runs yet</div>'; return; }
  box.innerHTML = '';
  list.forEach((h, i) => {
    const first = (h.input || '').split('\n').filter(l => l.trim()).pop() || 'error';
    const div = document.createElement('div');
    div.className = 'hist-item'; div.tabIndex = 0; div.setAttribute('role', 'button');
    div.innerHTML = '<div class="hi-top"><span class="hi-dot ' + (h.ok ? '' : 'fail') + '"></span><span class="hi-title">' + esc(first.slice(0, 60)) + '</span></div><span class="hi-time">' + fmtTime(h.ts) + '</span>';
    const open = () => {
      $('#dbgInput').value = h.input || '';
      renderDebugResult(h.result, null);
      $('#dbgPipelineCard').style.display = 'none';
      $('#dbgResult').scrollIntoView({behavior:'smooth', block:'nearest'});
      $('#dbgModePill').textContent = h.ok ? 'history' : 'history offline';
    };
    div.addEventListener('click', open);
    div.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); } });
    box.appendChild(div);
  });
}
$('#histClear').addEventListener('click', () => { saveHistory([]); renderHistory(); toast('History cleared', 'ok'); });
renderHistory();

/* ---------- EXPLAINER ---------- */
let lastExp = null;
function renderExplainResult(d){
  lastExp = d;
  const card = $('#expResult'); card.style.display = '';
  const conf = $('#expConf');
  conf.className = 'pill ' + (d.confidence === 'high' ? 'pass' : d.confidence === 'medium' ? 'warn' : 'neutral');
  conf.textContent = (d.confidence || 'low') + ' confidence';
  renderExplanation(d, $('#expBody'));
  card.scrollIntoView({behavior:'smooth', block:'nearest'});
}
async function runExplainer(){
  const text = $('#expInput').value.trim();
  const alertBox = $('#expAlert'); alertBox.classList.remove('show');
  if (!text) { $('#expAlertText').textContent = 'Paste an error first.'; alertBox.classList.add('show'); return; }
  const btn = $('#expRun'); btn.disabled = true;
  try {
    const r = await fetch('/api/explain', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        error_trace: text,
        failing_file: $('#expFile').value.trim(),
        failing_line: $('#expLine').value ? parseInt($('#expLine').value, 10) : null,
        language: $('#expLang').value || null,
        code_context: $('#expContext').value
      })
    });
    const d = await r.json();
    if (!r.ok || d.success === false) throw new Error(d.error || 'Could not explain this error');
    renderExplainResult(d);
  } catch(err) {
    $('#expAlertText').textContent = err.message || 'Connection error — server may be offline';
    alertBox.classList.add('show');
  } finally { btn.disabled = false; }
}
$('#expRun').addEventListener('click', runExplainer);
$('#expInput').addEventListener('keydown', e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); runExplainer(); } });
$('#expClear').addEventListener('click', () => {
  ['#expInput','#expFile','#expLine','#expContext'].forEach(s => $(s).value = '');
  $('#expLang').value = ''; $('#expResult').style.display = 'none'; $('#expAlert').classList.remove('show');
});
$('#expCopy').addEventListener('click', () => { if (lastExp) copyText(lastExp.markdown || '', 'Explanation copied'); });

/* ---------- SCANNER ---------- */
let lastScan = null;
async function runScanner(){
  const code = $('#scanInput').value;
  const alertBox = $('#scanAlert'); alertBox.classList.remove('show');
  if (!code.trim()) { $('#scanAlertText').textContent = 'Paste Python code first.'; alertBox.classList.add('show'); return; }
  const btn = $('#scanRun'); btn.disabled = true;
  try {
    const r = await fetch('/api/scan', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({code})});
    const d = await r.json();
    if (!r.ok || !d.success) throw new Error(d.error || 'Scan failed');
    lastScan = d;
    const card = $('#scanResult'); card.style.display = '';
    const issues = d.issues || [];
    const counts = {error:0, warning:0, style:0};
    issues.forEach(it => { const k = counts[it.severity] != null ? it.severity : 'style'; counts[k]++; });
    $('#scanBadges').innerHTML =
      '<span class="pill ' + (counts.error ? 'fail' : 'pass') + '">' + counts.error + ' errors</span>' +
      '<span class="pill ' + (counts.warning ? 'warn' : 'neutral') + '">' + counts.warning + ' warnings</span>' +
      '<span class="pill neutral">' + counts.style + ' style</span>';

    const list = $('#scanPane-issues');
    if (!issues.length) list.innerHTML = '<div class="empty">No issues found — code looks clean.</div>';
    else list.innerHTML = issues.map(it => {
      const sev = it.severity || 'warning';
      return '<div class="issue"><span class="sev ' + esc(sev) + '"></span><div class="issue-main"><div class="issue-title">' + esc(it.type || 'Issue') +
        (it.line ? '<span class="issue-line">line ' + esc(it.line) + '</span>' : '') + '</div><div class="issue-msg">' + esc(it.message || '') + '</div>' +
        (it.fix ? '<div class="issue-fix">' + esc(it.fix) + '</div>' : '') + '</div></div>';
    }).join('');

    $('#scanPane-fixed').innerHTML = d.fixed_code
      ? '<div class="md"><pre class="code"><code>' + esc(d.fixed_code) + '</code></pre></div>' +
        '<div class="actions"><button class="btn btn-outline" id="scanCopyFixed"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg> Copy fixed code</button></div>'
      : '<div class="empty">No fixed code available.</div>';
    const cf = $('#scanCopyFixed');
    if (cf) cf.addEventListener('click', () => copyText(d.fixed_code, 'Fixed code copied'));
    $('#scanSummary').innerHTML = mdToHtml(d.summary || '');
    switchTab('#scanTabs', 'issues');
    card.scrollIntoView({behavior:'smooth', block:'nearest'});
  } catch(err) {
    $('#scanAlertText').textContent = err.message || 'Connection error — server may be offline';
    alertBox.classList.add('show');
  } finally { btn.disabled = false; }
}
$('#scanRun').addEventListener('click', runScanner);
$('#scanInput').addEventListener('keydown', e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); runScanner(); } });
$('#scanClear').addEventListener('click', () => { $('#scanInput').value = ''; $('#scanResult').style.display = 'none'; $('#scanAlert').classList.remove('show'); });
$('#scanFile').addEventListener('change', e => {
  const f = e.target.files && e.target.files[0];
  if (!f) return;
  const reader = new FileReader();
  reader.onload = () => { $('#scanInput').value = String(reader.result || ''); toast('Loaded ' + f.name, 'ok'); };
  reader.onerror = () => toast('Could not read file', 'err');
  reader.readAsText(f);
  e.target.value = '';
});

/* ---------- INFRASTRUCTURE ---------- */
const INFRA = [
  {id:'infrastructure', name:'Infrastructure Analyzer', role:'System health & architecture', desc:'CPU, memory, disk, network, processes, Docker and containers.', color:'green', icon:'<rect x="2" y="3" width="20" height="7" rx="2"/><rect x="2" y="14" width="20" height="7" rx="2"/><line x1="6" y1="6.5" x2="6.01" y2="6.5"/><line x1="6" y1="17.5" x2="6.01" y2="17.5"/>'},
  {id:'security', name:'Security Auditor', role:'Security & compliance', desc:'Open ports, active connections, risky services and hardening tips.', color:'red', icon:'<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>'},
  {id:'performance', name:'Performance Optimizer', role:'Performance tuning', desc:'Find bottlenecks, top resource consumers and quick wins.', color:'blue', icon:'<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>'},
  {id:'cost', name:'Cost Manager', role:'Cost optimization', desc:'Estimate monthly cost from machine size and spot idle capacity.', color:'amber', icon:'<line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>'},
  {id:'incident', name:'Incident Responder', role:'Incident management', desc:'Severity, immediate mitigation steps and prevention checklist.', color:'red', icon:'<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>'}
];
let selectedInfra = 'infrastructure';
function renderInfraCards(){
  const grid = $('#infraGrid');
  grid.innerHTML = INFRA.map(a =>
    '<button type="button" class="icard' + (a.id === selectedInfra ? ' selected' : '') + '" data-agent="' + a.id + '">' +
      '<div class="icard-top"><span class="icard-ico ' + a.color + '"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + a.icon + '</svg></span>' +
      '<div><div class="icard-name">' + a.name + '</div><div class="icard-role">' + a.role + '</div></div></div>' +
      '<div class="icard-desc">' + a.desc + '</div></button>'
  ).join('');
  $$('.icard', grid).forEach(c => c.addEventListener('click', () => {
    selectedInfra = c.dataset.agent; renderInfraCards();
  }));
}
renderInfraCards();
const infraNames = Object.fromEntries(INFRA.map(a => [a.id, a.name]));
const infraIcons = {infrastructure:'▣', security:'⛨', performance:'⚡', cost:'$', incident:'!'};

function infraRow(agentId){
  const row = document.createElement('div');
  row.className = 'audit-row'; row.id = 'infra-row-' + agentId;
  row.innerHTML = '<div class="audit-head"><span class="ai-ico pending">' + infraIcons[agentId] + '</span>' +
    '<span class="ai-name">' + esc(infraNames[agentId]) + '</span>' +
    '<span class="pill neutral mode-pill">queued</span>' +
    '<span class="dur"></span>' +
    '<button class="btn-icon copy-infra" title="Copy output" aria-label="Copy output" style="display:none"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg></button></div>' +
    '<div class="audit-body"><div class="md"></div></div>';
  row.querySelector('.audit-head').addEventListener('click', e => {
    if (e.target.closest('.copy-infra')) return;
    row.classList.toggle('open');
  });
  return row;
}
function setInfraRow(agentId, state, info){
  const row = $('#infra-row-' + agentId);
  if (!row) return;
  const ico = row.querySelector('.ai-ico'), modePill = row.querySelector('.mode-pill'), dur = row.querySelector('.dur');
  ico.className = 'ai-ico ' + state;
  if (state === 'running') { ico.textContent = '…'; modePill.className = 'pill running mode-pill'; modePill.innerHTML = '<span class="sp"></span> running'; }
  else if (state === 'done') { ico.textContent = '✓'; }
  else if (state === 'fail') { ico.textContent = '✗'; modePill.className = 'pill fail mode-pill'; modePill.textContent = 'failed'; }
  if (info) {
    modePill.className = 'pill ' + (info.mode === 'ai' ? 'pass' : 'info') + ' mode-pill';
    modePill.textContent = info.mode === 'ai' ? 'AI' : 'Offline';
    dur.textContent = info.ms != null ? fmtDur(info.ms) : '';
    const body = row.querySelector('.audit-body .md');
    body.innerHTML = mdToHtml(info.output || '');
    const copyBtn = row.querySelector('.copy-infra');
    copyBtn.style.display = '';
    copyBtn.addEventListener('click', e => { e.stopPropagation(); copyText(info.output || '', 'Output copied'); });
    row.classList.add('open');
  }
}

async function runInfraAgent(agentId){
  const row = infraRow(agentId);
  const container = $('#infraResults');
  const existing = $('#infra-row-' + agentId);
  if (existing) existing.remove();
  container.appendChild(row);
  setInfraRow(agentId, 'running');
  const start = performance.now();
  try {
    const body = agentId === 'incident' ? {description: $('#infraIncident').value.trim()} : {};
    const r = await fetch('/api/infrastructure/' + agentId, {
      method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(body)
    });
    const d = await r.json();
    const ms = performance.now() - start;
    if (!d.success) throw new Error(d.error || 'Agent failed');
    const result = d.result || {};
    setInfraRow(agentId, 'done', {mode: d.mode || 'ai', ms, output: result.output || JSON.stringify(result, null, 2)});
    if (d.warning) toast('Offline mode — AI unavailable, showing local checks', '');
  } catch(err) {
    setInfraRow(agentId, 'fail', {mode:'error', ms: performance.now() - start, output:'Error: ' + (err.message || 'request failed')});
  }
}
$('#infraRun').addEventListener('click', async () => {
  const runBtn = $('#infraRun'), auditBtn = $('#infraAudit');
  runBtn.disabled = true; auditBtn.disabled = true;
  try { await runInfraAgent(selectedInfra); }
  finally { runBtn.disabled = false; auditBtn.disabled = false; }
});
$('#infraAudit').addEventListener('click', async () => {
  const runBtn = $('#infraRun'), auditBtn = $('#infraAudit');
  runBtn.disabled = true; auditBtn.disabled = true;
  $('#infraResults').innerHTML = '';
  try {
    for (const a of INFRA) {
      await runInfraAgent(a.id);
    }
    toast('Full audit complete', 'ok');
  } finally { runBtn.disabled = false; auditBtn.disabled = false; }
});

/* ---------- API view ---------- */
async function loadApiDocs(){
  const tbody = $('#apiTable tbody');
  try {
    const r = await fetch('/api');
    const d = await r.json();
    const eps = d.endpoints || {};
    tbody.innerHTML = Object.keys(eps).map(path => {
      const desc = String(eps[path] || '');
      const m = desc.match(/^(GET|POST)\s*-\s*(.*)$/i);
      const method = m ? m[1].toUpperCase() : (path === '/' || path === '/api' || path === '/api/agents' ? 'GET' : 'POST');
      const text = m ? m[2] : desc;
      return '<tr><td style="white-space:nowrap"><span class="method ' + method.toLowerCase() + '">' + method + '</span> <span class="endpoint-path">' + esc(path) + '</span></td><td class="endpoint-desc">' + esc(text) + '</td></tr>';
    }).join('');
    const h = await fetch('/health');
    const hd = await h.json();
    $('#apiHealth').innerHTML = Object.keys(hd).map(k => '<div><span style="color:var(--muted)">' + esc(k) + ':</span> ' + esc(hd[k]) + '</div>').join('');
  } catch(e) {
    tbody.innerHTML = '<tr><td class="endpoint-desc">Could not load API docs. Server may be offline.</td></tr>';
    $('#apiHealth').textContent = 'offline';
  }
}
loadApiDocs();

})();
</script>
</body>
</html>
"""

INFRASTRUCTURE_HTML = INDEX_HTML
