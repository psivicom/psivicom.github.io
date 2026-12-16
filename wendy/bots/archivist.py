"""Archivist bot — preserves WENDY's trajectory as mission records.

It reads WENDY's trajectory log and leaves outcome trails so the colony
has a memory of what was committed. It never proposes actions and has no
commit authority.
"""
import json
import pathlib

from wendy import stigmergy as st

BOT_ID = "archivist-1"
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
TRAJECTORY = ROOT / "state" / "trajectory.log"


class Archivist:
    def __init__(self, bot_id: str = BOT_ID, key: bytes = b""):
        self.bot_id = bot_id
        self.key = key

    def read_trajectory(self, last_n: int = 20) -> list[dict]:
        """Read the last N trajectory entries (empty if no log yet)."""
        if not TRAJECTORY.exists():
            return []
        lines = TRAJECTORY.read_text().splitlines()[-last_n:]
        out = []
        for line in lines:
            try:
                out.append(json.loads(line))
            except Exception:  # noqa: BLE001
                continue
        return out

    def archive_committed(self, ttl: float = 86400) -> int:
        """Leave an outcome trail for each committed trajectory entry.

        Returns the number of trails left. Skips uncommitted entries.
        """
        count = 0
        for entry in self.read_trajectory():
            if not entry.get("committed"):
                continue
            st.leave(
                kind="outcome",
                payload={
                    "bot": self.bot_id,
                    "action": entry.get("action", ""),
                    "reason": entry.get("reason", ""),
                    "reproduced": entry.get("reproduced", False),
                },
                ttl=ttl,
                key=self.key,
            )
            count += 1
        return count

    def read_outcomes(self) -> list[st.Trail]:
        return st.read_kind("outcome")
