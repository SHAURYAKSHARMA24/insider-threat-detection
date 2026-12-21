"""Verify the portfolio in temporary storage; save real, sanitised evidence.

Run from the repository: python scripts/portfolio_evidence.py
Optional browser capture: set CAPTURE_PORTFOLIO=1 and provide PLAYWRIGHT_MODULE
and BROWSER_EXECUTABLE if Playwright/Chromium are not available by default.
"""
from pathlib import Path
import contextlib
import csv
import hashlib
import html
import io
import json
import os
import subprocess
import sys
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import create_app
from app.config import Config, TestingConfig
from app.evaluation import main as evaluate
import scripts.rebuild as pipeline
from werkzeug.serving import make_server
from flask import Response


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def main():
    parent = ROOT / '.tmp'
    parent.mkdir(exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix='portfolio-', dir=parent))
    demo = Path(Config.DB_PATH)
    before = digest(demo)
    result = subprocess.run([sys.executable, '-m', 'pytest', '-q', '--tb=short', '--basetemp', str(run / 'pytest')], cwd=ROOT, text=True, capture_output=True)
    def sanitise(text):
        for value, replacement in [(str(run), '<VERIFICATION_WORKSPACE>'), (str(ROOT), '<PROJECT_ROOT>'), (str(Path.home()), '<HOME>')]:
            text = text.replace(value, replacement).replace(value.replace('\\', '/'), replacement)
        return text
    test_output = sanitise(result.stdout + result.stderr)
    print(test_output)
    if result.returncode: raise RuntimeError('Tests failed; publication evidence was not replaced.')
    (run / 'data').mkdir()
    pipeline.DATA_DIR = run / 'data'
    pipeline.BASELINE_CSV = pipeline.DATA_DIR / 'activity_baseline.csv'
    db_path = str(run / 'demo.sqlite')
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        first = pipeline.rebuild(db_path=db_path)
        second = pipeline.rebuild(db_path=db_path)
    assert first == second
    for path in pipeline.DATA_DIR.glob('*.csv'):
        assert path.read_bytes().replace(b'\r\n', b'\n') == (ROOT / 'data' / path.name).read_bytes().replace(b'\r\n', b'\n')
    log = io.StringIO()
    with contextlib.redirect_stdout(log): metrics = evaluate(db_path=db_path, evidence_dir=run / 'evidence')
    assert metrics == json.loads((ROOT / 'evidence/metrics.json').read_text())
    eval_output = sanitise(log.getvalue())
    app = create_app(TestingConfig)
    app.config['DB_PATH'] = db_path
    with app.test_client() as client:
        assert client.get('/').status_code == 200
        api = client.get('/api/anomalies?severity=High').get_json()
        rows = list(csv.DictReader(io.StringIO(client.get('/api/anomalies.csv?severity=High').get_data(as_text=True))))
        assert len(rows) == api['count'] == 2
    assert digest(demo) == before
    (ROOT / 'evidence/pytest_output.txt').write_text(test_output, encoding='utf-8')
    (ROOT / 'evidence/evaluation_output.txt').write_text(eval_output, encoding='utf-8')
    pages = {
        'api': ('GET /api/anomalies?severity=High', json.dumps(api, indent=2)),
        'evaluation': ('app.evaluation.main(db_path=<ISOLATED_DB>, evidence_dir=<VERIFICATION_WORKSPACE>/evidence)', eval_output),
        'pytest': ('python -m pytest -q --tb=short --basetemp <VERIFICATION_WORKSPACE>/pytest', test_output),
    }
    app = create_app(TestingConfig)
    app.config['DB_PATH'] = db_path
    @app.get('/__evidence/<name>')
    def evidence(name):
        if name not in pages: return '', 404
        title, content = pages[name]
        body = '<!doctype html><html><meta charset="utf-8"><title>Portfolio verification evidence</title><style>body{margin:32px;background:#101827;color:#eef2ff;font:18px Arial}h1{font-size:25px;overflow-wrap:anywhere}p{color:#b8c8df}pre{font:16px/1.55 Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;background:#182338;padding:24px;border:1px solid #40516b}</style>'
        body += '<h1>' + html.escape(title) + '</h1><p>Rendered capture of actual local verification output. Synthetic demo data only. Local paths replaced with placeholders.</p><pre>' + html.escape(content) + '</pre></html>'
        return Response(body, mimetype='text/html')
    if os.environ.get('CAPTURE_PORTFOLIO') == '1':
        server = make_server('127.0.0.1', 0, app)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            subprocess.run(['node', str(ROOT / 'scripts/capture_evidence.cjs'), str(server.server_port), str(ROOT / 'screenshots')], check=True)
        finally:
            server.shutdown()
            thread.join()
    print('Verified: 2 repeatable rebuilds, identical CSVs/metrics, dashboard/API/CSV, original database preserved.')


if __name__ == '__main__': main()
