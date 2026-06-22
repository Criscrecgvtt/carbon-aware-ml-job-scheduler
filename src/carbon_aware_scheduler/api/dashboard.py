# ruff: noqa: E501
"""Interactive, server-rendered dashboard for scheduler results."""

from __future__ import annotations

import json

import pandas as pd

from carbon_aware_scheduler.config import settings
from carbon_aware_scheduler.data.load_data import load_carbon_intensity, load_jobs
from carbon_aware_scheduler.metrics.carbon import add_emissions
from carbon_aware_scheduler.simulation.simulate_workloads import run_simulation


def _line_chart(forecast: pd.DataFrame) -> str:
    values = forecast["carbon_intensity_gco2_per_kwh"].astype(float)
    width, height, padding = 900, 230, 35
    minimum, maximum = float(values.min()), float(values.max())
    span = max(1.0, maximum - minimum)
    points = []
    for index, value in enumerate(values):
        x = padding + index * (width - 2 * padding) / max(1, len(values) - 1)
        y = height - padding - (value - minimum) * (height - 2 * padding) / span
        points.append(f"{x:.1f},{y:.1f}")
    return f"""<svg viewBox="0 0 {width} {height}" role="img" aria-label="Carbon intensity">
    <line x1="{padding}" y1="{height - padding}" x2="{width - padding}" y2="{height - padding}" class="axis"/>
    <polyline points="{" ".join(points)}" class="carbon-line"/>
    <text x="{padding}" y="20" class="chart-label">{maximum:.0f} gCO2/kWh</text>
    <text x="{padding}" y="{height - 8}" class="chart-label">{minimum:.0f} gCO2/kWh</text></svg>"""


def _comparison_chart(comparison: pd.DataFrame) -> str:
    maximum = float(comparison["total_estimated_emissions_kgco2e"].max())
    rows = []
    for item in comparison.itertuples():
        width = float(item.total_estimated_emissions_kgco2e) / maximum * 100
        label = str(item.scheduler).replace("_", " ").title()
        rows.append(f"""<div class="bar-row"><span>{label}</span><div class="bar-track">
        <div class="bar {item.scheduler}" style="width:{width:.1f}%"></div></div>
        <strong>{float(item.total_estimated_emissions_kgco2e):.1f} kg</strong></div>""")
    return "".join(rows)


def _dashboard_payload(
    schedules: dict[str, pd.DataFrame], comparison: pd.DataFrame, forecast: pd.DataFrame
) -> str:
    data: dict[str, object] = {"strategies": {}, "metrics": {}}
    metrics = data["metrics"]
    strategies = data["strategies"]
    assert isinstance(metrics, dict) and isinstance(strategies, dict)
    for row in comparison.itertuples():
        metrics[row.scheduler] = {
            "emissions": float(row.total_estimated_emissions_kgco2e),
            "missed": int(row.missed_deadlines),
            "delay": float(row.average_delay_hours),
            "reduction": float(row.carbon_reduction_vs_baseline_percent or 0),
        }
    for name, schedule in schedules.items():
        enriched = add_emissions(schedule, forecast).sort_values(
            ["status", "scheduled_start_time", "job_id"], na_position="last"
        )
        records = []
        for job in enriched.itertuples():
            start = (
                None
                if pd.isna(job.scheduled_start_time)
                else pd.Timestamp(job.scheduled_start_time)
            )
            end = None if pd.isna(job.scheduled_end_time) else pd.Timestamp(job.scheduled_end_time)
            earliest = pd.Timestamp(job.earliest_start_time)
            delay = 0 if start is None else (start - earliest).total_seconds() / 3600
            intensity = job.average_carbon_intensity_gco2_per_kwh
            records.append(
                {
                    "id": str(job.job_id),
                    "type": str(job.job_type).replace("_", " ").title(),
                    "priority": str(job.priority),
                    "flexible": bool(job.flexible),
                    "duration": float(job.estimated_duration_hours),
                    "earliest": earliest.isoformat(),
                    "deadline": pd.Timestamp(job.deadline).isoformat(),
                    "start": None if start is None else start.isoformat(),
                    "end": None if end is None else end.isoformat(),
                    "status": str(job.status),
                    "delay": round(delay, 2),
                    "intensity": None if pd.isna(intensity) else round(float(intensity), 1),
                    "emissions": round(float(job.estimated_emissions_kgco2e), 3),
                }
            )
        strategies[name] = records
    return json.dumps(data).replace("</", "<\\/")


