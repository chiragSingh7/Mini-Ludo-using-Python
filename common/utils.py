# common/utils.py
import datetime

def log(*args):
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] [LOG]", *args)
