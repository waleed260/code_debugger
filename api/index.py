from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys
import traceback
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Add api directory to path for local imports
sys.path.insert(0, str(Path(__file__).parent))
import html_content

# Lazy imports - only load when needed to avoid cold start failures
_orchestrator = None
_infra_orchestrator = None

def get_orchestrator():
    global _orchestrator
    if _orchestrator is None:
        from code_debugger import SyncDebuggingOrchestrator
        _orchestrator = SyncDebuggingOrchestrator(db_path="/tmp/debug_sessions.db")
    return _orchestrator

def get_infra_orchestrator():
    global _infra_orchestrator
    if _infra_orchestrator is None:
        from code_debugger.infra_orchestrator import SyncInfrastructureOrchestrator
        _infra_orchestrator = SyncInfrastructureOrchestrator()
    return _infra_orchestrator

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return html_content.INDEX_HTML

@app.route('/infrastructure')
def infrastructure_ui():
    return html_content.INFRASTRUCTURE_HTML

@app.route('/api')
def api_docs():
    return jsonify({
        "name": "Code Debugger & Infrastructure Management API",
        "version": "2.0",
        "description": "Multi-agent system for debugging and infrastructure management",
        "endpoints": {
            "/": "Web UI",
            "/api": "API documentation",
            "/health": "Health check",
            "/debug": "POST - Debug an error with the AI agents (falls back to offline explanation)",
            "/api/debug": "POST - Debug an error (alias)",
            "/api/explain": "POST - Explain any error in any language (offline, no LLM)",
            "/api/scan": "POST - Scan Python source code for bugs and generate fixed code (offline)",
            "/api/sessions": "GET - List recent debugging sessions",
            "/api/agents": "GET - Get debugging agents info",
            "/api/infrastructure/<agent>": "POST - Run infrastructure agent (AI, with offline fallback)",
            "/api/infrastructure/full-audit": "POST - Run full infrastructure audit",
            "/infrastructure": "GET - Infrastructure management UI"
        }
    })

@app.route('/health')
def health():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "code-debugger-infrastructure",
        "version": "2.0"
    })

@app.route('/debug', methods=['POST'])
@app.route('/api/debug', methods=['POST'])
def debug_error():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        if 'error_trace' not in data:
            return jsonify({"error": "Missing required field: error_trace"}), 400

        error_context = {
            'error_trace': data.get('error_trace'),
            'failing_file': data.get('failing_file', 'unknown'),
            'failing_line': data.get('failing_line'),
            'inputs': data.get('inputs', {}),
            'codebase_path': data.get('codebase_path', '.')
        }

        from code_debugger.error_explainer import explain_error
        explanation = explain_error(
            error_context['error_trace'],
            failing_file=error_context.get('failing_file') or '',
            failing_line=error_context.get('failing_line'),
            language=data.get('language'),
        )

        try:
            orchestrator = get_orchestrator()
            result = orchestrator.run_full_debugging_cycle(error_context)
            return jsonify({
                "success": True,
                "mode": "ai",
                "validation_passed": result['validation_passed'],
                "final_report": result['final_report'],
                "agents_used": [item['agent'] for item in result['session_history']],
                "root_cause_analysis": result['root_cause_analysis']['final_output'],
                "solution_architecture": result['solution_architecture']['final_output'],
                "reliability_validation": result['reliability_validation']['final_output'],
                "explanation": explanation.to_dict(),
                "explanation_markdown": explanation.to_markdown(),
            })
        except Exception as agent_error:
            # AI pipeline unavailable (bad/missing API key, network, quota).
            # Still return the offline explanation so the UI stays useful.
            return jsonify({
                "success": False,
                "mode": "offline",
                "error": f"AI agents unavailable: {agent_error}",
                "final_report": explanation.to_markdown(),
                "agents_used": [],
                "explanation": explanation.to_dict(),
                "explanation_markdown": explanation.to_markdown(),
            })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "type": type(e).__name__
        }), 500

@app.route('/api/explain', methods=['POST'])
@app.route('/v2/explain', methods=['POST'])
def explain_error_endpoint():
    """Explain any error in any language. Offline, no LLM or API key needed."""
    try:
        data = request.get_json()
        if not data or 'error_trace' not in data:
            return jsonify({"error": "Missing required field: error_trace"}), 400

        from code_debugger.error_explainer import explain_error
        explanation = explain_error(
            data.get('error_trace', ''),
            failing_file=data.get('failing_file', ''),
            failing_line=data.get('failing_line'),
            language=data.get('language'),
            code_context=data.get('code_context', ''),
        )
        return jsonify({
            **explanation.to_dict(),
            "markdown": explanation.to_markdown(),
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e), "type": type(e).__name__}), 500


@app.route('/api/scan', methods=['POST'])
def scan_source_code():
    """Scan Python source code for bugs and generate fixed code. Offline, no LLM."""
    try:
        data = request.get_json()
        code = (data or {}).get('code', '')
        if not code.strip():
            return jsonify({"success": False, "error": "Missing required field: code"}), 400

        from code_debugger.v1_agents import _analyze_source_code
        analysis = _analyze_source_code(code)
        return jsonify({"success": True, **_analysis_response(analysis)})
    except Exception as e:
        return jsonify({"success": False, "error": str(e), "type": type(e).__name__}), 500


