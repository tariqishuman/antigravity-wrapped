#!/usr/bin/env python3
"""
Antigravity Wrapped — Local Analytics & 9:16 Story Generator
Zero external dependencies (Python 3.9+ stdlib only).
100% local & privacy-first: reads ~/.gemini/antigravity and outputs a self-contained HTML file.
"""

import argparse
import getpass
import json
import os
import re
import sqlite3
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

MODEL_COLORS = ["#CCFF00", "#FF4D8D", "#38BDF8", "#FACC15", "#FFFFFF"]

DAY_MAP_ID = {
    "Monday": ("SEN", "SENIN"),
    "Tuesday": ("SEL", "SELASA"),
    "Wednesday": ("RAB", "RABU"),
    "Thursday": ("KAM", "KAMIS"),
    "Friday": ("JUM", "JUMAT"),
    "Saturday": ("SAB", "SABTU"),
    "Sunday": ("MIN", "MINGGU"),
}

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def get_local_tz():
    return datetime.now().astimezone().tzinfo


def get_tz_label():
    now = datetime.now().astimezone()
    off = now.utcoffset()
    if off is not None:
        hrs = int(off.total_seconds() // 3600)
        if hrs == 7:
            return "WIB"
        if hrs == 8:
            return "WITA"
        if hrs == 9:
            return "WIT"
        return f"UTC{hrs:+d}"
    return now.tzname() or "LOCAL"


def clean_model_name(m: str) -> str:
    if not m:
        return "Unknown"
    ml = m.lower()
    if "neon" in ml:
        return "Gemini 4 Neon"
    if "carbon" in ml:
        return "Gemini 4 Carbon"
    if "hydrogen" in ml:
        return "Gemini 4 Hydrogen"
    if "flash" in ml and "worker" in ml:
        return "Gemini Flash"
    if "orchestrator" in ml:
        return "Gemini Orchestrator"
    if "2.5-pro" in ml or "2_5_pro" in ml:
        return "Gemini 2.5 Pro"
    if "2.5-flash" in ml or "2_5_flash" in ml:
        return "Gemini 2.5 Flash"
    if "3-pro" in ml or "3_pro" in ml:
        return "Gemini 3 Pro"
    if "3-flash" in ml or "3_flash" in ml:
        return "Gemini 3 Flash"
    if "claude" in ml:
        if "opus" in ml:
            return "Claude Opus"
        if "sonnet" in ml:
            return "Claude Sonnet"
        return "Claude"
    return m


def format_tokens(total: int):
    if total >= 1_000_000_000:
        return f"{total / 1_000_000_000:.1f}".replace(".", ","), "M"
    if total >= 1_000_000:
        return f"{total / 1_000_000:.1f}".replace(".", ","), "JT"
    if total >= 1_000:
        return f"{total / 1_000:.1f}".replace(".", ","), "RB"
    return str(total), ""


def extract_user_text(raw: str) -> str:
    if not isinstance(raw, str):
        return ""
    m = re.search(r"<USER_REQUEST>(.*?)</USER_REQUEST>", raw, re.S)
    if m:
        txt = m.group(1).strip()
    else:
        txt = re.split(
            r"The current local time is:|<ADDITIONAL_METADATA>|<USER_SETTINGS_CHANGE>|<EPHEMERAL_MESSAGE>",
            raw,
        )[0].strip()
    return txt


def compute_wrapped_data(base_dir: Path, user_name: str, exclude_conv: str = "") -> dict:
    brain_dir = base_dir / "brain"
    db_path = base_dir / "conversation_summaries.db"
    local_tz = get_local_tz()
    tz_label = get_tz_label()

    total_steps_transcript = 0
    user_msgs = 0
    user_chars = 0
    laughs = 0
    polite = 0
    recon_hits = 0
    total_input = 0
    total_cache = 0
    total_output = 0

    tool_counts = Counter()
    model_counts = Counter()
    hour_counts = Counter()
    weekday_counts = Counter()
    date_counts = Counter()
    all_ts = []
    candidate_prompts = []

    if brain_dir.exists():
        for d in sorted(brain_dir.iterdir()):
            if not d.is_dir() or d.name == exclude_conv:
                continue
            tpath = d / ".system_generated" / "logs" / "transcript.jsonl"
            if not tpath.exists():
                continue
            with open(tpath, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rec = json.loads(line)
                    except Exception:
                        continue

                    total_steps_transcript += 1
                    ts_str = rec.get("created_at")
                    ts = None
                    if ts_str:
                        try:
                            ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00")).astimezone(local_tz)
                            all_ts.append(ts)
                        except Exception:
                            ts = None

                    if rec.get("type") == "USER_INPUT":
                        txt = extract_user_text(rec.get("content") or "")
                        if txt:
                            user_msgs += 1
                            user_chars += len(txt)
                            tl = txt.lower()
                            laughs += len(re.findall(r"(?:wkwk|kwkw|hehe|haha|xixi|awok|kekw|lol|lmao)\w*", tl))
                            polite += len(re.findall(r"\b(?:tolong|makasih|terima kasih|please|thanks|thank you|dong|yuk)\b", tl))
                            recon_hits += len(re.findall(r"\brecon\b", tl))
                            if 20 <= len(txt) <= 95 and not txt.startswith("#") and "http" not in tl:
                                candidate_prompts.append(txt.replace("\n", " ").strip())
                            if ts:
                                hour_counts[ts.hour] += 1
                                weekday_counts[ts.strftime("%A")] += 1
                                date_counts[ts.strftime("%Y-%m-%d")] += 1

                    if rec.get("source") == "MODEL":
                        m = rec.get("model")
                        if m:
                            model_counts[clean_model_name(m)] += 1
                        total_input += int(rec.get("input_tokens") or 0)
                        total_cache += int(rec.get("cache_read_tokens") or 0)
                        total_output += int(rec.get("output_tokens") or 0)
                        for tc in rec.get("tool_calls") or []:
                            tn = tc.get("name")
                            if tn:
                                tool_counts[tn] += 1

    # Query conversation_summaries.db if present
    db_main_convs = 0
    db_sub_convs = 0
    db_total_steps = 0
    proj_steps = Counter()
    top_sessions = []

    if db_path.exists():
        try:
            conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
            cur = conn.cursor()
            rows = cur.execute(
                """
                SELECT conversation_id, preview, step_count, last_modified_time, workspace_uris, parent_conversation_id
                FROM conversation_summaries
                WHERE conversation_id != ?
                """,
                (exclude_conv,),
            ).fetchall()
            conn.close()

            main_rows = [r for r in rows if not r[5]]
            sub_rows = [r for r in rows if r[5]]
            db_main_convs = len(main_rows)
            db_sub_convs = len(sub_rows)
            db_total_steps = sum(int(r[2] or 0) for r in rows)

            for r in main_rows:
                steps_r = int(r[2] or 0)
                uris = r[4] or ""
                matched_proj = False
                if uris:
                    try:
                        arr = json.loads(uris)
                        for u in arr:
                            name = unquote(u).rstrip("/").split("/")[-1]
                            if name and name.lower() != "system32":
                                proj_steps[name] += steps_r
                                matched_proj = True
                    except Exception:
                        pass
                if not matched_proj:
                    proj_steps["PC & Life Ops"] += steps_r

            for r in sorted(main_rows, key=lambda x: int(x[2] or 0), reverse=True)[:5]:
                title = (r[1] or "Untitled Session").strip()
                date_str = (r[3] or "")[:10]
                top_sessions.append({"title": title, "steps": int(r[2] or 0), "date": date_str})
        except Exception:
            pass

    # Merge tool aliases cleanly
    merged_tools = Counter()
    for k, v in tool_counts.items():
        if k in ("read_file", "view_file"):
            merged_tools["read / view_file"] += v
        elif k in ("edit_file", "replace_file_content", "multi_replace_file_content"):
            merged_tools["edit / replace"] += v
        elif k in ("write_file", "write_to_file"):
            merged_tools["write_file"] += v
        else:
            merged_tools[k] += v

    total_all_tokens = total_input + total_cache + total_output
    tok_num, tok_unit = format_tokens(total_all_tokens)
    total_steps = max(db_total_steps, total_steps_transcript)
    total_convs = db_main_convs + db_sub_convs if (db_main_convs + db_sub_convs) > 0 else len(list(brain_dir.iterdir())) if brain_dir.exists() else 0

    # Streak & active days
    active_dates = sorted(date_counts.keys())
    longest_streak = 0
    cur_streak = 0
    prev_dt = None
    for ds in active_dates:
        dt = datetime.strptime(ds, "%Y-%m-%d").date()
        if prev_dt and (dt - prev_dt).days == 1:
            cur_streak += 1
        else:
            cur_streak = 1
        longest_streak = max(longest_streak, cur_streak)
        prev_dt = dt

    # Models breakdown
    total_m = sum(model_counts.values()) or 1
    top_m = model_counts.most_common(4)
    models_list = []
    used_pct = 0
    for i, (mname, mcnt) in enumerate(top_m):
        pct = max(1, round((mcnt / total_m) * 100))
        used_pct += pct
        models_list.append({"n": mname, "p": pct, "c": MODEL_COLORS[i % len(MODEL_COLORS)]})
    if used_pct < 100 and len(model_counts) > 4:
        models_list.append({"n": "Others", "p": 100 - used_pct, "c": MODEL_COLORS[4]})
    elif models_list:
        models_list[0]["p"] += (100 - used_pct)

    # Hours & Weekdays
    hours_arr = [hour_counts.get(h, 0) for h in range(24)]
    peak_hour = max(range(24), key=lambda h: hours_arr[h]) if any(hours_arr) else 13
    sleep_prompts = sum(hours_arr[1:7])

    weekdays_arr = []
    total_wd = sum(weekday_counts.values()) or 1
    for wd in DAY_ORDER:
        short_id, _ = DAY_MAP_ID[wd]
        weekdays_arr.append({"d": short_id, "v": weekday_counts.get(wd, 0)})
    peak_wd_en = max(DAY_ORDER, key=lambda wd: weekday_counts.get(wd, 0))
    quiet_wd_en = min(DAY_ORDER, key=lambda wd: weekday_counts.get(wd, 0))
    peak_day_id = DAY_MAP_ID[peak_wd_en][1]
    quiet_day_id = DAY_MAP_ID[quiet_wd_en][1]
    peak_day_count = weekday_counts.get(peak_wd_en, 0)
    quiet_day_count = weekday_counts.get(quiet_wd_en, 0)
    peak_day_pct = round((peak_day_count / total_wd) * 100)

    # Top projects
    top_projects = [{"n": k, "s": v, "tag": "Project"} for k, v in proj_steps.most_common(5)]
    if not top_projects:
        top_projects = [{"n": "Local Workspace", "s": total_steps, "tag": "Main"}]

    # Period string
    now_year = datetime.now().year
    if all_ts:
        first_d = min(all_ts).strftime("%d %b %Y")
        last_d = max(all_ts).strftime("%d %b %Y")
        period = f"{first_d} – {last_d}"
    else:
        period = f"Antigravity {now_year}"

    # Pick archetype & mantra dynamically
    top_tool_name = merged_tools.most_common(1)[0][0] if merged_tools else "run_command"
    if recon_hits >= 3:
        mantra = "\"RECON SAMPAI AKARNYA!\""
        mantra_sub = "Tiap buka repo baru, langsung suruh agent bedah semua file sampai akar. Trust issue sama codebase sendiri ya bang? 🤨"
        archetype = {
            "title": "THE FULL-STACK RECON COMMANDER",
            "accentWord": "RECON",
            "desc": "Si komandan oprek serba bisa. Sebelum ngoding selalu recon dulu sampai tuntas, terus delegasiin kerja berat ke AI dengan santai.",
            "tags": [f"#RajaHari{peak_day_id.title()}", "#TimReconDulu", "#TidurSehat" if sleep_prompts == 0 else "#ModeKalong"],
        }
    elif top_tool_name == "run_command":
        mantra = "\"GAS JALANIN DI TERMINAL!\""
        mantra_sub = f"Kamu nyuruh AI eksekusi run_command sampai {merged_tools['run_command']:,} kali. Keyboardmu masih aman kan bang? 😭"
        archetype = {
            "title": "THE TERMINAL OVERLORD",
            "accentWord": "TERMINAL",
            "desc": "Nggak mau ribet klik sana-sini—semua masalah kelar lewat command line dan delegasi agent otomatis.",
            "tags": [f"#RajaHari{peak_day_id.title()}", "#CLIWarrior", "#TidurSehat" if sleep_prompts == 0 else "#ModeKalong"],
        }
    else:
        mantra = "\"BANTU RAPIIIN CODE INI!\""
        mantra_sub = "Paling doyan ngoprek & refactor bareng AI sampai rapi jali tanpa sisa bug."
        archetype = {
            "title": "THE CODE ARCHITECT",
            "accentWord": "ARCHITECT",
            "desc": "Fokus tinggi, iterasi cepat, dan selalu ngejar hasil yang clean bareng squad AI andalan.",
            "tags": [f"#RajaHari{peak_day_id.title()}", "#CleanCode", "#TidurSehat" if sleep_prompts == 0 else "#ModeKalong"],
        }

    # Pick up to 3 fun prompts
    emojis = ["⚡", "🔥", "✨"]
    fun_prompts = [f'{emojis[i % 3]} "{p}"' for i, p in enumerate(candidate_prompts[:3])]
    if not fun_prompts:
        fun_prompts = [
            '⚡ "Bantu cek repo ini dari awal sampai akhir"',
            '🔥 "Tolong fix error ini biar langsung jalan"',
            '✨ "Buatin tampilan yang cakep & modern"',
        ]

    busiest_date, busiest_msgs = date_counts.most_common(1)[0] if date_counts else ("-", 0)

    return {
        "user": user_name,
        "handle": f"{re.sub(r'[^a-z0-9]', '', user_name.lower()) or 'dev'}.wrapped",
        "year": now_year,
        "yearShort": f"'{str(now_year)[-2:]}",
        "period": period,
        "lang": "id",
        "tzLabel": tz_label,
        "stats": {
            "totalTokens": total_all_tokens,
            "tokensNumber": tok_num,
            "tokensUnit": tok_unit,
            "novelsEq": max(1, round(total_all_tokens / 150_000)),
            "totalSteps": total_steps,
            "totalConvs": total_convs,
            "mainConvs": db_main_convs,
            "subConvs": db_sub_convs,
            "totalToolCalls": sum(tool_counts.values()),
            "userMsgs": user_msgs,
            "ratio": max(1, round(total_steps / max(1, user_msgs))),
            "activeDays": len(active_dates),
            "longestStreak": longest_streak,
            "laughs": laughs,
            "polite": polite,
            "avgChars": round(user_chars / max(1, user_msgs)),
            "busiestDayDate": busiest_date,
            "busiestDayMsgs": busiest_msgs,
        },
        "topProjects": top_projects,
        "topSessions": top_sessions[:2] or [{"title": "Main Marathon Session", "steps": total_steps, "date": busiest_date}],
        "hours": hours_arr,
        "peakHour": peak_hour,
        "peakHourCount": hours_arr[peak_hour],
        "sleepPrompts": sleep_prompts,
        "weekdays": weekdays_arr,
        "peakDay": peak_day_id,
        "peakDayCount": peak_day_count,
        "peakDayPct": peak_day_pct,
        "quietDay": quiet_day_id,
        "quietDayCount": quiet_day_count,
        "topTools": [{"n": k, "c": v} for k, v in merged_tools.most_common(5)],
        "models": models_list or [{"n": "Gemini", "p": 100, "c": "#CCFF00"}],
        "mantra": mantra,
        "mantraSub": mantra_sub,
        "funPrompts": fun_prompts,
        "archetype": archetype,
    }


def inject_into_template(template_path: Path, data: dict, output_path: Path):
    html = template_path.read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    pattern = r"/\*__WRAPPED_DATA__\*/.*?/\*__END_WRAPPED_DATA__\*/"
    replacement = f"/*__WRAPPED_DATA__*/{payload}/*__END_WRAPPED_DATA__*/"
    new_html, count = re.subn(pattern, lambda _: replacement, html, flags=re.S)
    if count == 0:
        raise RuntimeError("Template placeholder /*__WRAPPED_DATA__*/ not found.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(new_html, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Generate Antigravity Wrapped 9:16 Story HTML from local history.")
    parser.add_argument("--data-dir", default=str(Path.home() / ".gemini" / "antigravity"), help="Path to Antigravity appDataDir")
    parser.add_argument("--user", default=getpass.getuser(), help="Display name for Wrapped")
    parser.add_argument("--exclude-conv", default="", help="Optional conversation ID to exclude (e.g. current chat)")
    parser.add_argument("--template", default=str(Path(__file__).resolve().parent.parent / "templates" / "wrapped_template.html"), help="HTML template path")
    parser.add_argument("--output", default="antigravity_wrapped.html", help="Output HTML file path")
    parser.add_argument("--stats-json", default="", help="Optional path to also save raw computed stats JSON")
    args = parser.parse_args()

    data = compute_wrapped_data(Path(args.data_dir), args.user, args.exclude_conv)

    if args.stats_json:
        sp = Path(args.stats_json)
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    inject_into_template(Path(args.template), data, Path(args.output))
    print(f"OK: Generated {args.output} for {data['user']} ({data['stats']['totalSteps']} steps, {data['stats']['tokensNumber']}{data['stats']['tokensUnit']} tokens)")


if __name__ == "__main__":
    main()
