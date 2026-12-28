from __future__ import annotations
import html, json
from .models import AttributionReport
def to_json(r:AttributionReport)->str: return json.dumps(r.to_dict(),indent=2)
def to_html(r:AttributionReport)->str:
    rows="".join(f"<tr><td>{a.step_index}</td><td>{html.escape(', '.join(a.failure_types) or '-')}</td>"
      f"<td>{a.score:.3f}</td><td>{'yes' if a.counterfactual_success else 'no'}</td>"
      f"<td>{html.escape(a.explanation)}</td></tr>" for a in r.attributions)
    return ("<!doctype html><html><head><meta charset='utf-8'>"
      f"<title>Attribution {html.escape(r.task_id)}</title>"
      "<style>body{font-family:system-ui;margin:2rem;color:#111}table{border-collapse:collapse}"
      "td,th{border:1px solid #ccc;padding:.5rem;text-align:left}</style></head><body>"
      f"<h1>Trajectory {html.escape(r.task_id)}</h1>"
      f"<p>Attributed step: <strong>{r.attributed_step}</strong></p>"
      "<table><tr><th>Step</th><th>Failure types</th><th>Score</th>"
      f"<th>Counterfactual success</th><th>Explanation</th></tr>{rows}</table></body></html>")
