from datetime import datetime


def local_now():
    return datetime.now().astimezone()
