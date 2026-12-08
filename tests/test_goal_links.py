from uuid import uuid4


def test_goal_task_link_is_visible_from_both_pages(client, draft):
    data = draft()
    task = client.post("/tareas", data=data).location
    form = {"csrf": data["csrf"]}
    goals = [client.post("/objetivos", data=form | dict(
        key=uuid4().hex, title=title, state="En riesgo")).location
        for title in ("Mejorar fiabilidad", "Otro objetivo")]
    payload = form | {"task_id": task.split("/")[-1]}
    assert client.post(goals[0] + "/tareas", data=payload).status_code == 303
    assert client.post(goals[1] + "/tareas", data=payload).status_code == 409
    assert f'href="{task}"' in client.get(goals[0]).text
    assert f'href="{goals[0]}"' in client.get(task).text
