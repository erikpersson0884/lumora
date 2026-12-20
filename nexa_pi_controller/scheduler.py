"""Background timer scheduler."""

import time
from datetime import datetime


def resume_pause(timers, end, now, last_fired):
    pause = timers.pop("pause", None)
    if not pause:
        return False
    for countdown in timers["countdowns"]:
        countdown["run_at"] += max(0, end - pause["started_at"])
    current = datetime.fromtimestamp(now)
    minute_start = current.replace(second=0, microsecond=0).timestamp()
    if pause["started_at"] <= now and end >= minute_start:
        stamp = current.strftime("%Y-%m-%d %H:%M")
        for schedule in timers["schedules"]:
            if schedule["time"] == current.strftime("%H:%M") and current.weekday() in schedule["days"]:
                last_fired[schedule["id"]] = stamp
    return True


def expire_pause(timers, now, last_fired):
    pause = timers.get("pause")
    if pause and pause["until"] is not None and now >= pause["until"]:
        return resume_pause(timers, pause["until"], now, last_fired)
    return False


def scheduler(timers, apply, save_timers, timer_lock, last_fired):
    while True:
        try:
            now = datetime.now()
            hhmm = now.strftime("%H:%M")
            stamp = now.strftime("%Y-%m-%d %H:%M")
            due = []
            with timer_lock:
                timestamp = time.time()
                if expire_pause(timers, timestamp, last_fired):
                    save_timers()
                if not timers.get("pause"):
                    for schedule in timers["schedules"]:
                        if (schedule["enabled"] and schedule["time"] == hhmm
                                and now.weekday() in schedule["days"]
                                and last_fired.get(schedule["id"]) != stamp):
                            last_fired[schedule["id"]] = stamp
                            due.append((schedule["units"], schedule["action"] == "on"))

                    keep = []
                    for countdown in timers["countdowns"]:
                        late = timestamp - countdown["run_at"]
                        if late < 0:
                            keep.append(countdown)
                        elif late <= 60:
                            due.append((countdown["units"], countdown["action"] == "on"))
                    if len(keep) != len(timers["countdowns"]):
                        timers["countdowns"] = keep
                        save_timers()

                for units, on in due:
                    for unit in units:
                        try:
                            apply(unit, on)
                        except Exception as e:
                            print("Timer failed to send:", e, flush=True)
                        time.sleep(0.2)
        except Exception as e:
            print("Scheduler error:", e, flush=True)
        time.sleep(1)
