from datetime import date, timedelta

from .tasks import PRIORITIES, WORK_STATES

GROUPINGS = {"prioridad": "Prioridad", "vencimiento": "Vencimiento", "estado": "Estado"}


def focus_rows(db, day):
    # Each source contributes one row per reason. Joining items to reminders
    # directly would multiply both when a task has several of each.
    return db.execute("""
        WITH RECURSIVE
        active_links(prerequisite, dependent) AS (
            SELECT d.prerequisite, d.dependent FROM task_dependencies d
            JOIN tasks p ON p.id=d.prerequisite JOIN tasks q ON q.id=d.dependent
            WHERE d.withdrawn_day IS NULL AND p.finished_day IS NULL AND q.finished_day IS NULL
        ),
        impact(prerequisite, dependent) AS (
            SELECT prerequisite, dependent FROM active_links
            UNION
            SELECT impact.prerequisite, a.dependent FROM impact JOIN active_links a
              ON a.prerequisite=impact.dependent
        ),
        dated_requirements(task_id, title, day, created_day, kind) AS (
            SELECT link.task_id, e.title, e.day, link.created_day, 'event'
            FROM event_tasks link JOIN events e ON e.id=link.event_id
            UNION ALL
            SELECT link.task_id, m.title, m.day, link.created_day, 'milestone'
            FROM milestone_tasks link JOIN milestones m ON m.id=link.milestone_id
        ),
        signals(task_id, kind, day, item_id, text, item_title, position) AS (
            SELECT id, 'commitment', due, NULL, NULL, NULL, 0 FROM tasks WHERE due<=:day AND finished_day IS NULL
            UNION ALL
            SELECT task_id, 'item', planned, id, title, NULL, position FROM items
              WHERE planned<=:day AND finished_day IS NULL AND withdrawn_day IS NULL
            UNION ALL
            SELECT task_id, 'reminder', day, item_id, text, item_title, 0 FROM reminder_status
              WHERE day<=:day AND attended_day IS NULL AND target_finished IS NULL
            UNION ALL
            SELECT impact.prerequisite, 'blocking', :day, NULL, q.title, NULL, 0
            FROM impact JOIN tasks q ON q.id=impact.dependent
            UNION ALL
            SELECT t.id, e.kind || CASE WHEN t.due=e.day THEN '_same'
                              WHEN t.due>e.day THEN '_late'
                              WHEN t.due=date(:day, '+1 day') THEN '_tomorrow'
                              ELSE '_upcoming' END, :day, NULL,
                   e.title || ' · ' || e.day, NULL, 0
            FROM dated_requirements e JOIN tasks t ON t.id=e.task_id
            WHERE e.day>=:day AND e.created_day<=:day
              AND (t.due>=e.day OR t.due<=:day OR t.due=date(:day, '+1 day'))
        )
        SELECT t.id, t.title, t.priority, t.due, t.state, s.kind, s.day, s.item_id, s.text, s.item_title
        FROM signals s JOIN tasks t ON t.id=s.task_id WHERE t.finished_day IS NULL
        ORDER BY t.due, t.created_at, t.id, s.kind, s.position, s.day, s.text
    """, {"day": day})


def project_focus(rows, today, grouping="prioridad"):
    labels = {
        "blocking": ("Bloquea", "Bloquea"),
        "commitment": ("Vence hoy", "Compromiso vencido"),
        "item": ("Previsto hoy", "Previsión superada"),
        "reminder": ("Recordatorio para hoy", "Recordatorio pendiente"),
    }
    event_labels = {
        "event_same": "Vence el mismo día que el evento",
        "event_late": "Vence después del evento",
        "event_tomorrow": "Vence mañana y el evento depende de esta tarea",
        "event_upcoming": "El evento depende de esta tarea",
    }
    event_labels.update({kind.replace("event_", "milestone_"): label.replace("evento", "hito")
                         for kind, label in event_labels.items()})
    groups = {priority: {} for priority in PRIORITIES}
    for row in rows:
        cards = groups[row["priority"]]
        if row["id"] not in cards:
            cards[row["id"]] = dict(id=row["id"], title=row["title"], due=row["due"], state=row["state"],
                                    priority=row["priority"], reasons=[], events=[])
        if row["kind"] in event_labels:
            cards[row["id"]]["events"].append((event_labels[row["kind"]], row["text"]))
            continue
        due, overdue = labels[row["kind"]]
        text = row["text"]
        if row["item_title"]:
            text = f"{text} ({row['item_title']})"
        cards[row["id"]]["reasons"].append((due if row["day"] == today else overdue,
                                            row["day"], row["item_id"], text))
    if grouping == "prioridad":
        return {p: list(cards.values()) for p, cards in groups.items() if cards}

    cards = [card for group in groups.values() for card in group.values()]
    if grouping == "estado":
        return {state: [card for card in cards if card["state"] == state] for state in WORK_STATES}
    day = date.fromisoformat(today)
    sunday = (day + timedelta(days=min(6 - day.weekday(), (date.max - day).days))).isoformat()
    panels = {label: [] for label in ("Vencidas", "Vencen hoy", "Resto de esta semana", "Más adelante")}
    # The input is already in priority order, so a stable sort preserves the tie-break.
    for card in sorted(cards, key=lambda card: card["due"]):
        due = card["due"]
        if due < today:
            label = "Vencidas"
        elif due == today:
            label = "Vencen hoy"
        elif due <= sunday:
            label = "Resto de esta semana"
        else:
            label = "Más adelante"
        panels[label].append(card)
    return panels
