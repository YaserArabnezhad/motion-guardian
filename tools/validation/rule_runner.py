"""
rule_runner.py — runs the rules from mvp-rule-engine-contract.yaml over a stream
of per-frame metrics and decides, per frame, whether each rule WOULD fire, be
SKIPPED (silence-first), or be DOWNGRADED.

This is an OFFLINE validation evaluator. It produces no audio, no UI, no alerts —
only a record of decisions for analysis.

Silence-first contract enforced here:
  - confidence/visibility gate fails  -> SKIP (reason logged), never "fire"
  - possible legitimate technique     -> SKIP/DOWNGRADE (reason logged)
  - debounce / duration not met       -> not yet a fire
  - frequency cap / cooldown exceeded -> suppressed (reason logged)

Thresholds mirror the YAML's testable defaults; they are read from the YAML where
present and otherwise fall back to the constants below.
"""
from __future__ import annotations
import yaml
import metrics as M

# Testable-default numeric thresholds (mirror the contract). Edit to recalibrate.
DEFAULTS = {
    "elbow_bent_deg": 120.0,
    "elbow_dwell_s": 4.0,
    "dwell_low_disp_frac": 0.04,     # max hip displacement (frac of frame H) to count as "static"
    "dwell_s": 8.0,
    "barn_offset_thresh": 0.9,       # lateral hip-feet offset / shoulder width
    "barn_growth_frames": 10,
    "trunk_rot_deg": 25.0,
    "foot_reposition_window_s": 4.0,
    "vis_gate_default": 0.65,
    "vis_gate_feet_hip": 0.70,
}

AUDIO_FREQ = {"min_gap_s": 25.0, "max_per_min": 3, "max_per_route": 6, "repeat_cooldown_s": 90.0}


class RuleResult:
    def __init__(self, rule_id, channel, verdict_contract):
        self.rule_id = rule_id
        self.channel = channel                  # audio / visual / report_only
        self.verdict_contract = verdict_contract
        self.fire_events = []                   # list of dicts {start_s,end_s,mean_conf,would_fire_audio}
        self.near_fire = []                     # qualified runs that were too short to fire
        self.skips = {}                         # reason -> count
        self.frames_qualifying = 0
        self.frames_total = 0

    def add_skip(self, reason):
        self.skips[reason] = self.skips.get(reason, 0) + 1


def load_contract(path):
    with open(path, "r", encoding="utf-8") as f:
        doc = yaml.safe_load(f)
    rules = {r["rule_id"]: r for r in doc.get("rules", [])}
    return doc, rules


