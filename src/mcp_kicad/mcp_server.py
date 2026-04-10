import fastmcp

from . import services
from .adapters import kicad

mcp = fastmcp.FastMCP("mcp-kicad")


@mcp.tool()
def connect_kicad(
    socket_path: str | None = None,
    kicad_token: str | None = None,
    timeout_ms: int = 2000,
) -> dict:
    """Connect to a running KiCad instance via the IPC API.

    This must be called before any other operations. Ensure KiCad is running
    with the API server enabled in Preferences > Plugins.

    Args:
        socket_path: Optional path to IPC socket. If not provided, reads from
            KICAD_API_SOCKET environment variable or uses default platform path.
        kicad_token: Optional API token for authentication.
        timeout_ms: Connection timeout in milliseconds. Default 2000.

    Returns:
        Dictionary with connection status, KiCad version, and version match info.

    Example:
        >>> connect_kicad()
        {"connected": True, "version": "9.0.1", "version_match": True}
    """
    return kicad.connect_kicad(socket_path, kicad_token, timeout_ms)


@mcp.tool()
def check_connection() -> dict:
    """Check if currently connected to KiCad.

    Returns connection status, KiCad version, and whether versions match.

    Returns:
        Dictionary with connection status and version info.

    Example:
        >>> check_connection()
        {"connected": True, "version": "9.0.1", "version_match": True}
    """
    return kicad.check_connection()


@mcp.tool()
def get_board_info() -> dict:
    """Get board metadata (title, date, company, revision, comments).

    Returns:
        Dictionary with board metadata fields.

    Example:
        >>> get_board_info()
        {"title": "My PCB", "date": "2025-01-01", "company": "", "revision": "1.0"}
    """
    return services.board.get_board_info()


@mcp.tool()
def get_layers() -> list[dict]:
    """List all PCB layers with their properties.

    Returns:
        List of layer objects with id, name, type, visible, enabled.

    Example:
        >>> get_layers()
        [{"id": 0, "name": "Copper", "type": "signal", "visible": True, "enabled": True}]
    """
    return services.board.get_layers()


@mcp.tool()
def get_board_design_settings() -> dict:
    """Get board design rules and constraints.

    Returns:
        Dictionary with design settings (track widths, clearances, via specs).

    Example:
        >>> get_board_design_settings()
        {"track_width": 0.2, "via_diameter": 0.6, "via_drill": 0.3}
    """
    return services.board.get_board_design_settings()


@mcp.tool()
def list_footprints() -> list[dict]:
    """List all footprints on the board.

    Returns:
        List of footprint objects with reference, value, footprint type, position.

    Example:
        >>> list_footprints()
        [{"reference": "U1", "value": "ATmega328P", "footprint": "Package:DIP-8", ...}]
    """
    return services.board.list_footprints()


@mcp.tool()
def get_footprint(reference: str) -> dict | None:
    """Get detailed properties of a specific footprint by reference designator.

    Args:
        reference: Footprint reference designator (e.g., "U1", "R5").

    Returns:
        Footprint object with all properties including pads, or None if not found.

    Example:
        >>> get_footprint("U1")
        {"reference": "U1", "value": "ATmega328P", "pads": [...]}
    """
    return services.board.get_footprint(reference)


@mcp.tool()
def search_footprints(query: str) -> list[dict]:
    """Search footprints by reference designator, value, or footprint name.

    Args:
        query: Search string to match against reference, value, or footprint name.

    Returns:
        List of matching footprints.

    Example:
        >>> search_footprints("ATmega")
        [{"reference": "U1", "value": "ATmega328P", ...}]
    """
    return services.board.search_footprints(query)


@mcp.tool()
def list_nets() -> list[dict]:
    """List all nets on the board.

    Returns:
        List of net objects with name, code, and netclass.

    Example:
        >>> list_nets()
        [{"name": "GND", "code": 0, "netclass": "Default"}, {"name": "VCC", ...}]
    """
    return services.board.list_nets()


@mcp.tool()
def get_net(name: str) -> dict | None:
    """Get detailed information about a specific net by name.

    Args:
        name: Net name (e.g., "GND", "VCC").

    Returns:
        Net object with connected pads and item count, or None if not found.

    Example:
        >>> get_net("GND")
        {"name": "GND", "code": 0, "connected_pads": [...], "item_count": 42}
    """
    return services.board.get_net(name)


