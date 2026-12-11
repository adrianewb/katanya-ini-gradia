"""Backend functions the UI calls. The UI never writes SQL itself."""
from datetime import date, datetime, timedelta

import database

DATE_FMT = "%Y-%m-%d"


def _iso(d):
    return d.strftime(DATE_FMT)


def _week_range(today=None):
    """Monday to Sunday of the current week."""
    today = today or date.today()
    monday = today - timedelta(days=today.weekday())
    return monday, monday + timedelta(days=6)


def _percent(done, total):
    return round(100 * done / total) if total else 0


def init_app():
    database.init_db()


# ---------------------------------------------------------------- tasks
def add_task(title, description, deadline, priority):
    return database.execute(
        "INSERT INTO tasks (title, description, deadline, priority) VALUES (?, ?, ?, ?)",
        (title, description, deadline, priority),
    )


def update_task(task_id, title, description, deadline, priority):
    database.execute(
        "UPDATE tasks SET title=?, description=?, deadline=?, priority=? WHERE id=?",
        (title, description, deadline, priority, task_id),
    )


def delete_task(task_id):
    database.execute("DELETE FROM tasks WHERE id=?", (task_id,))


def set_task_done(task_id, done):
    database.execute("UPDATE tasks SET is_done=? WHERE id=?", (1 if done else 0, task_id))


def get_weekly_tasks():
    """Tasks whose deadline falls in the current week."""
    monday, sunday = _week_range()
    return database.query(
        "SELECT * FROM tasks WHERE deadline BETWEEN ? AND ? ORDER BY deadline, id",
        (_iso(monday), _iso(sunday)),
    )


def get_upcoming_tasks():
    """Unfinished tasks, closest deadline first. days_left is negative when overdue."""
    today = date.today()
    rows = database.query(
        """SELECT * FROM tasks WHERE is_done = 0
           ORDER BY deadline,
                    CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END,
                    id"""
    )
    for row in rows:
        deadline = datetime.strptime(row["deadline"], DATE_FMT).date()
        row["days_left"] = (deadline - today).days
    return rows


# ------------------------------------------------------------ schedules
def add_schedule(title, description, day, start_time, end_time):
    return database.execute(
        "INSERT INTO schedules (title, description, date, start_time, end_time) VALUES (?, ?, ?, ?, ?)",
        (title, description, day, start_time, end_time),
    )


def update_schedule(schedule_id, title, description, day, start_time, end_time):
    database.execute(
        "UPDATE schedules SET title=?, description=?, date=?, start_time=?, end_time=? WHERE id=?",
        (title, description, day, start_time, end_time, schedule_id),
    )


def delete_schedule(schedule_id):
    database.execute("DELETE FROM schedules WHERE id=?", (schedule_id,))


def set_schedule_done(schedule_id, done):
    database.execute("UPDATE schedules SET is_done=? WHERE id=?", (1 if done else 0, schedule_id))


def get_schedules_by_date(day):
    return database.query(
        "SELECT * FROM schedules WHERE date=? ORDER BY start_time, id", (day,)
    )


def get_today_schedules():
    return get_schedules_by_date(_iso(date.today()))


def get_dates_with_schedules(year, month):
    """Set of 'YYYY-MM-DD' strings that have at least one schedule (for calendar dots)."""
    prefix = f"{year:04d}-{month:02d}-%"
    rows = database.query("SELECT DISTINCT date FROM schedules WHERE date LIKE ?", (prefix,))
    return {r["date"] for r in rows}


# ------------------------------------------------------------- progress
def get_today_progress():
    """Home progress bar: today's schedules plus this week's tasks."""
    schedules = get_today_schedules()
    tasks = get_weekly_tasks()
    total = len(schedules) + len(tasks)
    done = sum(1 for s in schedules if s["is_done"]) + sum(1 for t in tasks if t["is_done"])
    return {"done": done, "total": total, "left": total - done}


def get_graph_data():
    monday, _ = _week_range()
    tasks = get_weekly_tasks()
    task_total = len(tasks)
    task_done = sum(1 for t in tasks if t["is_done"])

    per_day = []
    sched_total = 0
    sched_done = 0
    for i in range(7):
        d = monday + timedelta(days=i)
        rows = get_schedules_by_date(_iso(d))
        done = sum(1 for r in rows if r["is_done"])
        per_day.append({"label": d.strftime("%a"), "done": done, "pending": len(rows) - done})
        sched_total += len(rows)
        sched_done += done

    today_rows = get_today_schedules()
    today_done = sum(1 for r in today_rows if r["is_done"])

    return {
        "task_total": task_total,
        "task_done": task_done,
        "task_percent": _percent(task_done, task_total),
        "today_schedule_total": len(today_rows),
        "today_schedule_percent": _percent(today_done, len(today_rows)),
        "week_schedule_total": sched_total,
        "completed": task_done + sched_done,
        "pending": (task_total - task_done) + (sched_total - sched_done),
        "per_day": per_day,
    }


# ----------------------------------------------------------- focus timer
def add_focus_session(minutes):
    database.execute(
        "INSERT INTO focus_sessions (day, minutes) VALUES (?, ?)", (_iso(date.today()), minutes)
    )


def get_focus_sessions_today():
    rows = database.query(
        "SELECT COUNT(*) AS n FROM focus_sessions WHERE day=?", (_iso(date.today()),)
    )
    return rows[0]["n"]

def get_focus_summary():
    """Everything the timer page shows about today: sessions done, goal, minutes."""
    goal = get_timer_settings()["daily_goal"]
    rows = database.query(
        "SELECT COUNT(*) AS n, COALESCE(SUM(minutes), 0) AS total "
        "FROM focus_sessions WHERE day=?",
        (_iso(date.today()),),
    )
    done = rows[0]["n"]
    return {
        "sessions_today": done,
        "daily_goal": goal,
        "minutes_today": rows[0]["total"],
        "goal_reached": done >= goal,
    }



# -------------------------------------------------------- timer settings
# name: (default, minimum, maximum). The limits match the timer page steppers.
TIMER_SETTINGS = {
    "session_minutes": (25, 5, 120),
    "break_minutes": (5, 1, 30),
    "daily_goal": (4, 1, 10),       # sessions per day; the user can add or remove
}


def _keep_in_range(name, value):
    _default, low, high = TIMER_SETTINGS[name]
    return max(low, min(high, value))


def get_timer_settings():
    """Saved session length, break length and daily goal.
    Anything never saved (or damaged) falls back to its default."""
    result = {}
    for name, (default, _low, _high) in TIMER_SETTINGS.items():
        try:
            value = int(database.get_setting(name, default))
        except (TypeError, ValueError):
            value = default
        result[name] = _keep_in_range(name, value)
    return result


def set_timer_setting(name, value):
    """Save one timer setting (it is kept after the app closes).
    name: 'session_minutes', 'break_minutes' or 'daily_goal'.
    Returns the value that was really saved (kept inside the allowed range)."""
    if name not in TIMER_SETTINGS:
        raise ValueError(f"Unknown timer setting: {name}")
    try:
        value = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a whole number")
    value = _keep_in_range(name, value)
    database.set_setting(name, value)
    return value