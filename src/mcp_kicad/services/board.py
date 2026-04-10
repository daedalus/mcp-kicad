from typing import Any

from kipy.common_types import Text as KiCadText
from kipy.geometry import Vector2

from ..adapters.kicad import KiCadConnection, get_connection


def _require_connection(conn: KiCadConnection) -> None:
    if not conn.is_connected():
        raise RuntimeError("Not connected to KiCad. Call connect_kicad() first.")


def get_board_info() -> dict[str, Any]:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    return {
        "title": board.title or "",
        "date": board.date or "",
        "company": board.company or "",
        "comment1": board.comment1 or "",
        "comment2": board.comment2 or "",
        "comment3": board.comment3 or "",
        "comment4": board.comment4 or "",
        "revision": board.revision or "",
    }


def get_layers() -> list[dict[str, Any]]:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    layers = []
    for layer in board.layers:
        layers.append(
            {
                "id": layer.id,
                "name": layer.name,
                "type": str(layer.type) if layer.type else "",
                "visible": layer.visible,
                "enabled": layer.enabled,
            }
        )
    return layers


def get_board_design_settings() -> dict[str, Any]:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    settings = board.design_settings
    return {
        "track_width": settings.track_width,
        "track_clearance": settings.track_clearance,
        "via_diameter": settings.via_diameter,
        "via_drill": settings.via_drill,
        "min_track_width": settings.min_track_width,
        "diff_pair_width": settings.diff_pair_width,
        "diff_pair_gap": settings.diff_pair_gap,
    }


def list_footprints() -> list[dict[str, Any]]:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    footprints = []
    for fp in board.footprints:
        footprints.append(
            {
                "reference": fp.reference,
                "value": fp.value,
                "footprint": fp.footprint,
                "position": {"x": fp.position.x, "y": fp.position.y},
                "rotation": fp.rotation,
                "layer": str(fp.layer) if fp.layer else "",
                "enabled": fp.enabled,
                "visible": fp.visible,
            }
        )
    return footprints


def get_footprint(reference: str) -> dict[str, Any] | None:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    for fp in board.footprints:
        if fp.reference == reference:
            pads = []
            for pad in fp.pads:
                pads.append(
                    {
                        "number": pad.number,
                        "name": pad.name,
                        "net": pad.net.name if pad.net else "",
                        "position": {"x": pad.position.x, "y": pad.position.y},
                        "size": {"x": pad.size.x, "y": pad.size.y},
                        "shape": str(pad.shape),
                        "type": str(pad.type),
                    }
                )
            return {
                "reference": fp.reference,
                "value": fp.value,
                "footprint": fp.footprint,
                "position": {"x": fp.position.x, "y": fp.position.y},
                "rotation": fp.rotation,
                "layer": str(fp.layer) if fp.layer else "",
                "enabled": fp.enabled,
                "visible": fp.visible,
                "pads": pads,
            }
    return None


def search_footprints(query: str) -> list[dict[str, Any]]:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    query_lower = query.lower()
    results = []
    for fp in board.footprints:
        if (
            query_lower in fp.reference.lower()
            or query_lower in fp.value.lower()
            or query_lower in fp.footprint.lower()
        ):
            results.append(
                {
                    "reference": fp.reference,
                    "value": fp.value,
                    "footprint": fp.footprint,
                    "position": {"x": fp.position.x, "y": fp.position.y},
                }
            )
    return results


def list_nets() -> list[dict[str, Any]]:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    nets = []
    for net in board.nets:
        nets.append(
            {
                "name": net.name,
                "code": net.code,
                "netclass": net.netclass.name if net.netclass else "",
            }
        )
    return nets


