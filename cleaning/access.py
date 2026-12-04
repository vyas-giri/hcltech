import pandas as pd

from .config import SENSITIVITY


def is_active(user):
    return user["Account Status"] == "Active" and not pd.isna(user["Access Scope"])


def is_admin(user):
    return user["Access Scope"] == "Cross-department"


def own_max(user):
    return 1 if user["Access Scope"].endswith("- limited") else 2


def can_see(user, unit):
    if not is_active(user):
        return False
    rank = SENSITIVITY.index(unit["sensitivity"])
    if is_admin(user) or rank == 0:
        return True
    return unit["department"] == user["Primary Department"] and rank <= own_max(user)


def chroma_filter(user):
    if is_admin(user):
        return None
    own = {"$and": [{"department": user["Primary Department"]}, {"sensitivity_rank": {"$lte": own_max(user)}}]}
    return {"$or": [{"sensitivity_rank": 0}, own]}


def apply_access(units, users):
    rows = []
    for _, u in users.iterrows():
        visible = [x["unit_id"] for x in units if can_see(u, x)]
        rows.append({"user_id": u["User ID"], "name": u["Display Name"], "count": len(visible), "unit_ids": ", ".join(visible)})
    for x in units:
        x["allowed_users"] = [u["User ID"] for _, u in users.iterrows() if can_see(u, x)]
    return rows
