from typing import TYPE_CHECKING, Any

from kipy.board_types import (
    BoardArc,  # noqa: F401
    BoardCircle,  # noqa: F401
    BoardRectangle,  # noqa: F401
    BoardSegment,  # noqa: F401
    BoardText,
    Footprint,  # noqa: F401
    from_mm,
)
from kipy.geometry import Vector2

from ..adapters.kicad import KiCadConnection, get_connection

if TYPE_CHECKING:
    from kipy.board import Board


def _require_connection(conn: KiCadConnection) -> None:
    if not conn.is_connected():
        raise RuntimeError("Not connected to KiCad. Call connect_kicad() first.")


def _require_board(conn: KiCadConnection) -> "Board":
    board = conn.get_board()
    if not board:
        raise RuntimeError("No board is currently open")
    return board


def _mm_to_nm(mm: float) -> int:
    return from_mm(mm)


def create_net(name: str, netclass: str = "Default") -> dict[str, Any]:
    """Create a new net on the board."""
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    from kipy.board_types import Net

    net = Net()
    net.name = name

    for nc in board.netclasses:
        if nc.name == netclass:
            net.netclass = nc
            break

    board.create_items(net)

    return {
        "name": name,
        "netclass": netclass,
    }


def create_track(
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float,
    width: float = 0.2,
    layer: str = "F.Cu",
    net: str = "",
) -> dict[str, Any]:
    """Create a track segment on the board.

    Args:
        start_x: Start X position in mm
        start_y: Start Y position in mm
        end_x: End X position in mm
        end_y: End Y position in mm
        width: Track width in mm (default 0.2)
        layer: Layer name (default F.Cu)
        net: Net name to connect to (optional)

    Returns:
        Dictionary with created track info

    Example:
        >>> create_track(0, 0, 10, 0, width=0.25, net="VCC")
        {"id": "...", "start": {"x": 0, "y": 0}, "end": {"x": 10, "y": 0}, "width": 0.25}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    from kipy.board_types import Track

    track = Track()
    track.start = Vector2(_mm_to_nm(start_x), _mm_to_nm(start_y))
    track.end = Vector2(_mm_to_nm(end_x), _mm_to_nm(end_y))
    track.width = _mm_to_nm(width)
    track.layer = layer

    if net:
        for n in board.nets:
            if n.name == net:
                track.net = n
                break

    board.create_items(track)

    return {
        "id": str(track.id),
        "start": {"x": start_x, "y": start_y},
        "end": {"x": end_x, "y": end_y},
        "width": width,
        "layer": layer,
        "net": net,
    }


def create_via(
    x: float,
    y: float,
    diameter: float = 0.6,
    drill: float = 0.3,
    net: str = "",
    layers: tuple[str, str] = ("F.Cu", "B.Cu"),
) -> dict[str, Any]:
    """Create a via on the board.

    Args:
        x: X position in mm
        y: Y position in mm
        diameter: Via diameter in mm (default 0.6)
        drill: Drill diameter in mm (default 0.3)
        net: Net name to connect to (optional)
        layers: Tuple of (top_layer, bottom_layer) names

    Returns:
        Dictionary with created via info

    Example:
        >>> create_via(10, 10, diameter=0.6, drill=0.3, net="GND")
        {"id": "...", "position": {"x": 10, "y": 10}, "diameter": 0.6, "drill": 0.3}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    from kipy.board_types import Via

    via = Via()
    via.position = Vector2(_mm_to_nm(x), _mm_to_nm(y))
    via.diameter = _mm_to_nm(diameter)
    via.drill = _mm_to_nm(drill)
    via.layer_start = layers[0]
    via.layer_end = layers[1]

    if net:
        for n in board.nets:
            if n.name == net:
                via.net = n
                break

    board.create_items(via)

    return {
        "id": str(via.id),
        "position": {"x": x, "y": y},
        "diameter": diameter,
        "drill": drill,
        "net": net,
        "layers": layers,
    }