def get_net(name: str) -> dict[str, Any] | None:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    for net in board.nets:
        if net.name == name:
            connected_pads = []
            for item in net.items:
                if hasattr(item, "pad"):
                    connected_pads.append(
                        {
                            "footprint": item.pad.parent.reference
                            if item.pad.parent
                            else "",
                            "pad": item.pad.number,
                        }
                    )

            return {
                "name": net.name,
                "code": net.code,
                "netclass": net.netclass.name if net.netclass else "",
                "connected_pads": connected_pads,
                "item_count": len(net.items),
            }
    return None


def list_netclasses() -> list[dict[str, Any]]:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    netclasses = []
    for nc in board.netclasses:
        netclasses.append(
            {
                "name": nc.name,
                "clearance": nc.clearance,
                "track_width": nc.track_width,
                "via_diameter": nc.via_diameter,
                "via_drill": nc.via_drill,
                "diff_pair_width": nc.diff_pair_width,
                "diff_pair_gap": nc.diff_pair_gap,
            }
        )
    return netclasses


def list_zones() -> list[dict[str, Any]]:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    zones = []
    for zone in board.zones:
        zones.append(
            {
                "name": zone.name,
                "net": zone.net.name if zone.net else "",
                "layer": str(zone.layer) if zone.layer else "",
                "fill_mode": str(zone.fill_mode),
                "priority": zone.priority,
            }
        )
    return zones


def list_tracks() -> list[dict[str, Any]]:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    tracks = []
    for track in board.tracks:
        tracks.append(
            {
                "type": str(type(track).__name__),
                "start": {"x": track.start.x, "y": track.start.y},
                "end": {"x": track.end.x, "y": track.end.y},
                "layer": str(track.layer) if track.layer else "",
                "net": track.net.name if track.net else "",
                "width": track.width,
            }
        )
    return tracks


def list_vias() -> list[dict[str, Any]]:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    vias = []
    for via in board.vias:
        vias.append(
            {
                "position": {"x": via.position.x, "y": via.position.y},
                "diameter": via.diameter,
                "drill": via.drill,
                "net": via.net.name if via.net else "",
                "layer_start": str(via.layer_start) if via.layer_start else "",
                "layer_end": str(via.layer_end) if via.layer_end else "",
            }
        )
    return vias


def list_pads() -> list[dict[str, Any]]:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    pads = []
    for fp in board.footprints:
        for pad in fp.pads:
            pads.append(
                {
                    "footprint": fp.reference,
                    "number": pad.number,
                    "name": pad.name,
                    "net": pad.net.name if pad.net else "",
                    "position": {"x": pad.position.x, "y": pad.position.y},
                    "size": {"x": pad.size.x, "y": pad.size.y},
                    "shape": str(pad.shape),
                    "type": str(pad.type),
                }
            )
    return pads


def list_texts() -> list[dict[str, Any]]:
    conn = get_connection()
    _require_connection(conn)

    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")

    texts = []
    for text in board.texts:
        texts.append(
            {
                "text": text.text,
                "type": str(type(text).__name__),
                "layer": str(text.layer) if text.layer else "",
                "position": {"x": text.position.x, "y": text.position.y},
                "rotation": text.rotation,
                "size": {"x": text.size.x, "y": text.size.y},
            }
        )
    return texts


def get_text_extents(text: str, size: int = 10) -> dict[str, Any]:
    conn = get_connection()
    _require_connection(conn)

    text_obj = KiCadText()
    text_obj.text = text
    text_obj.size = Vector2(x=size, y=size)
    text_obj.font = "KiCad Default"

    extents = conn.client.get_text_extents(text_obj)
    return {
        "x": extents.x,
        "y": extents.y,
        "width": extents.width,
        "height": extents.height,
    }


def get_version() -> dict[str, Any]:
    conn = get_connection()
    _require_connection(conn)

    return {
        "version": conn.get_version(),
        "api_version": str(conn.client.get_api_version()),
        "version_match": conn.check_version(),
    }


def get_project() -> dict[str, Any]:
    conn = get_connection()
    _require_connection(conn)

    proj = conn.client.get_project()
    return {
        "name": proj.name,
        "path": proj.path,
    }