def _analysis_response(analysis: dict) -> dict:
    return {
        "issues": analysis.get('issues', []),
        "has_errors": analysis.get('has_errors', False),
        "has_fix": analysis.get('has_fix', False),
        "fixed_code": analysis.get('fixed_code', ''),
        "summary": analysis.get('summary', ''),
    }


@app.route('/api/sessions', methods=['GET'])
def list_sessions():
    """List recent debugging sessions (newest first)."""
    try:
        sessions = get_orchestrator().list_all_sessions()
        return jsonify({"success": True, "sessions": sessions[:50]})
    except Exception as e:
        return jsonify({"success": True, "sessions": [], "warning": str(e)})


@app.route('/api/languages', methods=['GET'])
def list_explain_languages():
    from code_debugger.error_explainer import supported_languages
    return jsonify({"languages": supported_languages()})


@app.route('/api/agents', methods=['GET'])
def get_agents():
    return jsonify({
        "debugging_agents": [
            {
                "name": "Debug Sleuth",
                "role": "Root Cause Analysis",
                "capabilities": [
                    "Forensic-level stack trace analysis",
                    "Extended code context (20-30 lines)",
                    "Dependency & import analysis",
                    "Data flow tracing",
                    "Pattern recognition",
                    "Concurrency detection",
                    "Multiple hypotheses with confidence"
                ]
            },
            {
                "name": "Solution Architect",
                "role": "Fix Generation",
                "capabilities": [
                    "Multiple solution approaches (Quick/Robust/Ideal)",
                    "SOLID principles application",
                    "Comprehensive test suites",
                    "Performance analysis",
                    "Backward compatibility",
                    "Security-first design"
                ]
            },
            {
                "name": "Reliability Engineer",
                "role": "Validation",
                "capabilities": [
                    "10+ code smell patterns",
                    "8+ security checks",
                    "5-category quality scoring",
                    "Operational readiness",
                    "Compliance verification",
                    "Pass/fail with feedback"
                ]
            }
        ],
        "infrastructure_agents": [
            {
                "name": "Infrastructure Analyzer",
                "role": "System Health & Architecture",
                "capabilities": [
                    "Resource monitoring (CPU, Memory, Disk, Network)",
                    "Container health checks",
                    "Network analysis",
                    "Capacity planning",
                    "Architecture review"
                ]
            },
            {
                "name": "Security Auditor",
                "role": "Security & Compliance",
                "capabilities": [
                    "Port scanning",
                    "SSL/TLS certificate checks",
                    "Vulnerability assessment",
                    "Compliance auditing (PCI DSS, GDPR, HIPAA)",
                    "Security scoring"
                ]
            },
            {
                "name": "Performance Optimizer",
                "role": "Performance Tuning",
                "capabilities": [
                    "Bottleneck detection",
                    "Resource optimization",
                    "Performance analysis",
                    "Load balancing review",
                    "Optimization recommendations"
                ]
            },
            {
                "name": "Cost Manager",
                "role": "Cost Optimization",
                "capabilities": [
                    "Cost breakdown analysis",
                    "Waste identification",
                    "Savings recommendations",
                    "ROI analysis",
                    "Budget management"
                ]
            },
            {
                "name": "Incident Responder",
                "role": "Incident Management",
                "capabilities": [
                    "Proactive monitoring",
                    "Anomaly detection",
                    "Root cause analysis",
                    "Mitigation steps",
                    "Prevention measures"
                ]
            }
        ]
    })

@app.route('/api/infrastructure/full-audit', methods=['POST'])
def run_full_infrastructure_audit():
    try:
        result = get_infra_orchestrator().run_full_infrastructure_audit()
        return jsonify({"success": True, "mode": "ai", "result": result})
    except Exception as e:
        # Offline fallback: run deterministic local checks for all 5 agents.
        from code_debugger.infra_local import analyze_infrastructure_locally
        local = {}
        for key in ('infrastructure', 'security', 'performance', 'cost', 'incident'):
            try:
                local[key] = analyze_infrastructure_locally(key)
            except Exception as local_error:
                local[key] = {"agent": key, "output": f"Local analysis failed: {local_error}"}
        return jsonify({
            "success": True,
            "mode": "offline",
            "warning": f"AI agents unavailable ({e}); showing offline local analysis.",
            "result": local,
        })


@app.route('/api/infrastructure/<agent_type>', methods=['POST'])
def run_infrastructure_agent(agent_type):
    data = request.get_json(silent=True) or {}
    description = data.get('description')
    valid = ('infrastructure', 'security', 'performance', 'cost', 'incident')
    if agent_type not in valid:
        return jsonify({"success": False, "error": f"Unknown agent type: {agent_type}"}), 400
    try:
        orch = get_infra_orchestrator()
        agents = {
            'infrastructure': orch.run_infrastructure_analysis,
            'security': orch.run_security_audit,
            'performance': orch.run_performance_optimization,
            'cost': orch.run_cost_analysis,
            'incident': lambda: orch.run_incident_response(description),
        }
        result = agents[agent_type]()
        return jsonify({"success": True, "mode": "ai", "result": result})
    except Exception as e:
        try:
            from code_debugger.infra_local import analyze_infrastructure_locally
            result = analyze_infrastructure_locally(agent_type, description)
            return jsonify({
                "success": True,
                "mode": "offline",
                "warning": f"AI agent unavailable ({e}); showing offline local analysis.",
                "result": result,
            })
        except Exception as local_error:
            return jsonify({"success": False, "error": str(local_error), "type": type(local_error).__name__}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
