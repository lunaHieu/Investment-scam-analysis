"""TEST_ONLY. Replay synthetic events from 08-routing-tests.md, no product imports."""
from dataclasses import dataclass, field
from pathlib import Path
import re


@dataclass
class Session:
    target: str = "A"
    config: str = "on"
    version: int = 0
    revision: int = 0
    turns: int = 0
    level: str = ""
    advice: str = ""
    pending: str = ""
    route: str = ""
    gates: str = ""
    asked: set = field(default_factory=set)
    receipts: dict = field(default_factory=dict)
    trace: list = field(default_factory=list)
    other: dict = field(default_factory=dict)

    def snapshot(self):
        return (self.target, self.version, self.revision, self.turns, self.level,
                self.advice, self.pending, self.route, self.gates,
                self.asked.copy(), self.receipts.copy(), self.other.copy(), self.config)

    def record(self, event):
        self.trace.append((event, self.snapshot()))

    def show(self, name):
        key = self.target, name
        assert not self.pending and key not in self.asked and self.turns < 3
        self.pending = name
        self.asked.add(key)
        self.turns += 1
        self.record("DISPLAY")

    def evaluate(self, data):
        if data.startswith(("off", "missing", "feature")):
            assert self.version == 0
            self.config, data = re.fullmatch(r"(off|missing|feature)(.+)", data).groups()
        if data.startswith("B"):
            assert not self.pending
            self.other[self.target] = self.snapshot()
            self.target, self.version, self.advice, data = "B", 0, "", data[1:]
        if self.pending:
            self.record("INVALIDATE")
            self.pending = ""
        self.version += 1
        old = self.advice
        self.advice = {"p": "+", "r": "*"}.get(data[-1], "")
        self.route, self.gates, self.level = "rb", "????", ""
        self.record("RB")
        if old:
            self.record("REMOVE" if not self.advice else
                        "KEEP" if self.advice == old else "REPLACE")
        p = "Y" if self.advice else "N"
        self.record("P_" + p)
        score = int(data.rstrip("lpxr"))
        self.level = "L" if score < 20 else "M" if score < 80 else "H"
        if self.level == "H":
            return "high", "-" + p + "-?"
        low = self.level == "L"
        if low and data.endswith("l") and not self.advice:
            return "low-", "-NY-"
        if self.config == "off" and self.level == "M":
            self.record("NOT_RUN/DISABLED_BY_CONFIG")
            return "direct", "-" + p + "-?"
        if self.config != "on":
            self.record("UNAVAILABLE/" + self.config)
            return "unavailable", "?" + p + ("N" if low else "-") + "N"
        if data.endswith("x"):
            self.show("input")
            return "input", "N" + p + "-?"
        return "ml", "Y" + p + ("N" if low else "-") + "?"

    def step(self, event):
        if event == "denied":
            return self.record("ACCESS_DENIED")
        if event in ("unknown", "replay", "clash", "race"):
            # Two distinct writers read the same revision before the first answer.
            key = {"race": "other", "replay": "actor", "clash": "actor"}.get(event, self.pending)
            value = "yes" if event == "clash" else "unknown"
            if key in self.receipts:
                previous, _ = self.receipts[key]
                return self.record("REPLAY" if previous == value else "KEY_CONFLICT")
            if event == "race":
                expected = self.receipts["actor"][1]
                if expected != self.revision:
                    return self.record("REVISION_CONFLICT")
            assert self.pending
            self.receipts[key] = (value, self.revision)
        if event == "retry" and self.pending:
            return self.record("DISPLAY_REPLAY")
        if self.route in ("stop", "pending", "hold", "halt", "final", "done", "low-", "out"):
            if not event.startswith("reopen"):
                return self.record("CLOSED")
            assert self.turns == 3
            self.record("REOPEN")
            event = event.removeprefix("reopen")
        if event.startswith("late") and self.version != 1:
            return self.record("STALE_" + event[4:])
        self.revision += 1
        if re.fullmatch(r"(?:off|feature|missing|B)?\d+[lpxr]?", event):
            self.route, self.gates = self.evaluate(event)
        elif event in ("lost", "outside"):
            self.version = 1
            self.route, self.gates = ("broken", "-??-") if event == "lost" else ("out", "----")
        elif self.route == "ml":
            if event in ("timeout", "invalid"):
                self.route, self.gates = "error", self.gates[:3] + "N"
            else:
                assert event in ("fM", "fL", "fH")
                self.record("FUSION")
                self.route = "dispute" if event == "fL" and self.level == "M" else "review"
        elif event in ("unknown", "skip"):
            assert self.pending
            self.pending = ""
            self.route = "stop" if self.turns == 3 or event == "skip" else "wait"
            self.gates = self.gates[:3] + "N"
        else:
            if self.route == "query" and event == "conflict":
                self.pending = ""
                self.route = "wait"
            assert self.route in ("review", "dispute", "high", "wait", "direct")
            self.record("AGENT")
            d = "N"
            if event == "ok":
                if self.route in ("dispute", "direct"):
                    self.route = "pending" if self.route == "direct" else "hold"
                    self.record("POLICY_PENDING")
                else:
                    d = "Y"
                    self.route = "final" if self.level == "H" else "done"
            elif event.startswith("?"):
                self.show(event[1:])
                self.route = "clarify" if self.route == "direct" else ("query" if self.level == "H" else "ask")
            elif event == "queue":
                self.pending = "fee"
                self.route = "queued"
            elif event in ("conflict", "demo", "need"):
                if event == "need":
                    assert self.turns == 3
                self.route = "stop" if self.level == "H" else "halt"
            else:
                assert event in ("label", "agentError", "knError")
                self.route = "fail"
            self.gates = self.gates[:3] + d
        self.record(event)