def create_text(
    text: str,
    x: float,
    y: float,
    layer: str = "F.Silkscreen",
    size: float = 1.0,
    thickness: float = 0.15,
    rotation: float = 0,
) -> dict[str, Any]:
    """Create a text element on the board.

    Args:
        text: Text content
        x: X position in mm
        y: Y position in mm
        layer: Layer name (default F.Silkscreen)
        size: Text size in mm (default 1.0)
        thickness: Line thickness in mm (default 0.15)
        rotation: Rotation in degrees (default 0)

    Returns:
        Dictionary with created text info

    Example:
        >>> create_text("PCB Title", x=50, y=50, size=2.0)
        {"id": "...", "text": "PCB Title", "position": {"x": 50, "y": 50}, "size": 2.0}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    txt = BoardText()
    txt.text = text
    txt.position = Vector2(_mm_to_nm(x), _mm_to_nm(y))
    txt.layer = layer
    txt.size = Vector2(_mm_to_nm(size), _mm_to_nm(size))
    txt.thickness = _mm_to_nm(thickness)
    txt.rotation = rotation

    board.create_items(txt)

    return {
        "id": str(txt.id),
        "text": text,
        "position": {"x": x, "y": y},
        "layer": layer,
        "size": size,
        "thickness": thickness,
        "rotation": rotation,
    }


def create_circle(
    x: float,
    y: float,
    radius: float,
    layer: str = "F.Courtyard",
    line_width: float = 0.1,
    filled: bool = False,
) -> dict[str, Any]:
    """Create a circle on the board.

    Args:
        x: Center X position in mm
        y: Center Y position in mm
        radius: Radius in mm
        layer: Layer name (default F.Courtyard)
        line_width: Line width in mm (default 0.1)
        filled: Whether to fill the circle (default False)

    Returns:
        Dictionary with created circle info

    Example:
        >>> create_circle(50, 50, radius=5)
        {"id": "...", "center": {"x": 50, "y": 50}, "radius": 5}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    circle = BoardCircle()
    circle.center = Vector2(_mm_to_nm(x), _mm_to_nm(y))
    circle.radius = _mm_to_nm(radius)
    circle.layer = layer
    circle.line_width = _mm_to_nm(line_width)
    circle.filled = filled

    board.create_items(circle)

    return {
        "id": str(circle.id),
        "center": {"x": x, "y": y},
        "radius": radius,
        "layer": layer,
        "line_width": line_width,
        "filled": filled,
    }


def create_rectangle(
    x: float,
    y: float,
    width: float,
    height: float,
    rotation: float = 0,
    layer: str = "F.Courtyard",
    line_width: float = 0.1,
    filled: bool = False,
) -> dict[str, Any]:
    """Create a rectangle on the board.

    Args:
        x: X position in mm (bottom-left corner)
        y: Y position in mm (bottom-left corner)
        width: Width in mm
        height: Height in mm
        rotation: Rotation in degrees (default 0)
        layer: Layer name (default F.Courtyard)
        line_width: Line width in mm (default 0.1)
        filled: Whether to fill the rectangle (default False)

    Returns:
        Dictionary with created rectangle info

    Example:
        >>> create_rectangle(10, 10, width=20, height=10)
        {"id": "...", "position": {"x": 10, "y": 10}, "size": {"width": 20, "height": 10}}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    rect = BoardRectangle()
    rect.position = Vector2(_mm_to_nm(x), _mm_to_nm(y))
    rect.size = Vector2(_mm_to_nm(width), _mm_to_nm(height))
    rect.rotation = rotation
    rect.layer = layer
    rect.line_width = _mm_to_nm(line_width)
    rect.filled = filled

    board.create_items(rect)

    return {
        "id": str(rect.id),
        "position": {"x": x, "y": y},
        "size": {"width": width, "height": height},
        "rotation": rotation,
        "layer": layer,
        "line_width": line_width,
        "filled": filled,
    }


def create_arc(
    center_x: float,
    center_y: float,
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float,
    layer: str = "F.Cu",
    line_width: float = 0.2,
) -> dict[str, Any]:
    """Create an arc on the board.

    Args:
        center_x: Arc center X in mm
        center_y: Arc center Y in mm
        start_x: Arc start point X in mm
        start_y: Arc start point Y in mm
        end_x: Arc end point X in mm
        end_y: Arc end point Y in mm
        layer: Layer name (default F.Cu)
        line_width: Line width in mm (default 0.2)

    Returns:
        Dictionary with created arc info

    Example:
        >>> create_arc(10, 10, 15, 10, 10, 15)
        {"id": "...", "center": {"x": 10, "y": 10}, ...}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    arc = BoardArc()
    arc.center = Vector2(_mm_to_nm(center_x), _mm_to_nm(center_y))
    arc.start = Vector2(_mm_to_nm(start_x), _mm_to_nm(start_y))
    arc.end = Vector2(_mm_to_nm(end_x), _mm_to_nm(end_y))
    arc.layer = layer
    arc.line_width = _mm_to_nm(line_width)

    board.create_items(arc)

    return {
        "id": str(arc.id),
        "center": {"x": center_x, "y": center_y},
        "start": {"x": start_x, "y": start_y},
        "end": {"x": end_x, "y": end_y},
        "layer": layer,
        "line_width": line_width,
    }


