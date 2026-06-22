# -*- coding: utf-8 -*-
"""
report_writer.py — CSV / JSON / Persian-RTL HTML reports + precision/FP eval +
keep/downgrade recommendation.

HUMAN-FACING OUTPUT IS PERSIAN / RTL. Internal keys (rule_id, CSV column names,
recommendation keys, schema) are unchanged so the parser / rerun keep working.

Acceptance (silence-first; testable defaults):
  KEEP_LIVE_AUDIO : FP_rate <= 0.05 AND recall >= 0.60 AND confidence adequate
  -> else VISUAL  : FP_rate <= 0.15
  -> else REPORT  : important but too noisy live
  -> else DEFER   : mostly skipped (confidence/occlusion/harness) or no data
"""
from __future__ import annotations
import json
import os
import html

import fa_labels as FL

FP_AUDIO = 0.05
FP_VISUAL = 0.15
RECALL_MIN = 0.60
SKIP_DEFER = 0.50

PRINCIPLE = "در هشدار زنده، سکوت بهتر از هشدار غلط است."
DISCLAIMER = ("این خروجی «تشخیص قطعی آسیب» نیست. این فقط یک ابزار اعتبارسنجی قواعد حرکتی است؛ "
              "هدف آن کمک به تصمیم درباره ورود یا عدم ورود هر قاعده به MVP است.")


# ---------------- evaluation (logic unchanged) ----------------
def _intervals_overlap(a0, a1, b0, b1):
    return not (a1 < b0 or b1 < a0)


def evaluate_against_annotations(fire_events, annotations, rule_id):
    rel = [a for a in annotations if a.get("rule_id") in (None, rule_id)]
    risk = [a for a in rel if a.get("label") == "risk"]
    legit = [a for a in rel if a.get("label") == "legit_technique"]
    tp = fp = 0
    for ev in fire_events:
        on_risk = any(_intervals_overlap(ev["start_s"], ev["end_s"], a["start_s"], a["end_s"]) for a in risk)
        on_legit = any(_intervals_overlap(ev["start_s"], ev["end_s"], a["start_s"], a["end_s"]) for a in legit)
        if on_legit and not on_risk:
            fp += 1
        elif on_risk:
            tp += 1
    detected = 0
    for a in risk:
        if any(_intervals_overlap(ev["start_s"], ev["end_s"], a["start_s"], a["end_s"]) for ev in fire_events):
            detected += 1
    fn = len(risk) - detected
    fires = len(fire_events)
    precision = tp / fires if fires else None
    recall = detected / len(risk) if risk else None
    fp_rate = fp / fires if fires else (0.0 if risk else None)
    return {"tp": tp, "fp": fp, "fn": fn, "n_risk": len(risk), "n_legit": len(legit),
            "precision": precision, "recall": recall, "fp_rate": fp_rate}


def _pct(x):
    return "نامشخص" if x is None else f"{x:.0%}"


def _num(x):
    return "نامشخص" if x is None else f"{x}"


