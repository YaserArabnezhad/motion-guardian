# -*- coding: utf-8 -*-
"""
fa_labels.py — Persian labels for HUMAN-FACING output only.

IMPORTANT: this maps internal English keys (rule statuses, skip reasons,
recommendations, channels) to Persian display text. It does NOT change any
rule_id, CSV column key, schema field, or analysis logic — only what a human reads.
"""

# recommendations (live_alert_verdict)
RECS = {
    "KEEP_LIVE_AUDIO": "قابل نگهداری به‌عنوان هشدار صوتی زنده",
    "KEEP_LIVE_VISUAL": "قابل نگهداری به‌عنوان هشدار تصویری زنده",
    "DOWNGRADE_TO_VISUAL": "تنزل به هشدار تصویری",
    "DOWNGRADE_TO_REPORT": "تنزل به گزارش پس از تمرین",
    "REPORT_ONLY": "فقط گزارش پس از تمرین",
    "DEFER": "تعویق تا داده بیشتر",
    "REJECT": "رد فعلی",
    "NEEDS_ANNOTATIONS": "نیازمند برچسب‌گذاری انسانی",
}

# alert channels
CHAN = {
    "audio": "صوتی",
    "audio (conditional)": "صوتی (مشروط)",
    "audio_conditional": "صوتی (مشروط)",
    "visual": "تصویری",
    "report_only": "فقط گزارش",
    "none": "—",
}

# per-frame rule status (overlay)
STATUS = {
    "qualifying": "واجد شرایط",
    "skip": "سکوت",
    "silent": "سکوت",
    "idle": "—",
    "fire": "فعال شد",
}

# user states
STATES = {
    "rest": "استراحت",
    "chalk_up": "پودرزدن",
    "shake_out": "تکان‌دادن دست (ریکاوری)",
    "crux": "بخش بحرانی",
}

# known skip / silence reasons (prefix-matched)
REASONS = {
    "low_confidence_or_occlusion": "اطمینان پایین یا پوشیدگی بدن",
    "feet_low_confidence_or_occlusion": "اطمینان پایین یا پوشیدگی پاها",
    "legit_technique:active_pull": "تکنیک مشروع: کشش فعال",
    "insufficient_window": "پنجره زمانی کافی نبود",
    "audio_policy_throttled": "تشخیص ثبت شد، اما سیاست فرکانس جلوی صدا را گرفت",
    "needs_temporal_reposition_detector": "نیازمند تشخیص‌گر زمانی جابجایی پا",
    "not_implemented_offline": "در حالت آفلاین پیاده نشده",
    "below_threshold": "زیر آستانه",
    "harness_suspect": "احتمال اختلال هارنس",
    "hip_visibility<0.6": "دیده‌نشدن کافی لگن",
    "no_pose": "بدنی تشخیص داده نشد",
}

# short overlay tags (ASCII fallback uses the English key; Persian path uses these)
OVERLAY = {
    "FIRE": "فعال شد",
    "SILENT": "سکوت",
    "QUALIFY": "واجد شرایط",
    "HARNESS-SUSPECT": "احتمال خطای هارنس",
    "low confidence": "اطمینان پایین",
    "active pull": "کشش فعال",
    "audio throttled": "صدا محدود شد",
    "detection": "تشخیص",
    "audio": "صوتی",
}


# contact-sheet frame tags
TAGS = {
    "fire": "فعال‌شدن",
    "near_fire": "نزدیک به فعال‌شدن",
    "silence": "سکوت درست",
    "skip": "سکوت / رد",
    "harness_suspect": "احتمال خطای هارنس",
}


def fa_tag(key):
    return TAGS.get(str(key), str(key))


def fa_reason(s):
    """Translate a (possibly compound) reason string to Persian, keeping any
    technical suffix readable. Examples:
      'user_state:rest' -> 'حالت کاربر: استراحت'
      'harness_suspect:hip_visibility<0.6' -> 'احتمال اختلال هارنس: دیده‌نشدن کافی لگن'
      'low_confidence_or_occlusion(hip/feet)' -> 'اطمینان پایین یا پوشیدگی بدن (hip/feet)'
    """
    if not s:
        return ""
    s = str(s)
    if s in REASONS:
        return REASONS[s]
    # user_state:<state>
    if s.startswith("user_state:"):
        st = s.split(":", 1)[1]
        return "حالت کاربر: " + STATES.get(st, st)
    # prefix:suffix
    if ":" in s:
        pre, suf = s.split(":", 1)
        pre_fa = REASONS.get(pre, pre)
        suf_fa = REASONS.get(suf, suf)
        return f"{pre_fa}: {suf_fa}"
    # base(extra)
    if "(" in s:
        base, extra = s.split("(", 1)
        base = base.strip()
        if base in REASONS:
            return f"{REASONS[base]} ({extra}"
    return REASONS.get(s, s)


def fa_rec(key):
    return RECS.get(str(key), str(key))


def fa_chan(key):
    return CHAN.get(str(key), str(key))