def create_line(
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float,
    layer: str = "F.Silkscreen",
    line_width: float = 0.1,
) -> dict[str, Any]:
    """Create a line segment on the board.

    Args:
        start_x: Start X in mm
        start_y: Start Y in mm
        end_x: End X in mm
        end_y: End Y in mm
        layer: Layer name (default F.Silkscreen)
        line_width: Line width in mm (default 0.1)

    Returns:
        Dictionary with created line info

    Example:
        >>> create_line(0, 0, 10, 0)
        {"id": "...", "start": {"x": 0, "y": 0}, "end": {"x": 10, "y": 0}}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    line = BoardSegment()
    line.start = Vector2(_mm_to_nm(start_x), _mm_to_nm(start_y))
    line.end = Vector2(_mm_to_nm(end_x), _mm_to_nm(end_y))
    line.layer = layer
    line.line_width = _mm_to_nm(line_width)

    board.create_items(line)

    return {
        "id": str(line.id),
        "start": {"x": start_x, "y": start_y},
        "end": {"x": end_x, "y": end_y},
        "layer": layer,
        "line_width": line_width,
    }


def move_item(
    item_id: str,
    x: float,
    y: float,
) -> dict[str, Any]:
    """Move an item to a new position."""
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    item = board.get_items(item_id)
    if not item:
        raise ValueError(f"Item with id {item_id} not found")

    if hasattr(item, "position"):
        item.position = Vector2(_mm_to_nm(x), _mm_to_nm(y))
    elif hasattr(item, "start") and hasattr(item, "end"):
        start_x = item.start.x - _mm_to_nm(x)
        start_y = item.start.y - _mm_to_nm(y)
        end_x = item.end.x - _mm_to_nm(x)
        end_y = item.end.y - _mm_to_nm(y)
        item.start = Vector2(start_x, start_y)
        item.end = Vector2(end_x, end_y)

    board.push_commit(f"Move item {item_id} to ({x}, {y})")

    return {
        "item_id": item_id,
        "new_position": {"x": x, "y": y},
    }


def move_footprint(reference: str, x: float, y: float) -> dict[str, Any]:
    """Move a footprint to a new position by reference designator."""
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    for fp in board.footprints:
        if fp.reference == reference:
            fp.position = Vector2(_mm_to_nm(x), _mm_to_nm(y))
            board.push_commit(f"Move footprint {reference} to ({x}, {y})")
            return {
                "reference": reference,
                "new_position": {"x": x, "y": y},
            }

    raise ValueError(f"Footprint {reference} not found")


def create_zone(
    net: str,
    layer: str = "F.Cu",
    boundary_points: list[dict[str, float]] | None = None,
    priority: int = 0,
) -> dict[str, Any]:
    """Create a copper zone on the board."""
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    from kipy.board_types import Zone

    zone = Zone()
    zone.layer = layer
    zone.priority = priority

    for n in board.nets:
        if n.name == net:
            zone.net = n
            break

    if boundary_points and len(boundary_points) >= 3:
        from kipy.geometry import Polygon

        polygon = Polygon()
        for point in boundary_points:
            polygon.append(Vector2(_mm_to_nm(point["x"]), _mm_to_nm(point["y"])))
        zone.outline = polygon

    board.create_items(zone)

    return {
        "id": str(zone.id),
        "net": net,
        "layer": layer,
        "priority": priority,
    }


def rotate_footprint(reference: str, angle: float) -> dict[str, Any]:
    """Rotate a footprint by reference designator."""
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    for fp in board.footprints:
        if fp.reference == reference:
            fp.rotation = angle
            board.push_commit(f"Rotate footprint {reference} by {angle} degrees")
            return {
                "reference": reference,
                "rotation": angle,
            }

    raise ValueError(f"Footprint {reference} not found")


def rotate_item(
    item_id: str,
    angle: float,
    center_x: float = 0,  # noqa: ARG001
    center_y: float = 0,  # noqa: ARG001
) -> dict[str, Any]:
    """Rotate an item.

    Args:
        item_id: The ID of the item to rotate
        angle: Rotation angle in degrees
        center_x: Rotation center X (default 0)
        center_y: Rotation center Y (default 0)

    Returns:
        Dictionary with rotation result

    Example:
        >>> rotate_item("abc123", angle=90)
        {"item_id": "abc123", "angle": 90}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    item = board.get_items(item_id)
    if not item:
        raise ValueError(f"Item with id {item_id} not found")

    if hasattr(item, "rotation"):
        item.rotation = angle

    board.push_commit(f"Rotate item {item_id} by {angle} degrees")

    return {
        "item_id": item_id,
        "angle": angle,
    }