def recommend(rule_id, channel, contract_verdict, eval_stats, skip_counts, frames_total, mean_conf, harness_rate):
    if channel == "report_only":
        return "REPORT_ONLY", "طبق قرارداد فقط گزارش است؛ سنجه‌ها پس از تمرین تجمیع می‌شوند."
    if rule_id in ("RC-FIN-02", "RC-WRI-01", "RC-SCA-01"):
        return "REJECT", "طبق قرارداد: غیرقابل‌مشاهده با دوربین یا عامل خطر مستقل نیست."

    skips = sum(skip_counts.values()) if skip_counts else 0
    conf_skips = sum(v for k, v in (skip_counts or {}).items()
                     if "confidence" in k or "occlusion" in k or "harness" in k)
    skip_frac = conf_skips / frames_total if frames_total else 0.0

    fp_rate = eval_stats.get("fp_rate") if eval_stats else None
    recall = eval_stats.get("recall") if eval_stats else None

    if eval_stats is None or fp_rate is None:
        if skip_frac > SKIP_DEFER:
            return "DEFER", f"بدون برچسب؛ {skip_frac:.0%} فریم‌ها به‌خاطر اطمینان پایین/پوشیدگی/هارنس سکوت شد."
        return "NEEDS_ANNOTATIONS", "هنوز برچسب انسانی نداریم؛ نرخ هشدار غلط/بازیابی قابل‌محاسبه نیست (موقتی)."

    if rule_id in ("RC-HIP-01", "RC-HIP-01b") and harness_rate > 0.3:
        base = f"احتمال اختلال هارنس روی {harness_rate:.0%} فریم‌ها"
        if fp_rate is not None and fp_rate <= FP_VISUAL:
            return "DOWNGRADE_TO_VISUAL", base + "؛ لگن برای هشدار صوتی نامطمئن است."
        return "DEFER", base + "؛ سوگیری هارنس زیاد است و به تست جفتی نیاز دارد."

    if channel == "audio":
        if fp_rate <= FP_AUDIO and (recall is None or recall >= RECALL_MIN):
            return "KEEP_LIVE_AUDIO", f"نرخ هشدار غلط {_pct(fp_rate)} (≤۵٪)، بازیابی {_num(recall)}."
        if fp_rate <= FP_VISUAL:
            return "DOWNGRADE_TO_VISUAL", f"نرخ هشدار غلط {_pct(fp_rate)} (>۵٪) → تصویری."
        return "DOWNGRADE_TO_REPORT", f"نرخ هشدار غلط {_pct(fp_rate)} برای هشدار زنده زیاد است."
    if fp_rate is not None and fp_rate <= FP_VISUAL:
        return "KEEP_LIVE_VISUAL", f"نرخ هشدار غلط {_pct(fp_rate)} برای نمایش تصویری محیطی قابل‌قبول است."
    return "DOWNGRADE_TO_REPORT", f"نرخ هشدار غلط {_pct(fp_rate)} حتی برای تصویری هم زیاد است."


# ---------------- writers (CSV/JSON unchanged) ----------------
def write_json(path, payload):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def write_csv(path, frame_rows, fieldnames):
    import csv
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for row in frame_rows:
            w.writerow(row)


ANNOTATION_COLUMNS = ["video_name", "start_time", "end_time", "rule_id", "observed_by_tool",
                      "coach_label", "physio_label", "actual_context",
                      "should_live_audio", "should_visual_only", "notes"]


def write_annotation_template(path, rows):
    import csv
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ANNOTATION_COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in ANNOTATION_COLUMNS})


