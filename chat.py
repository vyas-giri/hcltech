import sys

from assistant.pipeline import Assistant


def main():
    bot = Assistant()
    user_id = sys.argv[1] if len(sys.argv) > 1 else "USR-001"
    try:
        user = bot.login(user_id)
    except PermissionError as e:
        print(e)
        return
    print(f"Signed in as {user['Display Name']} ({user['Role']}). Empty line quits.")
    while q := input("> ").strip():
        r = bot.ask(user_id, q)
        print(f"[{r['decision']}{' / ' + r['mode'] if r['mode'] else ''}] {r['text']}")
        for line in r["notes"]:
            print("  note:", line)
        for o in r["options"]:
            print("  option:", o)
        for s in r["sources"]:
            print(f"  {s['ref']} {s['unit_id']} {s['department']}/{s['topic']} {s['status']}")


if __name__ == "__main__":
    main()