def delete_item(item_id: str) -> dict[str, Any]:
    """Delete an item from the board.

    Args:
        item_id: The ID of the item to delete

    Returns:
        Dictionary with deletion result

    Example:
        >>> delete_item("abc123")
        {"deleted": True, "item_id": "abc123"}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    board.remove_items_by_id([item_id])
    board.push_commit(f"Delete item {item_id}")

    return {
        "deleted": True,
        "item_id": item_id,
    }


def save_board(path: str | None = None) -> dict[str, Any]:
    """Save the board to a file.

    Args:
        path: Optional path to save to. If not provided, saves to current file.

    Returns:
        Dictionary with save result

    Example:
        >>> save_board("/path/to/pcb.kicad_pcb")
        {"saved": True, "path": "/path/to/pcb.kicad_pcb"}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    if path:
        board.save_as(path)
    else:
        board.save()

    return {
        "saved": True,
        "path": path or "current",
    }


def create_footprint(
    reference: str,
    value: str,
    footprint: str,
    x: float,
    y: float,
    rotation: float = 0,
    layer: str = "F.Cu",
) -> dict[str, Any]:
    """Place a footprint on the board.

    Args:
        reference: Reference designator (e.g., "U1", "R5")
        value: Component value (e.g., "ATmega328P", "10k")
        footprint: Footprint library name (e.g., "Package:DIP-8")
        x: X position in mm
        y: Y position in mm
        rotation: Rotation in degrees (default 0)
        layer: Layer name (default F.Cu)

    Returns:
        Dictionary with created footprint info

    Example:
        >>> create_footprint("U1", "ATmega328P", "Package:DIP-8", x=50, y=50)
        {"id": "...", "reference": "U1", "value": "ATmega328P", "position": {"x": 50, "y": 50}}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    fp = Footprint()
    fp.reference = reference
    fp.value = value
    fp.footprint = footprint
    fp.position = Vector2(_mm_to_nm(x), _mm_to_nm(y))
    fp.rotation = rotation
    fp.layer = layer

    board.create_items(fp)

    return {
        "id": str(fp.id),
        "reference": reference,
        "value": value,
        "footprint": footprint,
        "position": {"x": x, "y": y},
        "rotation": rotation,
        "layer": layer,
    }


def add_to_selection(item_id: str) -> dict[str, Any]:
    """Add an item to the selection.

    Args:
        item_id: The ID of the item to select

    Returns:
        Dictionary with result

    Example:
        >>> add_to_selection("abc123")
        {"selected": True, "item_id": "abc123"}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    board.add_to_selection([item_id])

    return {
        "selected": True,
        "item_id": item_id,
    }


def clear_selection() -> dict[str, Any]:
    """Clear the current selection.

    Returns:
        Dictionary with result

    Example:
        >>> clear_selection()
        {"cleared": True}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    board.clear_selection()

    return {
        "cleared": True,
    }


def get_selection() -> list[str]:
    """Get the current selection.

    Returns:
        List of item IDs

    Example:
        >>> get_selection()
        ["abc123", "def456"]
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    return list(board.get_selection())


def set_active_layer(layer: str) -> dict[str, Any]:
    """Set the active layer.

    Args:
        layer: Layer name to set as active

    Returns:
        Dictionary with result

    Example:
        >>> set_active_layer("F.Cu")
        {"active_layer": "F.Cu"}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    board.set_active_layer(layer)

    return {
        "active_layer": layer,
    }


def refill_zones() -> dict[str, Any]:
    """Refill all zones on the board.

    Returns:
        Dictionary with result

    Example:
        >>> refill_zones()
        {"refilled": True}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    board.refill_zones()

    return {
        "refilled": True,
    }


def get_item_by_id(item_id: str) -> dict[str, Any] | None:
    """Get item details by ID.

    Args:
        item_id: The ID of the item

    Returns:
        Dictionary with item info or None if not found

    Example:
        >>> get_item_by_id("abc123")
        {"id": "abc123", "type": "Track", ...}
    """
    conn = get_connection()
    _require_connection(conn)
    board = _require_board(conn)

    item = board.get_items(item_id)
    if not item:
        return None

    item_type = type(item).__name__
    result = {"id": str(item.id), "type": item_type}

    if hasattr(item, "layer"):
        result["layer"] = str(item.layer)
    if hasattr(item, "net") and item.net:
        result["net"] = item.net.name

    if hasattr(item, "position"):
        result["position"] = {"x": item.position.x / 1e6, "y": item.position.y / 1e6}
    elif hasattr(item, "start") and hasattr(item, "end"):
        result["start"] = {"x": item.start.x / 1e6, "y": item.start.y / 1e6}
        result["end"] = {"x": item.end.x / 1e6, "y": item.end.y / 1e6}

    return result