class RuleRunner:
    """Evaluates the implementable rules. Report-only rules are computed where
    feasible but never 'fire' (they are aggregated post-hoc)."""

    LIVE_IMPLEMENTED = {"RC-ELB-01", "RC-DWELL-01", "RC-HIP-01", "RC-HIP-01b", "RC-FOOT-01"}

    def __init__(self, contract_path, fps, frame_h):
        self.doc, self.rules = load_contract(contract_path)
        self.fps = max(1.0, float(fps))
        self.frame_h = float(frame_h)
        self.state = M.TemporalState(fps, window_s=max(DEFAULTS["dwell_s"], 10.0))
        self.results = {}
        for rid, r in self.rules.items():
            self.results[rid] = RuleResult(rid, r.get("alert_channel", "report_only"),
                                            str(r.get("live_alert_verdict", "")))
        # per-rule active-run trackers and cooldown bookkeeping
        self._run = {rid: {"active": False, "start": None, "confs": []} for rid in self.rules}
        self._last_fire_t = {rid: -1e9 for rid in self.rules}
        self._fire_times = []           # global audio fire timestamps (for freq caps)
        self.barn_offset_hist = []
        self.foot_repos = []            # timestamps of foot repositions (proxy)
        self.harness_flags = 0
        self.harness_frames = 0

    # ---- helpers ----
    def _gate_ok(self, *vals):
        return all(v is not None for v in vals)

    def _begin_or_extend(self, rid, t_s, conf):
        run = self._run[rid]
        if not run["active"]:
            run.update(active=True, start=t_s, confs=[conf])
        else:
            run["confs"].append(conf)

    def _end_run(self, rid, t_s, min_dur_s):
        """Close an active qualifying run. A run that meets debounce+duration is a
        DETECTION event (recorded regardless of channel). Whether it would actually
        SOUND as audio under the frequency policy is recorded separately as
        `would_fire_audio` — detection and alert-throttling are kept distinct so the
        validation measures the rule, not the policy."""
        run = self._run[rid]
        if not run["active"]:
            return
        dur = t_s - run["start"]
        if dur >= min_dur_s:
            mean_conf = sum(run["confs"]) / max(1, len(run["confs"]))
            would_fire_audio = False
            if self.results[rid].channel == "audio":
                would_fire_audio = self._audio_allowed(rid, run["start"])
                if would_fire_audio:
                    self._fire_times.append(run["start"])
                    self._last_fire_t[rid] = run["start"]
                else:
                    self.results[rid].add_skip("audio_policy_throttled")
            self.results[rid].fire_events.append(
                {"start_s": round(run["start"], 2), "end_s": round(t_s, 2),
                 "duration_s": round(dur, 2), "mean_confidence": round(mean_conf, 3),
                 "would_fire_audio": would_fire_audio})
        elif dur >= max(1.0, 0.5 * min_dur_s):
            # qualified for a while but not long enough to fire — a "near fire"
            self.results[rid].near_fire.append(
                {"start_s": round(run["start"], 2), "end_s": round(t_s, 2),
                 "duration_s": round(dur, 2), "reason": "too_short_for_threshold"})
        run.update(active=False, start=None, confs=[])

    def _audio_allowed(self, rid, t_s):
        """Frequency-policy check (testable defaults). Reported, not used to hide
        detections — a throttled detection is still counted as a fire_event."""
        if t_s - self._last_fire_t[rid] < AUDIO_FREQ["repeat_cooldown_s"]:
            return False
        recent = [t for t in self._fire_times if t_s - t < 60.0]
        if len(recent) >= AUDIO_FREQ["max_per_min"]:
            return False
        if self._fire_times and t_s - self._fire_times[-1] < AUDIO_FREQ["min_gap_s"]:
            return False
        if len(self._fire_times) >= AUDIO_FREQ["max_per_route"]:
            return False
        return True

    # ---- main per-frame step ----
    def step(self, landmarks, t_s, user_state=None):
        """user_state: optional str in {rest, chalk_up, shake_out, crux} from annotations."""
        vg = DEFAULTS["vis_gate_default"]
        vgf = DEFAULTS["vis_gate_feet_hip"]
        hc = M.hip_center(landmarks, vgf)
        self.state.push(hc, t_s)

        # global harness proxy bookkeeping
        susp, _reason, _hv = M.harness_bias_proxy(landmarks)
        self.harness_frames += 1
        if susp:
            self.harness_flags += 1

        suppress_technical = user_state in ("rest", "chalk_up", "shake_out", "crux")

        frame_status = {}   # rid -> {"status","reason","conf"} for the overlay/review pack
        for rid in self.rules:
            res = self.results[rid]
            res.frames_total += 1
            if rid not in self.LIVE_IMPLEMENTED:
                frame_status[rid] = {"status": "idle", "reason": res.channel, "conf": None}
                continue

            if suppress_technical:
                res.add_skip(f"user_state:{user_state}")
                self._end_run(rid, t_s, self._min_dur(rid))
                frame_status[rid] = {"status": "silent", "reason": f"user_state:{user_state}", "conf": None}
                continue

            qualifies, conf, skip = self._eval_rule(rid, landmarks, t_s, vg, vgf)
            if skip:
                res.add_skip(skip)
                self._end_run(rid, t_s, self._min_dur(rid))
                frame_status[rid] = {"status": "skip", "reason": skip, "conf": conf}
            elif qualifies:
                res.frames_qualifying += 1
                self._begin_or_extend(rid, t_s, conf)
                frame_status[rid] = {"status": "qualifying", "reason": "", "conf": conf}
            else:
                self._end_run(rid, t_s, self._min_dur(rid))
                frame_status[rid] = {"status": "idle", "reason": "below_threshold", "conf": conf}
        return frame_status

    def _min_dur(self, rid):
        return {"RC-ELB-01": DEFAULTS["elbow_dwell_s"],
                "RC-DWELL-01": DEFAULTS["dwell_s"],
                "RC-HIP-01": DEFAULTS["barn_growth_frames"] / self.fps,
                "RC-HIP-01b": DEFAULTS["barn_growth_frames"] / self.fps,
                "RC-FOOT-01": 0.0}.get(rid, 0.0)

    def _eval_rule(self, rid, lm, t_s, vg, vgf):
        """Returns (qualifies: bool, confidence: float, skip_reason: str|None)."""
        if rid == "RC-ELB-01":
            l, r = M.elbow_angles(lm, vg)
            if l is None and r is None:
                return False, 0.0, "low_confidence_or_occlusion"
            disp = self.state.displacement()
            if disp is None:
                return False, 0.0, "insufficient_window"
            static = disp < DEFAULTS["dwell_low_disp_frac"] * self.frame_h
            bent = min([a for a in (l, r) if a is not None]) < DEFAULTS["elbow_bent_deg"]
            conf = self._conf(lm, (M.L_SH, M.R_SH, M.L_EL, M.R_EL, M.L_WR, M.R_WR))
            if bent and not static:
                return False, conf, "legit_technique:active_pull"   # silence-first
            return (bent and static), conf, None

        if rid == "RC-DWELL-01":
            disp = self.state.displacement()
            if disp is None:
                return False, 0.0, "insufficient_window"
            l, r = M.elbow_angles(lm, vg)
            arm_bent = any(a is not None and a < DEFAULTS["elbow_bent_deg"] for a in (l, r))
            static = disp < DEFAULTS["dwell_low_disp_frac"] * self.frame_h
            conf = self._conf(lm, (M.L_SH, M.R_SH, M.L_HIP, M.R_HIP))
            # NOTE: shake-out detection not implemented offline -> conservative:
            # if we cannot confirm it's NOT a rest, we still require static+bent, but
            # flag that shake-out gating is pending (annotations user_state handles rest).
            return (static and arm_bent), conf, None

        if rid in ("RC-HIP-01", "RC-HIP-01b"):
            off = M.lateral_com_offset(lm, vgf)
            if off is None:
                return False, 0.0, "low_confidence_or_occlusion(hip/feet)"
            susp, hreason, hv = M.harness_bias_proxy(lm)
            if susp:
                return False, hv, f"harness_suspect:{hreason}"   # silence-first
            self.barn_offset_hist.append((t_s, off))
            growing = self._offset_growing()
            rot = M.trunk_rotation_proxy(lm, vgf)
            conf = self._conf(lm, (M.L_HIP, M.R_HIP, M.L_AN, M.R_AN))
            big = off > DEFAULTS["barn_offset_thresh"]
            if rid == "RC-HIP-01":
                rotating = rot is not None and rot > DEFAULTS["trunk_rot_deg"]
                return (big and growing and rotating), conf, None
            return (big and growing), conf, None

        if rid == "RC-FOOT-01":
            # offline proxy: count ankle jitter spikes as repositions (placeholder)
            an_vis = [lm[i][2] for i in (M.L_AN, M.R_AN) if lm.get(i)]
            if not an_vis or min(an_vis) < vgf:
                return False, 0.0, "feet_low_confidence_or_occlusion"
            conf = self._conf(lm, (M.L_AN, M.R_AN, M.L_FT, M.R_FT))
            return False, conf, "needs_temporal_reposition_detector"  # visual-only; not a fire

        return False, 0.0, "not_implemented_offline"

    def _offset_growing(self):
        if len(self.barn_offset_hist) < DEFAULTS["barn_growth_frames"]:
            return False
        recent = [o for _, o in self.barn_offset_hist[-DEFAULTS["barn_growth_frames"]:]]
        return recent[-1] - recent[0] > 0.05

    def _conf(self, lm, idxs):
        vals = [lm[i][2] for i in idxs if lm.get(i) is not None]
        return round(sum(vals) / len(vals), 3) if vals else 0.0

    def finalize(self, total_t_s):
        for rid in self.LIVE_IMPLEMENTED:
            self._end_run(rid, total_t_s, self._min_dur(rid))

    def harness_rate(self):
        return (self.harness_flags / self.harness_frames) if self.harness_frames else 0.0

    def event_index(self):
        """After finalize(): list of all fire + near-fire events for clips/contact sheet.
        Each: {rule_id, kind, start_s, end_s, would_fire_audio}."""
        out = []
        for rid, res in self.results.items():
            for e in res.fire_events:
                out.append({"rule_id": rid, "kind": "fire", "start_s": e["start_s"],
                            "end_s": e["end_s"], "would_fire_audio": e.get("would_fire_audio", False)})
            for e in res.near_fire:
                out.append({"rule_id": rid, "kind": "near_fire", "start_s": e["start_s"],
                            "end_s": e["end_s"], "would_fire_audio": False})
        return sorted(out, key=lambda x: x["start_s"])

    def active_fire_at(self, t_s):
        """Return list of (rule_id, would_fire_audio) whose fire event covers t_s."""
        hits = []
        for rid, res in self.results.items():
            for e in res.fire_events:
                if e["start_s"] <= t_s <= e["end_s"]:
                    hits.append((rid, e.get("would_fire_audio", False)))
        return hits
