"""Fetches a small public JSON config and decides whether a newer release
exists. No download/install logic lives here — this module only answers
"is there something newer, and if so, where does the user get it."
"""
from __future__ import annotations
import time
from dataclasses import dataclass

from core.app_info import APP_VERSION, APP_VERSION_CODE

_REQUEST_TIMEOUT = 5.0


@dataclass(frozen=True)
class ReleaseMetadata:
    latest_version_code: int
    latest_version_name: str
    drive_url: str
    force_update: bool
    release_notes: str
    help_url: str = ""  # optional contact page for users who get stuck


class VersionChecker:
    """Stateless aside from `config_url`. `fetch_metadata` never raises
    for network/parsing failures other than what httpx/json already raise
    — the caller (UpdateController) treats any exception as "no update
    this time", matching domain.content_sync's silent-failure convention.
    """

    def __init__(self, config_url: str) -> None:
        self._config_url = config_url

    @staticmethod
    def get_local_version() -> str:
        return APP_VERSION

    @staticmethod
    def get_local_version_code() -> int:
        return APP_VERSION_CODE

    async def fetch_metadata(self) -> ReleaseMetadata:
        import httpx  # lazy: startup imports this module via forced_update

        # follow_redirects: httpx doesn't follow redirects by default, so an
        # http->https or www redirect on the server would otherwise turn into
        # an empty body / JSONDecodeError further down.
        #
        # cache-busting: a CDN or proxy in front of the server can serve the
        # pre-edit JSON (e.g. before flipping force_update) for a while, so
        # the query string forces a fresh copy.
        cache_bust_url = f"{self._config_url}?_={int(time.time())}"
        async with httpx.AsyncClient(follow_redirects=True) as client:
            resp = await client.get(
                cache_bust_url,
                timeout=_REQUEST_TIMEOUT,
                headers={"Cache-Control": "no-cache"},
            )
            resp.raise_for_status()
            data = resp.json()
        return ReleaseMetadata(
            latest_version_code=int(data["latest_version_code"]),
            latest_version_name=str(data["latest_version_name"]),
            drive_url=str(data["drive_url"]),
            force_update=bool(data.get("force_update", False)),
            release_notes=str(data.get("release_notes", "")),
            help_url=str(data.get("help_url", "")),
        )

    @staticmethod
    def _parse_semver(version: str) -> tuple[int, int, int]:
        parts = version.strip().split(".")[:3]
        nums = [int(p) if p.isdigit() else 0 for p in parts]
        nums += [0] * (3 - len(nums))
        return nums[0], nums[1], nums[2]

    def is_update_available(self, local_version: str, metadata: ReleaseMetadata) -> bool:
        local = self._parse_semver(local_version)
        remote = self._parse_semver(metadata.latest_version_name)
        if remote > local:
            return True
        if remote < local:
            return False
        # Same version string — fall back to the versionCode tie-break.
        return metadata.latest_version_code > self.get_local_version_code()
