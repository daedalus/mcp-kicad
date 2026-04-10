import os
from dataclasses import dataclass
from typing import Any

import kipy
from kipy.board import Board


@dataclass
class KiCadConnection:
    client: kipy.KiCad | None = None
    socket_path: str | None = None
    kicad_token: str | None = None
    timeout_ms: int = 2000

    def connect(
        self,
        socket_path: str | None = None,
        kicad_token: str | None = None,
        timeout_ms: int = 2000,
    ) -> bool:
        self.socket_path = socket_path or os.environ.get("KICAD_API_SOCKET")
        self.kicad_token = kicad_token or os.environ.get("KICAD_API_TOKEN")
        self.timeout_ms = timeout_ms

        if not self.socket_path and not self.kicad_token:
            self.socket_path = kipy.KiCad.get_default_socket_path()

        try:
            self.client = kipy.KiCad(
                socket_path=self.socket_path,
                kicad_token=self.kicad_token,
                timeout_ms=self.timeout_ms,
            )
            return True
        except Exception:
            self.client = None
            return False

    def is_connected(self) -> bool:
        return self.client is not None

    def get_version(self) -> str:
        if not self.client:
            raise RuntimeError("Not connected to KiCad")
        return self.client.get_version().string

    def check_version(self) -> bool:
        if not self.client:
            return False
        return self.client.check_version()

    def get_board(self) -> Board | None:
        if not self.client:
            return None
        try:
            return self.client.get_board()
        except Exception:
            return None


_CONNECTION: KiCadConnection = KiCadConnection()


def get_connection() -> KiCadConnection:
    return _CONNECTION


def connect_kicad(
    socket_path: str | None = None,
    kicad_token: str | None = None,
    timeout_ms: int = 2000,
) -> dict[str, Any]:
    conn = get_connection()
    success = conn.connect(socket_path, kicad_token, timeout_ms)
    if success:
        return {
            "connected": True,
            "version": conn.get_version(),
            "version_match": conn.check_version(),
        }
    return {
        "connected": False,
        "error": "Failed to connect to KiCad. Ensure KiCad is running with API server enabled.",
    }


def check_connection() -> dict[str, Any]:
    conn = get_connection()
    if conn.is_connected():
        return {
            "connected": True,
            "version": conn.get_version(),
            "version_match": conn.check_version(),
        }
    return {"connected": False}