# Expected gate vectors are independent of the transitions above.
GATES = {
    "direct": "-N-?", "pending": "-N-N", "clarify": "-N-N", "unavailable": "?N-N",
    "low-": "-NY-", "broken": "-??-", "out": "----", "input": "NN-?",
    "ml": "YN-?", "review": "YN-?", "dispute": "YN-?", "high": "-N-?",
    "ask": "YN-N", "queued": "YN-N", "hold": "YN-N", "halt": "YN-N",
    "error": "YN-N", "query": "-N-N", "stop": "-N-N", "wait": "-N-N",
    "fail": "-N-N", "done": "YN-Y", "final": "-N-Y",
}
REJECT = {"retry": "DISPLAY_REPLAY", "replay": "REPLAY", "race": "REVISION_CONFLICT",
          "clash": "KEY_CONFLICT", "closed": "CLOSED", "denied": "ACCESS_DENIED",
          "lateML": "STALE_ML", "lateKN": "STALE_KN", "lateQ": "STALE_Q"}


def verify(case, events, expected):
    session = Session()
    for event, want in zip(events, expected, strict=True):
        before = session.snapshot()
        offset = len(session.trace)
        session.step(event)
        emitted = [e for e, _ in session.trace[offset:]]
        if re.fullmatch(r"(?:reopen|off|feature|missing|B)?\d+[lpxr]?", event):
            assert emitted.index("RB") < emitted.index("P_Y" if session.advice else "P_N")
        if event in ("ok", "conflict", "demo", "label", "agentError", "knError", "need", "queue") or event.startswith("?"):
            assert "AGENT" in emitted
        if want.startswith("direct"):
            assert "NOT_RUN/DISABLED_BY_CONFIG" in emitted
        if want.startswith("unavailable"):
            assert "UNAVAILABLE/" + session.config in emitted and "DISPLAY" not in emitted
        if want.startswith(("hold", "pending")):
            assert "POLICY_PENDING" in emitted
        if want == "=":
            assert before == session.snapshot() and session.trace[-1][0] == REJECT[event], event
            continue
        actual = (f"{session.route}{session.advice}{session.level}"
                  f"{session.version}/{session.turns}")
        assert actual == want, (event, actual, want)
        gates = GATES[session.route]
        if session.advice:
            gates = gates[0] + "Y" + gates[2:]
        if session.level == "L" and session.route != "low-":
            gates = gates[:2] + "N" + gates[3]
        assert session.gates == gates, (event, session.gates, gates)
        assert session.trace[-1][1] == session.snapshot()
    log = [item[0] for item in session.trace]
    assert log.count("DISPLAY") == session.turns <= 3
    assert log.count("FUSION") == sum(e in ("fM", "fL", "fH") for e in events)
    if session.config != "on":
        assert "FUSION" not in log and "ml" not in [state[7] for _, state in session.trace]
        assert log.count("NOT_RUN/DISABLED_BY_CONFIG") == sum(x.startswith("direct") for x in expected)
    if case.startswith("G12"):
        assert "INVALIDATE" in log
        assert session.pending == ("recipient" if case != "G12c" else "")
    if case == "G06":
        assert log.index("?fee") < log.index("19l") and log.count("RB") == 2
    if case == "G19":
        assert session.other["A"][7] == "wait" and session.target == "B"
    if case == "G20":
        assert [e for e in log if e in ("KEEP", "REPLACE", "REMOVE")] == [
            "KEEP", "REPLACE", "REMOVE"]
    return len(events)


def run():
    if not __debug__:
        raise RuntimeError("Run without -O")
    lines = Path(__file__).with_name("08-routing-tests.md").read_text("utf8")
    rows = re.findall(r"^\| (G\d\d[a-z]?) \| ([^|]+) \| ([^|]+) \| [^|]+ \|$", lines, re.M)
    ids = [row[0] for row in rows]
    base = {f"G{i:02}" for i in range(1, 23)}
    variants = set("G02b G03b G04b G04c G04d G06b G08b G08c G08d G13b G09b G09c G12b G12c G18b G18c".split())
    assert len(set(ids)) == len(ids) and set(ids) == base | variants
    count = 0
    for case, inputs, expected in rows:
        count += verify(case, inputs.split(), expected.split())
        print(case, "PASS")
    print(len(rows), "scripts,", count, "checkpoints, TEST_ONLY")


if __name__ == "__main__":
    run()
