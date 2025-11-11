from dataclasses import dataclass
from typing import Optional
import httpx
from urllib.parse import quote



@dataclass(frozen=True)
class VideoMeta:
    """Models the JSON response from FrameX."""
    name: str
    width: int
    height: int
    frames: int
    frame_rate_num: int
    frame_rate_den: int
    url: str
    first_frame_url: str
    last_frame_url: str

    @property
    def fps(self) -> float:
        """Compute floating-point frame rate."""
        return self.frame_rate_num / self.frame_rate_den


class FrameXClient:
    def __init__(self, base_url: str, timeout: float = 30.0):
        self.base_url = base_url.rstrip("/")
        self._client: Optional[httpx.AsyncClient] = None
        self._timeout = timeout

    async def _client_async(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=httpx.Timeout(self._timeout))
        return self._client

    async def get_video(self, video_name: str) -> VideoMeta:
        c = await self._client_async()
        name_enc = quote(video_name, safe="") # percent-encoding
        r = await c.get(f"{self.base_url}/video/{name_enc}/")
        r.raise_for_status()
        d = r.json()

        num, den = (d["frame_rate"] + [1, 1])[:2]  # safety fallback
        return VideoMeta(
            name=d["name"],
            width=int(d["width"]),
            height=int(d["height"]),
            frames=int(d["frames"]),
            frame_rate_num=int(num),
            frame_rate_den=int(den),
            url=d["url"],
            first_frame_url=d["first_frame"],
            last_frame_url=d["last_frame"],
        )

    async def get_frame_bytes(self, video_name: str, frame_index: int) -> bytes:
        c = await self._client_async()
        name_enc = quote(video_name, safe="") # percent-encoding
        r = await c.get(f"{self.base_url}/video/{name_enc}/frame/{frame_index}/")
        r.raise_for_status()
        return r.content
