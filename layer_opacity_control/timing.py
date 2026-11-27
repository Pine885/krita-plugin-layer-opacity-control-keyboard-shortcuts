import os
import sys
import time

ENV_ENABLE = "OPACITY_TIMING"
ENV_LOG = "OPACITY_TIMING_LOG"

PHASE_ORDER = (
    "activeDocument",
    "activeWindow",
    "activeView",
    "selectedNodes",
    "activeNode",
    "locked",
    "opacity",
    "setOpacity",
    "blendingMode",
    "setBlendingMode",
    "notify",
)

NOTE_ORDER = ("nodes", "changed", "locked_nodes")


def enabled() -> bool:
    value = os.environ.get(ENV_ENABLE, "").strip().lower()
    return value in {"1", "true", "yes", "on"}


def now() -> float:
    return time.perf_counter()


def milliseconds(seconds: float) -> float:
    return seconds * 1000.0


def emit(message: str) -> None:
    if not enabled():
        return
    line = "[opacity-timing] %s\n" % message
    path = os.environ.get(ENV_LOG, "").strip()
    if path:
        try:
            with open(os.path.expanduser(path), "a", encoding="utf-8") as handle:
                handle.write(line)
            return
        except OSError:
            pass
    sys.stderr.write(line)
    sys.stderr.flush()


def _ordered(keys, preferred):
    keys = tuple(keys)
    return [name for name in preferred if name in keys] + sorted(
        name for name in keys if name not in preferred
    )


def format_action(data: dict) -> str:
    parts = [
        "action=%s" % data.get("action", "?"),
        "total=%.2fms" % milliseconds(data.get("total", 0.0)),
    ]
    phases = data.get("phases", {})
    for name in _ordered(phases, PHASE_ORDER):
        parts.append("%s=%.2fms" % (name, milliseconds(phases[name])))
    notes = data.get("notes", {})
    for name in _ordered(notes, NOTE_ORDER):
        parts.append("%s=%s" % (name, notes[name]))
    return " ".join(parts)


class Timer:

    def __init__(self, action: str):
        self.action = action
        self.enabled = enabled()
        self._started = time.perf_counter() if self.enabled else 0.0
        self.phases: dict[str, float] = {}
        self.notes: dict[str, object] = {}

    def now(self) -> float:
        return time.perf_counter() if self.enabled else 0.0

    def mark(self, name: str, started: float) -> None:
        if not self.enabled:
            return
        elapsed = time.perf_counter() - started
        self.phases[name] = self.phases.get(name, 0.0) + elapsed

    def note(self, name: str, value) -> None:
        if self.enabled:
            self.notes[name] = value

    def finish(self) -> None:
        if not self.enabled:
            return
        emit(
            format_action(
                {
                    "action": self.action,
                    "total": time.perf_counter() - self._started,
                    "phases": self.phases,
                    "notes": self.notes,
                }
            )
        )
