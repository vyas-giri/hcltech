import sys

from cleaning.access import can_see
from cleaning.loaders import load_users
from search.index import Index


def check_access(index, users):
    for _, u in users.iterrows():
        want = {i for i, x in index.units.items() if can_see(u, x)}
        got = index.visible_ids(u)
        print(f"{u['Display Name']:12} {len(got):3} units  {'ok' if got == want else 'MISMATCH'}")


def show(index, user, query):
    print(f"\n{user['Display Name']}: {query}")
    for h in index.search(query, user):
        u = h["unit"]
        print(f"  {u['unit_id']} {h['similarity']:.3f} {h['score']:.3f} [{u['department']}/{u['sensitivity']}] {u['text'][:70]}")


def main():
    index = Index()
    index.load()
    users = load_users().set_index("User ID", drop=False)
    if len(sys.argv) == 3:
        show(index, users.loc[sys.argv[1]], sys.argv[2])
        return
    check_access(index, users)
    show(index, users.loc["USR-001"], "How early must I request annual leave?")
    show(index, users.loc["USR-004"], "When are emergency changes reviewed?")
    show(index, users.loc["USR-005"], "INR 500,000")
    show(index, users.loc["USR-005"], "Document_05")
    show(index, users.loc["USR-001"], "What is the parental leave policy?")


if __name__ == "__main__":
    main()
