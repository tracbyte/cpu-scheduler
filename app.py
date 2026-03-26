from flask import Flask, render_template, jsonify, send_file, request
import psutil
import os
import io
import platform
import datetime
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Points Flask to the "templates" folder you created on GitHub
app = Flask(__name__, template_folder=os.path.join(BASE_DIR, 'templates'))

IS_WINDOWS = platform.system() == 'Windows'

# --- 1. System & Process Data Gathering ---

def get_live_processes(limit=15):
    result = []

    # FIRST PASS: Prime the CPU counters (Crucial for Linux/Render accuracy)
    for proc in psutil.process_iter(['cpu_percent']):
        try:
            proc.cpu_percent(interval=None)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    # SLEEP: Give the OS 1 full second to measure actual CPU usage
    time.sleep(1.0)

    # SECOND PASS: Read the actual values
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'status']):
        try:
            info = proc.info
            cpu = proc.cpu_percent(interval=None)
            mem = round(info['memory_percent'] or 0, 2)

            # BETTER BURST PROXY: Multiply by 5 to create a realistic spread of burst times.
            # E.g., 2.5% CPU becomes a burst time of 12. If CPU is near 0, it defaults to 1.
            burst = max(1, int(round(cpu * 5)))

            name = info['name'] or 'unknown'
            result.append({
                'pid': info['pid'],
                'name': name[:22],
                'cpu': round(cpu, 2),
                'memory': mem,
                'status': info['status'],
                'burst': burst,
                'arrival': 0
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass

    # Sort by CPU usage so the most active processes are always at the top
    result.sort(key=lambda x: x['cpu'], reverse=True)
    return result[:limit]


def get_system_info():
    freq = psutil.cpu_freq()
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()

    # Disk — use C:\ on windows, / on linux
    disk_path = 'C:\\' if IS_WINDOWS else '/'
    try:
        disk = psutil.disk_usage(disk_path)
    except Exception:
        disk = psutil.disk_usage('/')

    # CPU model name extraction
    cpu_model = 'Unknown'
    try:
        if IS_WINDOWS:
            import subprocess
            out = subprocess.check_output('wmic cpu get name', shell=True).decode()
            lines = [l.strip() for l in out.splitlines() if l.strip() and l.strip() != 'Name']
            cpu_model = lines[0] if lines else 'Unknown'
        else:
            with open('/proc/cpuinfo') as f:
                for line in f:
                    if 'model name' in line:
                        cpu_model = line.split(':')[1].strip()
                        break
    except Exception:
        cpu_model = platform.processor() or 'Unknown'

    return {
        'cpu_percent': psutil.cpu_percent(interval=0.2),
        'cpu_count_logical': psutil.cpu_count(logical=True),
        'cpu_count_physical': psutil.cpu_count(logical=False),
        'cpu_freq_current': round(freq.current, 0) if freq else 0,
        'cpu_freq_max': round(freq.max, 0) if freq and freq.max else 0,
        'cpu_model': cpu_model,
        'os': platform.system() + ' ' + platform.release(),
        'memory_total': mem.total,
        'memory_used': mem.used,
        'memory_percent': mem.percent,
        'memory_available': mem.available,
        'swap_total': swap.total,
        'swap_used': swap.used,
        'swap_percent': swap.percent,
        'disk_total': disk.total,
        'disk_used': disk.used,
        'disk_free': disk.free,
        'disk_percent': disk.percent,
    }


# --- 2. Scheduling Algorithms ---

def run_fcfs(processes):
    procs = sorted(processes, key=lambda x: x['pid'])
    timeline, results, t = [], [], 0
    for p in procs:
        start, end = t, t + p['burst']
        timeline.append({'name': p['name'], 'pid': p['pid'], 'start': start, 'end': end})
        results.append({**p, 'waiting': max(0, start), 'turnaround': end, 'start': start, 'end': end})
        t = end
    return results, timeline


def run_sjf(processes):
    procs = sorted(processes, key=lambda x: x['burst'])
    timeline, results, t = [], [], 0
    for p in procs:
        start, end = t, t + p['burst']
        timeline.append({'name': p['name'], 'pid': p['pid'], 'start': start, 'end': end})
        results.append({**p, 'waiting': max(0, start), 'turnaround': end, 'start': start, 'end': end})
        t = end
    return results, timeline


def run_round_robin(processes, quantum=2):
    queue = [dict(p, remaining=p['burst']) for p in processes]
    timeline, t = [], 0
    meta = {p['pid']: {'start': None, 'end': None} for p in processes}

    while queue:
        p = queue.pop(0)
        if meta[p['pid']]['start'] is None:
            meta[p['pid']]['start'] = t
        run_for = min(quantum, p['remaining'])
        timeline.append({'name': p['name'], 'pid': p['pid'], 'start': t, 'end': t + run_for})
        t += run_for
        p['remaining'] -= run_for
        if p['remaining'] > 0:
            queue.append(p)
        else:
            meta[p['pid']]['end'] = t

    results = []
    for p in processes:
        end_t = meta[p['pid']]['end'] or t
        tat = end_t
        wt = max(0, tat - p['burst'])
        results.append({**p, 'waiting': wt, 'turnaround': tat,
                        'start': meta[p['pid']]['start'], 'end': end_t})
    return results, timeline


def calc_averages(results):
    if not results: return 0, 0
    n = len(results)
    return (
        round(sum(r['waiting'] for r in results) / n, 2),
        round(sum(r['turnaround'] for r in results) / n, 2)
    )


# --- 3. API Routes ---

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/system')
def api_system():
    return jsonify(get_system_info())


@app.route('/api/processes')
def api_processes():
    return jsonify(get_live_processes(limit=15))


@app.route('/api/schedule/<algo>')
def api_schedule(algo):
    procs = get_live_processes(limit=10)
    if not procs:
        return jsonify({'error': 'no processes found'}), 400

    if algo == 'fcfs':
        results, timeline = run_fcfs(procs)
    elif algo == 'sjf':
        results, timeline = run_sjf(procs)
    elif algo == 'rr':
        try:
            quantum = max(1, min(20, int(request.args.get('quantum', 2))))
        except (TypeError, ValueError):
            quantum = 2
        results, timeline = run_round_robin(procs, quantum=quantum)
    else:
        return jsonify({'error': 'unknown algorithm'}), 400

    avg_wt, avg_tat = calc_averages(results)
    return jsonify({
        'algorithm': algo.upper(),
        'processes': results,
        'timeline': timeline,
        'avg_waiting': avg_wt,
        'avg_turnaround': avg_tat
    })


@app.route('/api/compare')
def api_compare():
    procs = get_live_processes(limit=10)
    if not procs:
        return jsonify({'error': 'no processes'}), 400

    out = {}
    for name, fn in [('fcfs', run_fcfs), ('sjf', run_sjf), ('rr', run_round_robin)]:
        r, tl = fn(procs)
        wt, tat = calc_averages(r)
        out[name] = {
            'algorithm': name.upper(),
            'processes': r,
            'timeline': tl,
            'avg_waiting': wt,
            'avg_turnaround': tat
        }
    return jsonify(out)


@app.route('/api/report')
def api_report():
    procs = get_live_processes(limit=10)
    sys_info = get_system_info()
    ts = datetime.datetime.now().strftime('%d %B %Y, %I:%M %p')

    fcfs_r, _ = run_fcfs(procs)
    sjf_r, _ = run_sjf(procs)
    rr_r, _ = run_round_robin(procs)

    fcfs_wt, fcfs_tat = calc_averages(fcfs_r)
    sjf_wt, sjf_tat = calc_averages(sjf_r)
    rr_wt, rr_tat = calc_averages(rr_r)

    scores = {'FCFS': fcfs_wt, 'SJF': sjf_wt, 'RR': rr_wt}
    best = min(scores, key=scores.get)

    def gb(b): return round(b / 1e9, 1)

    def rows(lst):
        return ''.join(f'<tr><td>{p["pid"]}</td><td>{p["name"]}</td><td>{p["burst"]}</td><td>{p["waiting"]}</td><td>{p["turnaround"]}</td></tr>' for p in lst)

    def card(label, wt, tat, n):
        is_best = label == best
        cls = 'best' if is_best else ''
        tag = '<span class="bt">BEST</span>' if is_best else ''
        return f'''<div class="sc {cls}">
          <div class="sh"><h3>{label}</h3>{tag}</div>
          <div class="sb">
            <div class="sr"><span>Avg Waiting</span><span>{wt}</span></div>
            <div class="sr"><span>Avg Turnaround</span><span>{tat}</span></div>
            <div class="sr"><span>Processes</span><span>{n}</span></div>
          </div></div>'''

    html = f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<title>CPU Report — {ts}</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Mono:wght@400;500&family=Instrument+Sans:wght@400;500;600&display=swap');
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'Instrument Sans',sans-serif;background:#F5EFE0;color:#1A3A2A}}
.cover{{background:#1A3A2A;color:#F5EFE0;padding:48px 64px}}
.cover h1{{font-family:'DM Serif Display',serif;font-size:2rem;margin-bottom:6px}}
.cover p{{font-family:'DM Mono',monospace;font-size:0.72rem;color:#4E9B6A;letter-spacing:.08em}}
.wrap{{padding:36px 64px;max-width:960px;margin:0 auto}}
h2{{font-family:'DM Serif Display',serif;font-size:1.2rem;margin:32px 0 14px;padding-bottom:7px;border-bottom:1px solid #C8BC9E}}
.mg{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:8px}}
.mb{{background:#fff;border:1.5px solid #C8BC9E;border-radius:8px;padding:14px;border-top:3px solid #4E9B6A}}
.mb .l{{font-size:.62rem;font-weight:600;text-transform:uppercase;letter-spacing:.1em;color:#5A7060;margin-bottom:5px}}
.mb .v{{font-family:'DM Mono',monospace;font-size:1.3rem;color:#1A3A2A}}
table{{width:100%;border-collapse:collapse;font-size:.8rem;margin-bottom:6px}}
thead th{{background:#1A3A2A;color:#F5EFE0;padding:7px 11px;text-align:left;font-size:.65rem;text-transform:uppercase;letter-spacing:.06em}}
tbody tr{{border-bottom:1px solid #EDE4CC}}
tbody tr:nth-child(even){{background:#FAF6ED}}
tbody td{{padding:6px 11px;font-family:'DM Mono',monospace;font-size:.76rem}}
.al{{font-family:'DM Mono',monospace;font-size:.72rem;color:#5A7060;margin-top:5px}}
.al strong{{color:#1A3A2A}}
.cg{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:20px 0}}
.sc{{border:1.5px solid #C8BC9E;border-radius:8px;overflow:hidden}}
.sc.best{{border-color:#4E9B6A;box-shadow:0 0 0 1px #4E9B6A}}
.sh{{background:#1A3A2A;padding:9px 13px;display:flex;justify-content:space-between;align-items:center}}
.sc.best .sh{{background:#2A5C3F}}
.sh h3{{font-family:'DM Mono',monospace;font-size:.82rem;color:#F5EFE0;letter-spacing:.06em}}
.bt{{background:#4E9B6A;color:#fff;font-size:.58rem;padding:2px 7px;border-radius:10px;font-weight:700;text-transform:uppercase}}
.sb{{padding:11px 13px;background:#fff}}
.sr{{display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid #EDE4CC;font-size:.77rem}}
.sr:last-child{{border-bottom:none}}
.sr span:first-child{{color:#5A7060}}
.sr span:last-child{{font-family:'DM Mono',monospace;font-weight:500}}
.vd{{background:#1A3A2A;color:#F5EFE0;border-radius:8px;padding:18px 22px;margin:20px 0}}
.vd .vl{{font-size:.6rem;text-transform:uppercase;letter-spacing:.1em;color:#4E9B6A;margin-bottom:7px;font-family:'DM Mono',monospace}}
.vd p{{font-size:.86rem;line-height:1.7;color:#D6C9A8}}
.vd strong{{color:#4E9B6A}}
footer{{margin-top:40px;padding:18px 0;border-top:1px solid #C8BC9E;font-family:'DM Mono',monospace;font-size:.62rem;color:#5A7060;text-align:center;letter-spacing:.06em}}
@media print{{.cover,.sh,.vd,thead th{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}}}
</style></head><body>
<div class="cover">
  <h1>CPU Scheduling &amp; Performance Report</h1>
  <p>Generated: {ts}</p>
</div>
<div class="wrap">
  <h2>System Snapshot</h2>
  <div class="mg">
    <div class="mb"><div class="l">CPU Usage</div><div class="v">{sys_info["cpu_percent"]}%</div></div>
    <div class="mb"><div class="l">CPU Cores</div><div class="v">{sys_info["cpu_count_logical"]}</div></div>
    <div class="mb"><div class="l">RAM Used</div><div class="v">{gb(sys_info["memory_used"])} GB</div></div>
    <div class="mb"><div class="l">Disk Used</div><div class="v">{sys_info["disk_percent"]}%</div></div>
  </div>
  <h2>FCFS — First Come First Served</h2>
  <table><thead><tr><th>PID</th><th>Process</th><th>Burst</th><th>Waiting</th><th>Turnaround</th></tr></thead>
  <tbody>{rows(fcfs_r)}</tbody></table>
  <p class="al">Avg Waiting: <strong>{fcfs_wt}</strong> &nbsp;|&nbsp; Avg Turnaround: <strong>{fcfs_tat}</strong></p>
  <h2>SJF — Shortest Job First</h2>
  <table><thead><tr><th>PID</th><th>Process</th><th>Burst</th><th>Waiting</th><th>Turnaround</th></tr></thead>
  <tbody>{rows(sjf_r)}</tbody></table>
  <p class="al">Avg Waiting: <strong>{sjf_wt}</strong> &nbsp;|&nbsp; Avg Turnaround: <strong>{sjf_tat}</strong></p>
  <h2>Round Robin — Quantum = 2</h2>
  <table><thead><tr><th>PID</th><th>Process</th><th>Burst</th><th>Waiting</th><th>Turnaround</th></tr></thead>
  <tbody>{rows(rr_r)}</tbody></table>
  <p class="al">Avg Waiting: <strong>{rr_wt}</strong> &nbsp;|&nbsp; Avg Turnaround: <strong>{rr_tat}</strong></p>
  <h2>Algorithm Comparison</h2>
  <div class="cg">
    {card('FCFS', fcfs_wt, fcfs_tat, len(fcfs_r))}
    {card('SJF', sjf_wt, sjf_tat, len(sjf_r))}
    {card('RR', rr_wt, rr_tat, len(rr_r))}
  </div>
  <div class="vd">
    <div class="vl">Conclusion</div>
    <p>Based on current system data, <strong>{best}</strong> performs best with an average waiting time of
    <strong>{scores[best]}</strong> units. SJF minimizes waiting time theoretically but requires knowing
    burst times in advance. Round Robin ensures fairness with a quantum of 2 units. FCFS is simplest but
    risks the convoy effect. For this workload, <strong>{best}</strong> is the most efficient choice.</p>
  </div>
  <footer>
    Shaikh Abuzar Abdullah · Shaikh Mohd Faisal · Sonawane Parth Shivaji · Vito Aye &nbsp;|&nbsp; LTCE · AIML SEM IV · 2025–2026
  </footer>
</div>
<script>window.onload=()=>setTimeout(()=>window.print(),600);</script>
</body></html>'''

    buf = io.BytesIO(html.encode('utf-8'))
    buf.seek(0)
    fname = 'cpu_report_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S') + '.html'
    return send_file(buf, mimetype='text/html', as_attachment=True, download_name=fname)


# --- 4. Server Execution ---

if __name__ == '__main__':
    # Binds to the port provided by Render (or defaults to 5000 locally)
    # host="0.0.0.0" is strictly required for cloud hosting
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
