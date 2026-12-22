"""
FastAPI Server — Async-native API with websocket streaming

Vercel-ready: mounts all routes under /v2 prefix for proper URL routing.
"""

import os
import sys
import json
import asyncio
import uuid
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from code_debugger import DebuggingOrchestratorV2, DebugSessionConfig
from code_debugger.observability import ObservabilityTracker
from code_debugger.sandbox import ExecutionSandbox, Language
from code_debugger.error_explainer import explain_error, supported_languages


app = FastAPI(
    title="Code Debugger API",
    description="Autonomous multi-language AI debugging platform",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

_orchestrator = None
_observability = ObservabilityTracker()

router = APIRouter(prefix="/v2")


def get_orchestrator() -> DebuggingOrchestratorV2:
    global _orchestrator
    if _orchestrator is None:
        config = DebugSessionConfig(
            enable_sandbox=True,
            enable_rag=True,
            enable_observability=True,
            enable_autonomous_repair=True,
        )
        _orchestrator = DebuggingOrchestratorV2(
            config=config,
            db_path="/tmp/debug_sessions_v2.db",
        )
    return _orchestrator


class DebugRequest(BaseModel):
    error_trace: str = Field(..., description="Error trace or stack trace")
    failing_file: str = Field("unknown", description="Path to the failing file")
    failing_line: Optional[int] = Field(None, description="Line number of the error")
    codebase_path: str = Field(".", description="Project root path")
    language: Optional[str] = Field(None, description="Programming language (auto-detected if omitted)")
    enable_sandbox: bool = Field(True, description="Execute code in sandbox for validation")
    enable_repair_loop: bool = Field(True, description="Enable autonomous repair iterations")


class DebugResponse(BaseModel):
    success: bool
    session_id: str
    validation_passed: bool
    confidence_score: float
    repair_iterations: int
    agent_timeline: List[Dict[str, Any]]
    final_report: str
    diff: Optional[str] = None
    root_cause: Optional[str] = None
    fix_proposal: Optional[str] = None
    explanation: Optional[Dict[str, Any]] = None


class ExplainRequest(BaseModel):
    error_trace: str = Field(..., description="Error output or stack trace (any language)")
    failing_file: str = Field("", description="Path to the failing file (optional)")
    failing_line: Optional[int] = Field(None, description="Line number of the error (optional)")
    language: Optional[str] = Field(None, description="Language (auto-detected if omitted)")
    code_context: str = Field("", description="Code lines around the error (optional)")


class IncidentRequest(BaseModel):
    description: str = Field(..., description="Incident description")


@router.get("/", response_class=HTMLResponse)
async def root():
    return HTMLResponse(content=INDEX_HTML)


@router.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "code-debugger-v2",
        "version": "2.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@router.post("/debug", response_model=DebugResponse)
async def debug(req: DebugRequest):
    orchestrator = get_orchestrator()
    error_context = {
        "error_trace": req.error_trace,
        "failing_file": req.failing_file,
        "failing_line": req.failing_line,
        "codebase_path": req.codebase_path,
        "language": req.language,
    }
    result = await orchestrator.run_full_debugging_cycle(error_context)
    return DebugResponse(
        success=result.get("success", False),
        session_id=result.get("session_id", ""),
        validation_passed=result.get("validation_passed", False),
        confidence_score=result.get("confidence_score", 0.0),
        repair_iterations=result.get("repair_iterations", 0),
        agent_timeline=result.get("agent_timeline", []),
        final_report=result.get("final_report", ""),
        diff=result.get("diff"),
        root_cause=result.get("root_cause"),
        fix_proposal=result.get("fix_proposal"),
        explanation=result.get("explanation"),
    )


@router.post("/explain")
async def explain(req: ExplainRequest):
    """Explain any error in any language (offline, no LLM call)."""
    explanation = explain_error(
        req.error_trace,
        failing_file=req.failing_file,
        failing_line=req.failing_line,
        language=req.language,
        code_context=req.code_context,
    )
    return {
        **explanation.to_dict(),
        "markdown": explanation.to_markdown(),
        "supported_languages": supported_languages(),
    }


@router.get("/languages")
async def list_languages():
    return {"languages": supported_languages()}


@router.get("/metrics")
async def get_metrics():
    report = _observability.get_report()
    return {
        "total_sessions": report.total_sessions,
        "success_rate": report.success_rate,
        "avg_duration_ms": report.avg_duration_ms,
        "total_tokens": report.total_tokens,
        "agent_stats": report.agent_stats,
        "error_distribution": report.error_distribution,
        "top_errors": report.top_errors,
    }


@router.get("/agents")
async def list_agents():
    return {
        "debug_agents": [
            {"name": "StackTraceAgent", "role": "Traceback parsing"},
            {"name": "DependencyAgent", "role": "Dependency analysis"},
            {"name": "RuntimeAgent", "role": "Runtime state analysis"},
            {"name": "DataFlowAgent", "role": "Data flow tracing"},
            {"name": "FixGenerationAgent", "role": "Fix generation"},
            {"name": "ValidationAgent", "role": "Fix validation"},
            {"name": "RegressionAgent", "role": "Regression detection"},
            {"name": "SecurityImpactAgent", "role": "Security analysis"},
            {"name": "PerformanceImpactAgent", "role": "Performance analysis"},
            {"name": "RefactorAgent", "role": "Code quality improvement"},
        ],
        "infra_agents": [
            {"name": "Infrastructure Analyzer", "role": "System health"},
            {"name": "Security Auditor", "role": "Security scanning"},
            {"name": "Performance Optimizer", "role": "Performance tuning"},
            {"name": "Cost Manager", "role": "Cost optimization"},
            {"name": "Incident Responder", "role": "Incident response"},
        ],
        "db_agents": [
            {"name": "SQLQueryOptimizer", "role": "SQL optimization"},
            {"name": "MigrationValidator", "role": "Migration safety"},
            {"name": "SchemaAnalyzer", "role": "Schema analysis"},
            {"name": "TransactionAgent", "role": "Transaction analysis"},
            {"name": "ORMMapperAgent", "role": "ORM optimization"},
        ],
    }


@router.websocket("/ws/debug")
async def websocket_debug(websocket: WebSocket):
    await websocket.accept()
    try:
        data = await websocket.receive_json()
        error_trace = data.get("error_trace", "")
        failing_file = data.get("failing_file", "unknown")

        await websocket.send_json({"type": "status", "stage": "starting", "message": "Starting multi-agent debugging pipeline..."})

        orchestrator = get_orchestrator()

        await websocket.send_json({"type": "status", "stage": "enrichment", "message": "Stage 1/4: Fast pattern detection & RAG enrichment..."})
        await asyncio.sleep(0.5)

        await websocket.send_json({"type": "status", "stage": "analysis", "message": "Stage 2/4: Running 10 specialized agents for root cause analysis..."})
        await asyncio.sleep(0.5)

        await websocket.send_json({"type": "status", "stage": "agents", "agents": [
            "StackTraceAgent", "DependencyAgent", "RuntimeAgent", "DataFlowAgent",
            "FixGenerationAgent", "ValidationAgent", "RegressionAgent",
            "SecurityImpactAgent", "PerformanceImpactAgent", "RefactorAgent",
        ]})
        await asyncio.sleep(0.5)

        result = await orchestrator.run_full_debugging_cycle({
            "error_trace": error_trace,
            "failing_file": failing_file,
            "codebase_path": data.get("codebase_path", "."),
        })

        await websocket.send_json({
            "type": "result",
            "success": result.get("success", False),
            "validation_passed": result.get("validation_passed", False),
            "confidence_score": result.get("confidence_score", 0.0),
            "repair_iterations": result.get("repair_iterations", 0),
            "final_report": result.get("final_report", ""),
            "diff": result.get("diff", ""),
            "explanation": result.get("explanation"),
        })
    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({"type": "error", "message": str(e)})


app.include_router(router)


INDEX_HTML = """<!DOCTYPE html>
<html lang="en" style="color-scheme:dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<meta name="theme-color" content="#09090b">
<title>Code Debugger — Advanced Pipeline</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600;14..32,700&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{margin:0;padding:0;box-sizing:border-box}
:root{--bg:#09090b;--surface:#111113;--elevated:#1a1a1e;--border:#27272a;--text:#fafafa;--secondary:#a1a1aa;--muted:#52525b;--accent:#10b981;--accent-dim:rgba(16,185,129,0.08);--accent-glow:rgba(16,185,129,0.12);--accent-b:rgba(16,185,129,0.06);--danger:#ef4444;--danger-dim:rgba(239,68,68,0.08);--warning:#f59e0b;--info:#06b6d4;--font:'Inter',sans-serif;--mono:'JetBrains Mono',monospace;--radius:14px;--sm:8px;--ease:0.2s cubic-bezier(0.16,1,0.3,1)}
body{font-family:var(--font);background:var(--bg);color:var(--text);min-height:100vh;font-size:14px;line-height:1.6;-webkit-font-smoothing:antialiased;display:flex;flex-direction:column;position:relative;overflow-x:hidden}
body::before{content:'';position:fixed;inset:0;background:radial-gradient(ellipse at 50% 0%,rgba(16,185,129,0.025) 0%,transparent 60%),repeating-linear-gradient(90deg,transparent,transparent 48px,rgba(255,255,255,0.006) 48px,rgba(255,255,255,0.006) 49px);pointer-events:none;z-index:0}
::selection{background:var(--accent);color:#09090b}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:6px}
.container{max-width:800px;margin:0 auto;padding:44px 24px 32px;width:100%;flex:1;position:relative;z-index:1}
header{display:flex;align-items:center;justify-content:space-between;margin-bottom:36px}
.header-left{display:flex;align-items:center;gap:10px}
.logo-icon{width:34px;height:34px;border-radius:9px;background:linear-gradient(135deg,var(--accent),rgba(16,185,129,0.5));display:flex;align-items:center;justify-content:center;font-size:12px;color:#09090b;font-weight:700;font-family:var(--mono);position:relative}
.logo-text{font-size:1rem;font-weight:600;letter-spacing:-0.02em}
.header-right{display:flex;align-items:center;gap:8px}
.header-right a{padding:6px 12px;border:1px solid var(--border);border-radius:8px;font-size:0.6rem;color:var(--muted);text-decoration:none;transition:all var(--ease);font-weight:500}
.header-right a:hover{color:var(--accent);border-color:var(--accent);background:var(--accent-b)}
.pipeline-status{display:flex;align-items:center;gap:10px;margin-bottom:20px;padding:10px 16px;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius)}
.pipeline-status .stages{display:flex;gap:6px;flex:1;flex-wrap:wrap}
.pipeline-status .stage{display:flex;align-items:center;gap:5px;font-size:0.58rem;font-family:var(--mono);color:var(--muted);padding:3px 8px;border-radius:5px;background:var(--elevated);border:1px solid var(--border);opacity:0.35;transition:all 0.3s ease}
.pipeline-status .stage.active{opacity:1;border-color:var(--accent);background:var(--accent-dim);color:var(--accent)}
.pipeline-status .stage.done{opacity:1;border-color:var(--accent);background:var(--accent-b);color:var(--secondary)}
.pipeline-status .stage .pulse{width:5px;height:5px;border-radius:50%;background:var(--accent);animation:pl 1.2s ease-in-out infinite}
@keyframes pl{0%,100%{opacity:1;transform:scale(1)}50%{opacity:0.3;transform:scale(0.6)}}
.input-shell{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);transition:border-color 0.3s ease,box-shadow 0.3s ease}
.input-shell:focus-within{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent-dim),0 0 30px var(--accent-glow)}
textarea{width:100%;background:transparent;border:none;padding:14px 16px 10px;font-family:var(--mono);font-size:0.82rem;color:var(--text);resize:vertical;min-height:80px;max-height:280px;line-height:1.6}
textarea:focus{outline:none}
textarea::placeholder{color:var(--muted)}
.input-footer{display:flex;align-items:center;justify-content:space-between;padding:4px 16px 10px}
.input-footer .hint{font-size:0.58rem;color:var(--muted);font-family:var(--mono)}
.input-footer .hint kbd{display:inline-flex;padding:1px 5px;background:var(--elevated);border:1px solid var(--border);border-radius:3px;font-family:var(--mono);font-size:0.5rem;color:var(--secondary);margin:0 2px}
.send-btn{width:32px;height:32px;border-radius:8px;border:none;background:var(--accent);color:#09090b;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:all var(--ease)}
.send-btn:hover{box-shadow:0 0 20px var(--accent-glow);transform:translateY(-1px)}
.send-btn:disabled{opacity:0.2;cursor:default;transform:none;box-shadow:none}
.send-btn svg{width:15px;height:15px}
.result-card{display:none;margin-top:16px;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);overflow:hidden}
.result-card.show{display:block;animation:rs 0.35s cubic-bezier(0.16,1,0.3,1)}
@keyframes rs{0%{opacity:0;transform:translateY(8px)}100%{opacity:1;transform:translateY(0)}}
.result-header{display:flex;align-items:center;justify-content:space-between;padding:14px 20px;border-bottom:1px solid var(--border)}
.result-header .left{display:flex;align-items:center;gap:10px}
.result-header .left span{font-size:0.6rem;color:var(--muted);font-family:var(--mono)}
.result-header .right{display:flex;align-items:center;gap:8px}
.pill{display:inline-flex;align-items:center;gap:4px;padding:3px 12px;border-radius:20px;font-size:0.6rem;font-weight:600}
.pill svg{width:10px;height:10px}
.pill.pass{background:var(--accent-dim);color:var(--accent);border:1px solid rgba(16,185,129,0.25)}
.pill.fail{background:var(--danger-dim);color:var(--danger);border:1px solid rgba(239,68,68,0.25)}
.pill.running{background:var(--accent-dim);color:var(--accent);border:1px solid rgba(16,185,129,0.25)}
.pill.running .sp{width:8px;height:8px;border:1.5px solid var(--accent);border-top-color:transparent;border-radius:50%;animation:s 0.6s linear infinite}
@keyframes s{to{transform:rotate(360deg)}}
.result-body{padding:16px 20px 20px}
.result-pre{background:var(--elevated);border:1px solid var(--border);border-radius:8px;padding:16px;font-family:var(--mono);font-size:0.68rem;line-height:1.6;white-space:pre-wrap;max-height:480px;overflow-y:auto;color:var(--secondary)}
.result-pre::-webkit-scrollbar{width:4px}
.result-pre::-webkit-scrollbar-track{background:transparent}
.result-pre::-webkit-scrollbar-thumb{background:var(--border);border-radius:2px}
.result-meta{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.result-meta span{display:inline-flex;align-items:center;gap:4px;padding:3px 10px;background:var(--elevated);border:1px solid var(--border);border-radius:6px;font-size:0.58rem;color:var(--muted);font-family:var(--mono)}
.result-meta span i{font-style:normal;color:var(--secondary);font-weight:500}
.timeline{display:none;margin-top:16px;flex-direction:column;gap:4px}
.timeline.show{display:flex}
.tl-item{display:flex;align-items:center;gap:10px;padding:7px 12px;background:var(--surface);border:1px solid var(--border);border-radius:8px;font-size:0.62rem;font-family:var(--mono);color:var(--muted);opacity:0;animation:tli 0.3s ease forwards}
@keyframes tli{to{opacity:1}}
.tl-item .tl-dot{width:6px;height:6px;border-radius:50%;background:var(--accent);flex-shrink:0}
.tl-item .tl-name{flex:1;color:var(--secondary)}
.tl-item .tl-dur{color:var(--muted);font-size:0.55rem}
.error-box{display:none;margin-top:12px;align-items:flex-start;gap:8px;padding:10px 14px;background:var(--danger-dim);border:1px solid rgba(239,68,68,0.2);border-radius:8px;font-size:0.68rem;color:var(--danger);font-family:var(--mono)}
.error-box.show{display:flex}
.error-box svg{width:14px;height:14px;flex-shrink:0;margin-top:1px}
footer{margin-top:auto;padding:20px 24px;text-align:center;font-size:0.55rem;color:var(--muted);border-top:1px solid var(--border);position:relative;z-index:1}
@media(max-width:640px){.container{padding:24px 14px 20px}.pipeline-status .stages{gap:4px}.pipeline-status .stage{font-size:0.5rem;padding:2px 6px}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:0.01ms!important;animation-iteration-count:1!important;transition-duration:0.01ms!important}}
</style>
</head>
<body>
<div class="container">
<header>
<div class="header-left">
<div class="logo-icon">v2</div>
<div class="logo-text">Code Debugger</div>
</div>
<div class="header-right">
<a href="/">Main</a>
<a href="/infrastructure">Infrastructure</a>
</div>
</header>
<div class="pipeline-status">
<div class="stages" id="stages">
<span class="stage active" data-stage="enrich"><span class="pulse"></span> Enrich</span>
<span class="stage" data-stage="rca"><span class="pulse"></span> RCA</span>
<span class="stage" data-stage="fix"><span class="pulse"></span> Fix</span>
<span class="stage" data-stage="validate"><span class="pulse"></span> Validate</span>
<span class="stage" data-stage="security"><span class="pulse"></span> Security</span>
<span class="stage" data-stage="repair"><span class="pulse"></span> Repair</span>
</div>
</div>
<div class="input-shell">
<textarea id="input" rows="3" placeholder="Paste an error trace..." autocomplete="off" spellcheck="false">Traceback (most recent call last):
  File "app.py", line 5, in process_data
    return items[index] + items[index + 1]
IndexError: list index out of range</textarea>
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
<div class="left"><span>// pipeline report</span></div>
<div class="right"><span class="pill running" id="statusPill"><span class="sp"></span> Processing</span></div>
</div>
<div class="result-body">
<pre class="result-pre" id="resultPre"></pre>
<div class="result-meta" id="resultMeta"></div>
</div>
</div>
<div class="timeline" id="timeline"></div>
</div>
<footer>v2 pipeline &middot; 10 specialized agents &middot; autonomous repair loop</footer>
<script>
const input=document.getElementById('input'),sendBtn=document.getElementById('sendBtn'),errorBox=document.getElementById('errorBox'),errorText=document.getElementById('errorText'),resultCard=document.getElementById('resultCard'),resultPre=document.getElementById('resultPre'),resultMeta=document.getElementById('resultMeta'),statusPill=document.getElementById('statusPill'),stages=document.querySelectorAll('.stage'),timeline=document.getElementById('timeline');
function autoResize(){input.style.height='auto';input.style.height=Math.min(input.scrollHeight,280)+'px'}
input.addEventListener('input',autoResize);
sendBtn.addEventListener('click',debug);
input.addEventListener('keydown',e=>{if(e.key==='Enter'&&(e.metaKey||e.ctrlKey)){e.preventDefault();debug()}});

const stageList=['enrich','rca','fix','validate','security','repair'];
function setStage(s){stages.forEach(st=>{st.classList.remove('active','done');const idx=stageList.indexOf(st.dataset.stage);const cur=stageList.indexOf(s);if(idx<cur){st.classList.add('done')}else if(idx===cur){st.classList.add('active')}})}

async function debug(){
const text=input.value.trim();if(!text)return;
sendBtn.disabled=true;errorBox.classList.remove('show');resultCard.classList.remove('show');resultPre.textContent='';resultMeta.textContent='';timeline.classList.remove('show');timeline.innerHTML='';
stages.forEach(s=>s.classList.remove('active','done'));
setStage('enrich');
try{
const r=await fetch('/v2/debug',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({error_trace:text,failing_file:'',failing_line:null})});
const d=await r.json();
setStage('repair');
if(d.success){
statusPill.className='pill '+(d.validation_passed?'pass':'fail');
statusPill.innerHTML=(d.validation_passed?'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg> PASS':'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg> FAIL');
resultPre.textContent=d.final_report||'No report generated.';
const meta=[];
if(d.confidence_score!==undefined)meta.push('<span>confidence <i>'+(d.confidence_score*100).toFixed(0)+'%</i></span>');
if(d.agent_timeline)meta.push('<span>agents <i>'+d.agent_timeline.length+'</i></span>');
if(d.repair_iterations!==undefined)meta.push('<span>repair iterations <i>'+d.repair_iterations+'</i></span>');
if(d.session_id)meta.push('<span>session <i>'+d.session_id.slice(0,8)+'</i></span>');
resultMeta.innerHTML=meta.join('');
resultCard.classList.add('show');resultCard.scrollIntoView({behavior:'smooth',block:'nearest'});
if(d.agent_timeline&&d.agent_timeline.length){timeline.innerHTML='';d.agent_timeline.forEach((a,i)=>{const div=document.createElement('div');div.className='tl-item';div.style.animationDelay=(i*0.05)+'s';div.innerHTML='<div class="tl-dot"></div><span class="tl-name">'+(a.agent||'Agent')+'</span><span class="tl-dur">'+(a.duration_ms?(a.duration_ms/1000).toFixed(1)+'s':'')+'</span>';timeline.appendChild(div)});timeline.classList.add('show')}
}else{errorText.textContent=d.detail||'Pipeline failed';errorBox.classList.add('show')}
}catch(e){errorText.textContent='Connection error — server may be offline';errorBox.classList.add('show')}
finally{sendBtn.disabled=false;input.focus()}}
</script>
</body>
</html>"""


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("api_v2.server:app", host="0.0.0.0", port=port, reload=True)


# Vercel deployment notes:
# - Routes are prefixed with /v2/ to match vercel.json routing
# - WebSocket endpoints will NOT work on Vercel (Python runtime limitation)
#   Use local uvicorn for WebSocket streaming
# - On Vercel, access: https://<project>.vercel.app/v2/ (UI)
#                       https://<project>.vercel.app/v2/debug (API)
#                       https://<project>.vercel.app/v2/health (health check)
# - Local dev: uvicorn api_v2.server:app --host 0.0.0.0 --port 8000 --reload
# - The V1 Flask API remains at root (/debug, /infrastructure, etc.)