def evaluate_from_annotation_csv(csv_path):
    import csv
    per = {}
    with open(csv_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rid = (row.get("rule_id") or "").strip()
            if not rid:
                continue
            p = per.setdefault(rid, {"tp": 0, "fp": 0, "missed": 0, "unsure": 0,
                                     "audio_votes": 0, "visual_votes": 0, "n": 0})
            coach = (row.get("coach_label") or "").strip().lower()
            physio = (row.get("physio_label") or "").strip().lower()
            label = coach or physio
            if "false_positive" in (coach, physio):
                label = "false_positive"
            p["n"] += 1
            if label == "correct":
                p["tp"] += 1
            elif label == "false_positive":
                p["fp"] += 1
            elif label == "missed":
                p["missed"] += 1
            else:
                p["unsure"] += 1
            if (row.get("should_live_audio") or "").strip().lower() in ("yes", "y", "true", "1"):
                p["audio_votes"] += 1
            if (row.get("should_visual_only") or "").strip().lower() in ("yes", "y", "true", "1"):
                p["visual_votes"] += 1
    out = {}
    for rid, p in per.items():
        fires = p["tp"] + p["fp"]
        precision = p["tp"] / fires if fires else None
        recall = p["tp"] / (p["tp"] + p["missed"]) if (p["tp"] + p["missed"]) else None
        fp_rate = p["fp"] / fires if fires else None
        rec, reason = _recommend_from_labels(rid, precision, recall, fp_rate, p)
        out[rid] = {**p, "precision": _r(precision), "recall": _r(recall),
                    "fp_rate": _r(fp_rate), "recommendation": rec, "reason": reason}
    return out


def _r(x):
    return None if x is None else round(x, 3)


def _recommend_from_labels(rid, precision, recall, fp_rate, p):
    if rid in ("RC-FIN-02", "RC-WRI-01", "RC-SCA-01"):
        return "REJECT", "طبق قرارداد: غیرقابل‌مشاهده یا عامل خطر مستقل نیست."
    if (p["tp"] + p["fp"] + p["missed"]) < 3:
        return "DEFER", "تعداد رویداد برچسب‌خورده کم است؛ به کلیپ‌های بیشتری نیاز است."
    if fp_rate is None:
        return "DEFER", "هیچ تشخیص ابزاری برچسب نخورده است."
    audio_pref = p["audio_votes"] >= max(1, 0.5 * (p["tp"] + p["fp"]))
    if fp_rate <= FP_AUDIO and (recall is None or recall >= RECALL_MIN) and audio_pref:
        return "KEEP_LIVE_AUDIO", f"نرخ هشدار غلط {_pct(fp_rate)} (≤۵٪)، بازیابی {_num(recall)}، و متخصصان صوت را تأیید کرده‌اند."
    if fp_rate <= FP_AUDIO and (recall is None or recall >= RECALL_MIN):
        return "DOWNGRADE_TO_VISUAL", f"قابل‌اعتماد (نرخ هشدار غلط {_pct(fp_rate)}) ولی متخصصان هشدار صوتی را تأیید نکردند."
    if fp_rate <= FP_VISUAL:
        return "DOWNGRADE_TO_VISUAL", f"نرخ هشدار غلط {_pct(fp_rate)} برای صوت زیاد است، برای تصویری محیطی قابل‌قبول است."
    return "DOWNGRADE_TO_REPORT", f"نرخ هشدار غلط {_pct(fp_rate)} برای هشدار زنده زیاد است."


# ---------------- HTML (Persian / RTL) ----------------
_HEAD = """<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/rastikerdar/vazirmatn@v33.003/Vazirmatn-font-face.css">
<style>
:root{{color-scheme:light}}
body{{font-family:Vazirmatn,Tahoma,'Segoe UI',system-ui,Arial,sans-serif;max-width:1040px;margin:24px auto;
padding:0 16px;color:#222;direction:rtl;line-height:1.8}}
h1{{font-size:21px}} h2{{font-size:17px;margin-top:22px}} h4{{margin:10px 0 4px}}
table{{border-collapse:collapse;width:100%;font-size:13px}}
th,td{{border:1px solid #ddd;padding:8px;text-align:right;vertical-align:top}}
th{{background:#1F4E78;color:#fff}}
.note{{background:#fff8e1;padding:12px 14px;border-radius:8px;border:1px solid #ffe082}}
.disc{{background:#e8f0fe;padding:10px 14px;border-radius:8px;border:1px solid #c5d6fb;font-size:13px}}
bdi,.ltr{{direction:ltr;unicode-bidi:embed;display:inline-block}}
.foot{{color:#888;font-size:12px;margin-top:18px}}
.badge{{color:#fff;padding:2px 8px;border-radius:5px;font-size:12px;white-space:nowrap}}
ul{{margin:4px 0}}
</style></head><body>"""

_BADGE_COLOR = {"KEEP_LIVE_AUDIO": "#2e7d32", "KEEP_LIVE_VISUAL": "#558b2f",
                "DOWNGRADE_TO_VISUAL": "#f9a825", "DOWNGRADE_TO_REPORT": "#ef6c00",
                "REPORT_ONLY": "#fbc02d", "DEFER": "#1565c0", "REJECT": "#c62828",
                "NEEDS_ANNOTATIONS": "#757575"}


def _badge(rec):
    color = _BADGE_COLOR.get(rec, "#757575")
    return (f'<span class="badge" style="background:{color}">{html.escape(FL.fa_rec(rec))}</span>'
            f'<br><span class="ltr" style="color:#999;font-size:10px">{html.escape(rec)}</span>')


def _bdi(x):
    return f'<bdi>{html.escape(str(x))}</bdi>'


def _img(src, width=320):
    """Image tag with graceful 'تصویر در دسترس نیست' fallback if it fails to load."""
    s = html.escape(src)
    return (f'<img src="{s}" loading="lazy" style="width:{width}px;border:1px solid #ccc;border-radius:6px" '
            f'onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'block\'">'
            f'<div style="display:none;color:#c62828;font-size:12px;padding:8px;border:1px dashed #ccc">تصویر در دسترس نیست</div>')


def _frame_card(rec, assets_subdir, with_comment=True, width=320):
    src = f"{assets_subdir}/{rec['file']}" if rec.get("file") else ""
    conf = rec.get("conf")
    conf_line = (f"<div>اطمینان/دیده‌شدن: {_bdi(round(conf, 2))}</div>"
                 if conf is not None else "")
    rid = rec.get("rule_id") or "—"
    comment = ("<div style='margin-top:6px;border-top:1px dashed #ccc;padding-top:6px;font-size:11px;color:#555'>"
               "نظر مربی: ____________________<br>نظر فیزیوتراپیست: ____________________</div>"
               if with_comment else "")
    return f"""<figure style="margin:0;width:{width}px;border:1px solid #e0e0e0;border-radius:8px;padding:8px;background:#fafafa">
{_img(src, width - 18)}
<figcaption style="font-size:12px;color:#333;margin-top:6px">
<div><b>وضعیت:</b> {html.escape(rec.get('status_fa', ''))}</div>
<div><b>قاعده:</b> {_bdi(rid)}</div>
<div><b>ویدئو:</b> {html.escape(str(rec.get('video', '')))} — ثانیهٔ {_bdi(rec.get('t_s', ''))}</div>
<div><b>دلیل/توضیح:</b> {html.escape(str(rec.get('reason_fa', '')))}</div>
{conf_line}
{comment}
</figcaption></figure>"""


def write_html(path, summary):
    rows = []
    for r in summary["rules"]:
        ev = r.get("eval") or {}
        rows.append(f"""<tr>
<td>{_bdi(r['rule_id'])}<br><span style='color:#666'>{html.escape(r['name'])}</span></td>
<td>{html.escape(FL.fa_chan(r['channel']))}</td>
<td>{_bdi(r['fires'])}</td>
<td>{_bdi(r['mean_conf'] if r['mean_conf'] is not None else 'نامشخص')}</td>
<td>{_bdi(_pct(ev.get('fp_rate')))}</td>
<td>{_bdi(_num(ev.get('recall')))}</td>
<td>{_bdi(r['skipped'])}</td>
<td>{_badge(r['recommendation'])}<br><span style='color:#666;font-size:11px'>{html.escape(r['reason'])}</span></td>
</tr>""")
    skip_detail = ""
    for r in summary["rules"]:
        if r.get("skip_counts"):
            items = "".join(f"<li>{html.escape(FL.fa_reason(k))} "
                            f"(<span class='ltr' style='color:#999'>{html.escape(k)}</span>): {_bdi(v)}</li>"
                            for k, v in r["skip_counts"].items())
            skip_detail += f"<h4>{_bdi(r['rule_id'])} — دلایل سکوت</h4><ul>{items}</ul>"
    vid_items = []
    for v in summary["videos"]:
        fps_s = "{:.0f}".format(v["fps"])
        hr_s = "{:.0%}".format(v["harness_rate"])
        vid_items.append("<li>{name} — {frames} فریم با نرخ {fps} فریم‌برثانیه، "
                         "احتمال اختلال هارنس {hr}</li>".format(
                             name=html.escape(v["name"]), frames=_bdi(v["frames"]),
                             fps=_bdi(fps_s), hr=_bdi(hr_s)))
    vids = "".join(vid_items)

    # overlay video paths (files are separate; PDF only references them)
    overlay_block = ""
    ov = summary.get("overlay_videos") or []
    if ov:
        items = "".join(f"<li><bdi>{html.escape(p)}</bdi></li>" for p in ov)
        overlay_block = ("<h2>ویدئوی overlay (فایل جداگانه)</h2>"
                         "<p>برای دیدن اسکلت و وضعیت قواعد به‌صورت زنده، این فایل‌ها را باز کنید "
                         "(PDF تصاویر ثابت دارد، ویدئو را پخش نمی‌کند):</p><ul>" + items + "</ul>")

    # selected image gallery
    gallery = summary.get("gallery") or []
    assets = summary.get("assets_subdir", "assets")
    if gallery:
        cards = "".join(_frame_card(g, assets, with_comment=False, width=300) for g in gallery)
        gallery_block = ('<h2>تصاویر منتخب از مهم‌ترین فریم‌ها</h2>'
                         '<p style="color:#666;font-size:12px">فعال‌شدن، نزدیک به فعال‌شدن، '
                         'احتمال خطای هارنس، اطمینان پایین/پوشیدگی، و سکوت‌های مهم.</p>'
                         '<div style="display:flex;flex-wrap:wrap;gap:12px">' + cards + '</div>')
    else:
        gallery_block = ('<h2>تصاویر منتخب</h2><p style="color:#c62828">تصویری در دسترس نیست '
                         '(آیا contact sheet ساخته شد؟).</p>')

    doc = _HEAD.format(title="گزارش اعتبارسنجی قواعد — سنگ‌نوردی") + f"""
<h1>گزارش اعتبارسنجی قواعد حرکتی — سنگ‌نوردی</h1>
<p class="note"><b>اصل حاکم:</b> {PRINCIPLE}<br>
معیار «{html.escape(FL.fa_rec('KEEP_LIVE_AUDIO'))}»: نرخ هشدار غلط ≤۵٪ و بازیابی ≥۶۰٪؛ در غیر این صورت تنزل به تصویری (≤۱۵٪)، گزارش، یا تعویق.
این اعداد <b>پیش‌فرض قابل‌تست</b> هستند، نه حقیقت قطعی.</p>
<p class="disc">{DISCLAIMER}</p>
<h2>ویدئوهای تحلیل‌شده</h2><ul>{vids}</ul>
{overlay_block}
<h2>تصمیم برای هر قاعده</h2>
<table><tr><th>قاعده</th><th>کانال هشدار</th><th>دفعات فعال‌شدن</th><th>میانگین اطمینان</th>
<th>نرخ هشدار غلط</th><th>بازیابی</th><th>دفعات سکوت / رد شدن</th><th>پیشنهاد تصمیم</th></tr>
{''.join(rows)}</table>
{gallery_block}
<h2>دلایل سکوت (بازبینی اصل «سکوت بهتر از هشدار غلط»)</h2>{skip_detail or '<p>—</p>'}
<p class="foot">ابزار آفلاین اعتبارسنجی. بدون رابط محصول، بدون هشدار زنده، بدون backend. صرفاً برای تصمیم‌گیری دربارهٔ قواعد.</p>
</body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


def write_decision_report_html(path, results):
    rows = []
    for rid, r in sorted(results.items()):
        rows.append(f"""<tr><td>{_bdi(rid)}</td>
<td>{_bdi(r['tp'])}</td><td>{_bdi(r['fp'])}</td><td>{_bdi(r['missed'])}</td><td>{_bdi(r['unsure'])}</td>
<td>{_bdi(_num(r['precision']))}</td><td>{_bdi(_num(r['recall']))}</td><td>{_bdi(_pct(r['fp_rate']))}</td>
<td>{_badge(r['recommendation'])}<br><span style='color:#666;font-size:11px'>{html.escape(r['reason'])}</span></td></tr>""")
    doc = _HEAD.format(title="گزارش تصمیم (بر پایهٔ برچسب انسانی)") + f"""
<h1>گزارش تصمیم — بر پایهٔ برچسب مربی/فیزیوتراپیست</h1>
<p class="note"><b>اصل حاکم:</b> {PRINCIPLE}<br>
«{html.escape(FL.fa_rec('KEEP_LIVE_AUDIO'))}» نیازمند نرخ هشدار غلط ≤۵٪، بازیابی ≥۶۰٪، و تأیید صوتی توسط متخصص است؛ در غیر این صورت تنزل می‌یابد.</p>
<p class="disc">{DISCLAIMER}</p>
<table><tr><th>قاعده</th><th>درست (TP)</th><th>هشدار غلط (FP)</th><th>ازدست‌رفته (Missed)</th><th>نامطمئن</th>
<th>دقت (Precision)</th><th>بازیابی (Recall)</th><th>نرخ هشدار غلط</th><th>پیشنهاد تصمیم</th></tr>
{''.join(rows)}</table>
<p class="foot">ابزار آفلاین اعتبارسنجی. بدون رابط محصول / هشدار زنده / backend.</p></body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


def write_backend_comparison_html(path, data):
    """Persian/RTL comparison of legacy vs landmarker pose backends."""
    rows = []
    for v in data.get("videos", []):
        lg, lm = v["legacy"], v["landmarker"]
        fires_lg = "، ".join(f"{_bdi(k)}:{_bdi(n)}" for k, n in lg["fires"].items()) or "—"
        fires_lm = "، ".join(f"{_bdi(k)}:{_bdi(n)}" for k, n in lm["fires"].items()) or "—"
        better = "، ".join(f"{_bdi(rid)}→{html.escape(b)}" for rid, b in v["per_rule_better"].items())
        rows.append(f"""<tr>
<td>{html.escape(v['video'])}<br><span style='color:#888'>{_bdi(v['frames'])} فریم</span></td>
<td>legacy: {_bdi(lg['mean_visibility'])}<br>landmarker: {_bdi(lm['mean_visibility'])}</td>
<td>legacy: {_bdi(lg['full_body_pct'])}٪<br>landmarker: {_bdi(lm['full_body_pct'])}٪</td>
<td>legacy: {_bdi(lg['harness_suspect'])}<br>landmarker: {_bdi(lm['harness_suspect'])}</td>
<td>{_bdi(v['elbow_mean_abs_diff_deg'] if v['elbow_mean_abs_diff_deg'] is not None else '—')}°</td>
<td>{_bdi(v['hip_center_mean_diff_px'] if v['hip_center_mean_diff_px'] is not None else '—')} px</td>
<td>legacy: {fires_lg}<br>landmarker: {fires_lm}</td>
<td>legacy: {_bdi(lg['skips_total'])}<br>landmarker: {_bdi(lm['skips_total'])}</td>
<td style='font-size:11px'>{better}</td></tr>""")
    verdict = data.get("overall_recommendation", "legacy")
    reason = data.get("reason", "")
    doc = _HEAD.format(title="مقایسهٔ backendهای تشخیص بدن") + f"""
<h1>مقایسهٔ backendهای تشخیص بدن — legacy در برابر landmarker</h1>
<p class="note"><b>اصل حاکم:</b> {PRINCIPLE}<br>
هر دو backend رایگان، open-source (Apache-2.0) و کاملاً محلی هستند؛ هیچ ویدئویی به سروری ارسال نمی‌شود.</p>
<p class="disc">{DISCLAIMER}</p>
<p><b>پیشنهاد کلی (advisory):</b> <span class="badge" style="background:#1565c0">{html.escape(verdict)}</span> — {html.escape(reason)}<br>
<span style="color:#888;font-size:12px">پیش‌فرض ابزار تا اثبات برتری روشن، <bdi>legacy</bdi> می‌ماند.</span></p>
<table><tr><th>ویدئو</th><th>میانگین دیده‌شدن</th><th>بدن کامل دیده‌شده</th><th>احتمال خطای هارنس</th>
<th>اختلاف زاویهٔ آرنج</th><th>اختلاف مرکز لگن</th><th>دفعات فعال‌شدن (هر قاعده)</th>
<th>دفعات سکوت/رد</th><th>برای هر قاعده کدام backend بهتر</th></tr>
{''.join(rows) or '<tr><td colspan=9>داده‌ای نبود</td></tr>'}</table>
<p style="color:#666;font-size:12px;margin-top:10px">«اختلاف زاویهٔ آرنج» و «اختلاف مرکز لگن» میانگین قدرمطلق تفاوت دو backend روی فریم‌های مشترک است
(نه خطا نسبت به حقیقت زمینه؛ برای آن به برچسب انسانی نیاز است).</p>
<p class="foot">ابزار آفلاین اعتبارسنجی. بدون رابط محصول / هشدار زنده / backend سرویس. صرفاً برای تصمیم دربارهٔ قواعد و backend.</p>
</body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


def write_contact_sheet_html(path, video_name, picks, assets_subdir):
    if picks:
        cards = "".join(_frame_card(pk, assets_subdir, with_comment=True, width=330) for pk in picks)
    else:
        cards = '<p style="color:#c62828">تصویری در دسترس نیست.</p>'
    doc = _HEAD.format(title=f"برگهٔ بازبینی تصویری — {video_name}") + f"""
<h1>برگهٔ بازبینی تصویری — {html.escape(video_name)}</h1>
<p class="note">برای قضاوت انسانی: آیا ابزار بدن را درست دیده؟ آیا فعال‌شدن‌ها درست بوده‌اند؟
آیا سکوت‌ها درست بوده یا بیش از حد محافظه‌کارانه؟ (اصل حاکم: {PRINCIPLE})</p>
<p class="disc">{DISCLAIMER}</p>
<div style="display:flex;flex-wrap:wrap;gap:14px">{cards}</div>
<p class="foot">ابزار آفلاین اعتبارسنجی. بدون رابط محصول / هشدار زنده / backend.</p></body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)
