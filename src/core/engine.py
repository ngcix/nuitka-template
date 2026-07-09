"""Core business logic - đây là file bạn muốn bảo vệ nhất."""

import hashlib
import platform
from datetime import datetime


class Engine:
    """Sample engine demonstrating protected logic."""

    def __init__(self) -> None:
        self._start_time = datetime.now()

    def run(self, message: str) -> str:
        info = self._collect_info()
        checksum = self._compute_checksum(message)

        lines = [
            "=" * 50,
            f"  {message}",
            "=" * 50,
            f"  System:    {info['system']}",
            f"  Python:    {info['python']}",
            f"  Time:      {info['time']}",
            f"  Checksum:  {checksum[:16]}...",
            "=" * 50,
        ]
        return "\n".join(lines)

    def _collect_info(self) -> dict[str, str]:
        return {
            "system": f"{platform.system()} {platform.machine()}",
            "python": platform.python_version(),
            "time": self._start_time.strftime("%Y-%m-%d %H:%M:%S"),
        }

    def _compute_checksum(self, data: str) -> str:
        return hashlib.sha256(data.encode()).hexdigest()