def render_dashboard() -> str:
    """Render results as an interactive walkthrough requiring no external assets."""
    jobs_path = settings.raw_data_dir / "synthetic_jobs.csv"
    carbon_path = settings.raw_data_dir / "synthetic_carbon_intensity.csv"
    if not jobs_path.exists() or not carbon_path.exists():
        return "<html><body><h1>Carbon-Aware Scheduler</h1><p>Run <code>python scripts/generate_data.py</code> first.</p></body></html>"

    jobs = load_jobs(jobs_path)
    forecast = load_carbon_intensity(carbon_path, settings.region)
    schedules, comparison = run_simulation(jobs, forecast, settings.compute_capacity)
    aware = comparison.loc[comparison["scheduler"] == "carbon_aware"].iloc[0]
    baseline = comparison.loc[comparison["scheduler"] == "baseline"].iloc[0]
    reduction = float(aware["carbon_reduction_vs_baseline_percent"])
    payload = _dashboard_payload(schedules, comparison, forecast)

    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Carbon-Aware Scheduler</title><style>
:root{{--bg:#07110e;--panel:#10201c;--ink:#effaf6;--muted:#9eb8ae;--green:#45d69e;--amber:#f1b75a;--red:#ef7777}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px Inter,Segoe UI,sans-serif}}
main{{max-width:1120px;margin:auto;padding:42px 24px}} h1{{font-size:40px;margin:0 0 8px}} h2{{font-size:21px;margin:0 0 14px}}
.lead,.muted{{color:var(--muted)}} .lead{{font-size:17px;margin-bottom:30px}} .grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}}
.card,.panel{{background:var(--panel);border:1px solid #203c34;border-radius:14px;padding:20px}} .card span{{color:var(--muted)}}
.card strong{{display:block;font-size:28px;margin-top:8px;color:var(--green)}} .panels{{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:16px}}
.wide{{grid-column:1/-1}} .axis{{stroke:#41635a}} .carbon-line{{fill:none;stroke:var(--green);stroke-width:3}} .chart-label{{fill:var(--muted);font-size:12px}}
.bar-row{{display:grid;grid-template-columns:110px 1fr 75px;gap:10px;align-items:center;margin:15px 0}} .bar-track{{height:14px;background:#1b342d;border-radius:9px;overflow:hidden}}
.bar{{height:100%;background:#80978f}} .bar.carbon_aware{{background:var(--green)}} .bar.priority{{background:var(--amber)}}
.walkthrough{{border-color:#35735f}} .controls{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:20px 0}}
button,select{{background:#18342c;color:var(--ink);border:1px solid #356254;border-radius:8px;padding:9px 13px;cursor:pointer}}
button:hover,select:hover{{border-color:var(--green)}} input[type=range]{{flex:1;min-width:170px;accent-color:var(--green)}}
.step-layout{{display:grid;grid-template-columns:320px 1fr;gap:20px}} .job-detail{{background:#0b1815;border-radius:12px;padding:18px}}
.job-detail h3{{font-size:25px;margin:2px 0 8px}} .pill{{display:inline-block;padding:4px 8px;border-radius:99px;background:#24473d;margin:3px}}
.detail-grid{{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:15px 0}} .detail-grid div{{background:#132a24;padding:10px;border-radius:8px}}
.detail-grid small{{display:block;color:var(--muted);margin-bottom:4px}} .decision{{line-height:1.55;color:#d3e6df}} .step-counter{{color:var(--muted)}}
.job-list{{max-height:440px;overflow:auto;padding:2px}} .job-row{{display:grid;grid-template-columns:65px 1fr;gap:8px;align-items:center;padding:7px;border:0;background:transparent;width:100%;text-align:left}}
.job-row:hover,.job-row.active{{background:#1a352e}} .job-row.active{{outline:1px solid var(--green)}} .timeline{{height:10px;background:#172c26;border-radius:6px;position:relative}}
.job{{position:absolute;height:10px;border-radius:6px;background:#8bbbad}} .job.high{{background:var(--red)}} .job.medium{{background:var(--amber)}} .job.low{{background:var(--green)}}
.unscheduled{{color:var(--red);font-weight:700}} .playing{{background:var(--green);color:#06251b}} a{{color:var(--green)}}
@media(max-width:760px){{.grid{{grid-template-columns:1fr 1fr}}.panels{{grid-template-columns:1fr}}.wide{{grid-column:auto}}.step-layout{{grid-template-columns:1fr}}}}
</style></head><body><main><h1>Carbon-Aware ML Scheduler</h1>
<p class="lead">Explore how flexible ML jobs move to cleaner electricity windows, one decision at a time.</p>
<section class="grid"><div class="card"><span>Carbon reduction</span><strong id="kpi-reduction">{reduction:.2f}%</strong></div>
<div class="card"><span>Selected emissions</span><strong id="kpi-emissions">{float(aware["total_estimated_emissions_kgco2e"]):.1f} kg</strong></div>
<div class="card"><span>Baseline emissions</span><strong>{float(baseline["total_estimated_emissions_kgco2e"]):.1f} kg</strong></div>
<div class="card"><span>Average delay</span><strong id="kpi-delay">{float(aware["average_delay_hours"]):.1f} h</strong></div></section>
<section class="panels"><div class="panel wide"><h2>Grid carbon intensity: seven-day forecast</h2>{_line_chart(forecast)}</div>
<div class="panel"><h2>Estimated emissions by strategy</h2>{_comparison_chart(comparison)}</div>
<div class="panel"><h2>How to read this</h2><p>Lower bars mean lower estimated operational emissions. Moving work can reduce carbon, but it can also add delay or miss deadlines.</p><p><a href="/docs">Open developer API →</a></p></div>
<div class="panel wide walkthrough"><h2>Walk through the schedule</h2><p class="muted">Choose a strategy, then use Previous/Next, drag the slider, click a job, or press Play.</p>
<div class="controls"><label>Strategy <select id="strategy"><option value="baseline">ASAP baseline</option><option value="priority">Priority first</option><option value="carbon_aware" selected>Carbon aware</option></select></label>
<button id="previous">← Previous</button><button id="play">▶ Play</button><button id="next">Next →</button><input id="slider" type="range" min="0" value="0"><span id="counter" class="step-counter"></span></div>
<div class="step-layout"><article id="detail" class="job-detail"></article><div id="job-list" class="job-list"></div></div></div></section>
</main><script>
const data={payload}, select=document.getElementById('strategy'), slider=document.getElementById('slider'), counter=document.getElementById('counter'), detail=document.getElementById('detail'), list=document.getElementById('job-list'), play=document.getElementById('play');
let index=0,timer=null; const jobs=()=>data.strategies[select.value];
const time=value=>value?new Date(value).toLocaleString([],{{weekday:'short',hour:'2-digit',minute:'2-digit'}}):'Not scheduled';
function explain(job){{if(job.status!=='scheduled')return 'No legal capacity window was available before the deadline. The scheduler leaves this job unscheduled instead of breaking a constraint.';if(!job.flexible)return `This job is fixed, so it takes the earliest available slot. Delay: ${{job.delay}} hours.`;if(job.delay===0)return 'This flexible job already had a suitable early slot, so no shift was needed.';return `This flexible job moved by ${{job.delay}} hours to a window averaging ${{job.intensity}} gCO2/kWh. Estimated emissions: ${{job.emissions}} kgCO2e.`}}
function renderList(){{const rows=jobs(),starts=rows.filter(x=>x.start).map(x=>Date.parse(x.start)),ends=rows.filter(x=>x.end).map(x=>Date.parse(x.end)),min=Math.min(...starts),span=Math.max(1,Math.max(...ends)-min);list.innerHTML=rows.map((job,i)=>job.start?`<button class="job-row ${{i===index?'active':''}}" data-i="${{i}}"><span>${{job.id}}</span><span class="timeline"><span class="job ${{job.priority}}" style="left:${{(Date.parse(job.start)-min)/span*100}}%;width:${{Math.max(1,(Date.parse(job.end)-Date.parse(job.start))/span*100)}}%"></span></span></button>`:`<button class="job-row ${{i===index?'active':''}}" data-i="${{i}}"><span>${{job.id}}</span><span class="unscheduled">Unscheduled</span></button>`).join('');list.querySelectorAll('button').forEach(b=>b.onclick=()=>{{index=Number(b.dataset.i);render()}})}}
function render(){{const rows=jobs();index=Math.max(0,Math.min(index,rows.length-1));const job=rows[index],m=data.metrics[select.value];slider.max=rows.length-1;slider.value=index;counter.textContent=`${{index+1}} / ${{rows.length}}`;document.getElementById('kpi-reduction').textContent=`${{m.reduction.toFixed(2)}}%`;document.getElementById('kpi-emissions').textContent=`${{m.emissions.toFixed(1)}} kg`;document.getElementById('kpi-delay').textContent=`${{m.delay.toFixed(1)}} h`;detail.innerHTML=`<span class="pill">${{job.type}}</span><span class="pill">${{job.priority}} priority</span><span class="pill">${{job.flexible?'flexible':'fixed'}}</span><h3>${{job.id}}</h3><div class="detail-grid"><div><small>Earliest</small>${{time(job.earliest)}}</div><div><small>Scheduled</small>${{time(job.start)}}</div><div><small>Deadline</small>${{time(job.deadline)}}</div><div><small>Duration</small>${{job.duration}} hours</div></div><p class="decision">${{explain(job)}}</p>`;renderList();list.querySelector('.active')?.scrollIntoView({{block:'nearest'}})}}
function stop(){{clearInterval(timer);timer=null;play.textContent='▶ Play';play.classList.remove('playing')}}select.onchange=()=>{{index=0;stop();render()}};slider.oninput=()=>{{index=Number(slider.value);stop();render()}};document.getElementById('previous').onclick=()=>{{index--;stop();render()}};document.getElementById('next').onclick=()=>{{index++;stop();render()}};play.onclick=()=>{{if(timer)return stop();play.textContent='❚❚ Pause';play.classList.add('playing');timer=setInterval(()=>{{if(index>=jobs().length-1)return stop();index++;render()}},1100)}};document.addEventListener('keydown',e=>{{if(e.key==='ArrowRight'){{index++;render()}}if(e.key==='ArrowLeft'){{index--;render()}}}});render();
</script></body></html>"""