@mcp.tool()
def list_netclasses() -> list[dict]:
    """List all netclasses on the board.

    Returns:
        List of netclass objects with name and properties.

    Example:
        >>> list_netclasses()
        [{"name": "Default", "clearance": 0.2, "track_width": 0.25, ...}]
    """
    return services.board.list_netclasses()


@mcp.tool()
def list_zones() -> list[dict]:
    """List all zones (copper areas) on the board.

    Returns:
        List of zone objects with name, net, layer, fill mode, priority.

    Example:
        >>> list_zones()
        [{"name": "GND", "net": "GND", "layer": "Copper", "priority": 0}]
    """
    return services.board.list_zones()


@mcp.tool()
def list_tracks() -> list[dict]:
    """List all tracks on the board.

    Returns:
        List of track objects with start/end positions, layer, net, width.

    Example:
        >>> list_tracks()
        [{"start": {"x": 0, "y": 0}, "end": {"x": 100, "y": 0}, "net": "VCC", ...}]
    """
    return services.board.list_tracks()


@mcp.tool()
def list_vias() -> list[dict]:
    """List all vias on the board.

    Returns:
        List of via objects with position, diameter, drill, net, layers.

    Example:
        >>> list_vias()
        [{"position": {"x": 100, "y": 50}, "diameter": 0.6, "drill": 0.3, "net": "GND"}]
    """
    return services.board.list_vias()


@mcp.tool()
def list_pads() -> list[dict]:
    """List all pads across all footprints.

    Returns:
        List of pad objects with footprint reference, number, net, position, size.

    Example:
        >>> list_pads()
        [{"footprint": "U1", "number": "1", "net": "VCC", "position": {"x": 0, "y": 0}, ...}]
    """
    return services.board.list_pads()


@mcp.tool()
def list_texts() -> list[dict]:
    """List all text elements on the board.

    Returns:
        List of text objects with content, type, layer, position, size.

    Example:
        >>> list_texts()
        [{"text": "PCB Title", "type": "PCB_TEXT", "layer": "Silkscreen", ...}]
    """
    return services.board.list_texts()


@mcp.tool()
def get_text_extents(text: str, size: int = 10) -> dict:
    """Calculate the bounding box of a text string.

    Args:
        text: The text string to measure.
        size: Font size in mm. Default 10.

    Returns:
        Dictionary with x, y, width, height of the bounding box.

    Example:
        >>> get_text_extents("Hello")
        {"x": 0, "y": 0, "width": 12.5, "height": 3.0}
    """
    return services.board.get_text_extents(text, size)


@mcp.tool()
def get_version() -> dict:
    """Get KiCad version and API version information.

    Returns:
        Dictionary with version strings and version match status.

    Example:
        >>> get_version()
        {"version": "9.0.1", "api_version": "9.0", "version_match": True}
    """
    return services.board.get_version()


@mcp.tool()
def get_project() -> dict:
    """Get current project information.

    Returns:
        Dictionary with project name and path.

    Example:
        >>> get_project()
        {"name": "my_design", "path": "/path/to/my_design.pro"}
    """
    return services.board.get_project()


# ============== Editing Tools ==============


@mcp.tool()
def create_net(name: str, netclass: str = "Default") -> dict:
    """Create a new net on the board."""
    return services.editing.create_net(name, netclass)


@mcp.tool()
def create_track(
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float,
    width: float = 0.2,
    layer: str = "F.Cu",
    net: str = "",
) -> dict:
    """Create a track segment on the board."""
    return services.editing.create_track(
        start_x, start_y, end_x, end_y, width, layer, net
    )


@mcp.tool()
def create_via(
    x: float,
    y: float,
    diameter: float = 0.6,
    drill: float = 0.3,
    net: str = "",
    layers: tuple[str, str] = ("F.Cu", "B.Cu"),
) -> dict:
    """Create a via on the board."""
    return services.editing.create_via(x, y, diameter, drill, net, layers)


@mcp.tool()
def create_text(
    text: str,
    x: float,
    y: float,
    layer: str = "F.Silkscreen",
    size: float = 1.0,
    thickness: float = 0.15,
    rotation: float = 0,
) -> dict:
    """Create a text element on the board."""
    return services.editing.create_text(text, x, y, layer, size, thickness, rotation)


@mcp.tool()
def create_circle(
    x: float,
    y: float,
    radius: float,
    layer: str = "F.Courtyard",
    line_width: float = 0.1,
    filled: bool = False,
) -> dict:
    """Create a circle on the board."""
    return services.editing.create_circle(x, y, radius, layer, line_width, filled)


