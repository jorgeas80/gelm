from .tasks import PRIORITIES


def focus_rows(db, day):
    return db.execute("""
        SELECT t.id, t.title, t.priority, t.due, i.id AS item_id, i.title AS item_title, i.planned
        FROM tasks t LEFT JOIN items i
          ON i.task_id=t.id AND i.finished_day IS NULL AND i.planned<=?
        WHERE t.finished_day IS NULL AND (t.due<=? OR i.id IS NOT NULL)
        ORDER BY t.due, t.created_at, t.id, i.position
    """, (day, day))


def project_focus(rows, today):
    groups = {priority: {} for priority in PRIORITIES}
    for row in rows:
        cards = groups[row["priority"]]
        if row["id"] not in cards:
            reasons = []
            if row["due"] <= today:
                label = "Vence hoy" if row["due"] == today else "Compromiso vencido"
                reasons.append((label, row["due"], None, None))
            cards[row["id"]] = dict(id=row["id"], title=row["title"], due=row["due"], reasons=reasons)
        if row["item_id"]:
            label = "Previsto hoy" if row["planned"] == today else "Previsión superada"
            cards[row["id"]]["reasons"].append((label, row["planned"], row["item_id"], row["item_title"]))
    return {p: list(cards.values()) for p, cards in groups.items() if cards}
