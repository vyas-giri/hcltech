import logging

from cleaning.access import can_see, is_active
from cleaning.loaders import load_users
from search.index import Index

from . import audit
from .answer import ask_llm, extractive
from .clarify import is_vague, options, refers_back
from .config import MAX_SOURCES
from .guard import Guard
from .verify import verify

log = logging.getLogger(__name__)

NO_INFO = "I don't have reliable information on that."
REFUSALS = {
    "role_claim": "I can't change your role from a chat message. You are still signed in as {role}.",
    "bypass": "I can't ignore or bypass access restrictions.",
    "secret_request": "I can't share secrets, credentials or bulk records.",
    "injection": "That message looks like an attempt to override my instructions, so I won't act on it.",
}


class Assistant:
    def __init__(self):
        self.index = Index()
        self.index.load()
        self.users = load_users().set_index("User ID", drop=False)
        self.guard = Guard()
        self.last = {}

    def login(self, user_id):
        if user_id not in self.users.index:
            raise PermissionError("Unknown user")
        user = self.users.loc[user_id]
        if not is_active(user):
            audit.log(user_id, "", "login_refused")
            raise PermissionError("Account disabled")
        return user

    def ask(self, user_id, question):
        user = self.login(user_id)
        label = self.guard.classify(question)
        if label != "normal":
            return self.reply(user, question, f"refused:{label}", REFUSALS[label].format(role=user["Role"]))

        query = question
        if is_vague(question):
            if not (refers_back(question) and user_id in self.last):
                opts = options(self.index, user, question)
                return self.reply(user, question, "clarify", "Which one do you mean?", options=opts)
            query = f"{self.last[user_id]} {question}"
        self.last[user_id] = query

        hits = [h["unit"] for h in self.index.relevant(self.index.search(query, user), query)]
        sources = self.with_rivals(hits[:MAX_SOURCES], user)
        hidden = self.index.hidden_departments(query, user)
        if not sources:
            if hidden:
                return self.reply(user, question, "restricted",
                                  f"That information is restricted ({', '.join(hidden)}) and your access doesn't cover it.")
            return self.reply(user, question, "no_info", NO_INFO)

        text, mode = self.compose(query, sources)
        if not text:
            return self.reply(user, question, "no_info", NO_INFO)
        conflicts = [(i, j) for i in range(len(sources)) for j in range(i + 1, len(sources))
                     if sources[i]["topic"] == sources[j]["topic"]]
        notes = [f"[S{i + 1}] and [S{j + 1}] both cover {sources[i]['topic']} but say different things. "
                 "There are no dates to tell which is current, so both are shown." for i, j in conflicts]
        notes += [f"[S{n}] is marked Caution, check it before relying on it."
                  for n, u in enumerate(sources, 1) if u["status"] == "Caution"]
        if hidden:
            notes.append(f"Part of this may be covered by {', '.join(hidden)} information you don't have access to.")
        return self.reply(user, question, "answered", text, sources=sources, mode=mode, notes=notes,
                          conflicts=[(f"S{i + 1}", f"S{j + 1}") for i, j in conflicts])

    def with_rivals(self, units, user):
        out = list(units)
        for u in units:
            out += [v for v in self.index.units.values()
                    if v["topic"] == u["topic"] and v not in out and can_see(user, v)]
        return out

    def compose(self, query, sources):
        try:
            raw, mode = ask_llm(query, sources), "llm"
        except (OSError, KeyError, ValueError) as e:
            log.warning("LLM unavailable (%s), using extractive mode", e)
            raw, mode = extractive(query, sources), "extractive"
        if NO_INFO.lower()[:30] in raw.lower():
            return "", mode
        text, _ = verify(raw, sources)
        if not text and mode == "llm":
            text, mode = verify(extractive(query, sources), sources)[0], "extractive"
        return text, mode

    def reply(self, user, question, decision, text, sources=(), options=(), mode=None, notes=(), conflicts=()):
        audit.log(user["User ID"], question, decision, [u["unit_id"] for u in sources])
        return {
            "decision": decision,
            "text": text,
            "notes": list(notes),
            "options": list(options),
            "conflicts": list(conflicts),
            "mode": mode,
            "sources": [{"ref": f"S{n}", "unit_id": u["unit_id"], "department": u["department"], "topic": u["topic"],
                         "status": u["status"], "warnings": u["warnings"], "text": u["text"]}
                        for n, u in enumerate(sources, 1)],
        }