@mcp.tool()
def create_rectangle(
    x: float,
    y: float,
    width: float,
    height: float,
    rotation: float = 0,
    layer: str = "F.Courtyard",
    line_width: float = 0.1,
    filled: bool = False,
) -> dict:
    """Create a rectangle on the board."""
    return services.editing.create_rectangle(
        x, y, width, height, rotation, layer, line_width, filled
    )


@mcp.tool()
def create_arc(
    center_x: float,
    center_y: float,
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float,
    layer: str = "F.Cu",
    line_width: float = 0.2,
) -> dict:
    """Create an arc on the board."""
    return services.editing.create_arc(
        center_x, center_y, start_x, start_y, end_x, end_y, layer, line_width
    )


@mcp.tool()
def create_line(
    start_x: float,
    start_y: float,
    end_x: float,
    end_y: float,
    layer: str = "F.Silkscreen",
    line_width: float = 0.1,
) -> dict:
    """Create a line segment on the board."""
    return services.editing.create_line(
        start_x, start_y, end_x, end_y, layer, line_width
    )


@mcp.tool()
def move_item(item_id: str, x: float, y: float) -> dict:
    """Move an item to a new position."""
    return services.editing.move_item(item_id, x, y)


@mcp.tool()
def rotate_item(
    item_id: str, angle: float, center_x: float = 0, center_y: float = 0
) -> dict:
    """Rotate an item."""
    return services.editing.rotate_item(item_id, angle, center_x, center_y)


@mcp.tool()
def delete_item(item_id: str) -> dict:
    """Delete an item from the board."""
    return services.editing.delete_item(item_id)


@mcp.tool()
def create_zone(
    net: str,
    layer: str = "F.Cu",
    boundary_points: list[dict[str, float]] | None = None,
    priority: int = 0,
) -> dict:
    """Create a copper zone on the board."""
    return services.editing.create_zone(net, layer, boundary_points, priority)


@mcp.tool()
def save_board(path: str | None = None) -> dict:
    """Save the board to a file."""
    return services.editing.save_board(path)


@mcp.tool()
def move_footprint(reference: str, x: float, y: float) -> dict:
    """Move a footprint to a new position by reference."""
    return services.editing.move_footprint(reference, x, y)


@mcp.tool()
def rotate_footprint(reference: str, angle: float) -> dict:
    """Rotate a footprint by reference."""
    return services.editing.rotate_footprint(reference, angle)


@mcp.tool()
def create_footprint(
    reference: str,
    value: str,
    footprint: str,
    x: float,
    y: float,
    rotation: float = 0,
    layer: str = "F.Cu",
) -> dict:
    """Place a footprint on the board."""
    return services.editing.create_footprint(
        reference, value, footprint, x, y, rotation, layer
    )


@mcp.tool()
def add_to_selection(item_id: str) -> dict:
    """Add an item to the selection."""
    return services.editing.add_to_selection(item_id)


@mcp.tool()
def clear_selection() -> dict:
    """Clear the current selection."""
    return services.editing.clear_selection()


@mcp.tool()
def get_selection() -> list[str]:
    """Get the current selection."""
    return services.editing.get_selection()


@mcp.tool()
def set_active_layer(layer: str) -> dict:
    """Set the active layer."""
    return services.editing.set_active_layer(layer)


@mcp.tool()
def refill_zones() -> dict:
    """Refill all zones on the board."""
    return services.editing.refill_zones()


@mcp.tool()
def get_item_by_id(item_id: str) -> dict | None:
    """Get item details by ID."""
    return services.editing.get_item_by_id(item_id)


@mcp.resource("board://current")
def board_resource() -> dict:
    """Get current board state as a resource."""
    conn = kicad.get_connection()
    if not conn.is_connected():
        return {"error": "Not connected to KiCad"}
    board = conn.get_board()
    if not board:
        return {"error": "No board is open"}
    return {
        "title": board.title,
        "layers": len(board.layers),
        "footprints": len(board.footprints),
        "nets": len(board.nets),
    }


@mcp.resource("board://layers")
def layers_resource() -> list[dict]:
    """Get board layers as a resource."""
    return services.board.get_layers()


@mcp.resource("board://nets")
def nets_resource() -> list[dict]:
    """Get board nets as a resource."""
    return services.board.list_nets()


def main() -> None:
    """Run the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
