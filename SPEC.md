# SPEC.md — mcp-kicad

## Purpose
An MCP (Model Context Protocol) server that exposes KiCad PCB Editor functionality via the kicad-python IPC API bindings. This server allows LLMs and other MCP clients to interact with a running KiCad instance to inspect, analyze, and fully create/modify PCB designs.

## Scope

### In Scope
- Connection management to a running KiCad instance (via IPC API)
- Board inspection: retrieve board metadata, layers, settings
- Board editing: create/edit board properties, settings
- Footprint operations: list, search, get properties, place footprints, move, rotate
- Net operations: create nets, list nets, netclasses, get net info
- Netclass operations: create, list and get properties
- Zone operations: create zones, list and get properties, refill
- Track/via operations: create tracks/vias, list and get properties
- Pad operations: list and get properties, modify pad connections
- Text/shape operations: create text/shapes, list and get properties
- Selection operations: add, remove, clear selection
- Document management: new board, open boards, save, close
- Project management: get project info
- General utilities: version info, text-to-shapes
- Layer management: set active layer, enable/disable layers

### Not In Scope
- Footprint library management (create/edit footprint libraries)
- Plotting/Export operations (not supported by IPC API in KiCad 9/10)
- Running headless without kicad-cli
- Schematic symbol operations (separate tool)

## Public API / Interface

### MCP Tools

#### Connection Management
- `connect_kicad` - Connect to a running KiCad instance
- `check_connection` - Verify connection status and KiCad version
- `open_board` - Open a board file in KiCad
- `new_board` - Create a new board
- `save_board` - Save the current board
- `close_board` - Close the current board

#### Board Operations
- `get_board_info` - Retrieve board metadata (title, date, company, etc.)
- `set_board_info` - Set board metadata (title, date, company, etc.)
- `get_board_design_settings` - Get design rules, constraints
- `set_board_design_settings` - Set design rules, constraints
- `get_layers` - List all PCB layers with properties
- `set_active_layer` - Set the active layer
- `set_layer_enabled` - Enable/disable a layer

#### Net Operations
- `list_nets` - List all nets on the board
- `get_net` - Get detailed net information (connected pads, tracks)
- `create_net` - Create a new net
- `delete_net` - Delete a net
- `list_netclasses` - List all netclasses
- `create_netclass` - Create a new netclass
- `set_net_netclass` - Assign a net to a netclass

#### Footprint Operations
- `list_footprints` - List all footprints on the board
- `get_footprint` - Get detailed footprint properties
- `search_footprints` - Search footprints by reference designator or value
- `place_footprint` - Place a footprint from library onto the board
- `move_footprint` - Move a footprint to a new position
- `rotate_footprint` - Rotate a footprint
- `flip_footprint` - Flip a footprint to the opposite side
- `delete_footprint` - Delete a footprint from the board

#### Track/Via Operations
- `list_tracks` - List all tracks on the board
- `create_track` - Create a new track segment
- `delete_track` - Delete a track
- `list_vias` - List all vias on the board
- `create_via` - Create a new via
- `delete_via` - Delete a via

#### Zone Operations
- `list_zones` - List all zones on the board
- `get_zone` - Get detailed zone properties
- `create_zone` - Create a new copper zone
- `set_zone_net` - Assign a net to a zone
- `set_zone_boundary` - Set zone boundary points
- `refill_zones` - Refill all zones on the board
- `delete_zone` - Delete a zone

#### Pad Operations
- `list_pads` - List all pads across all footprints
- `get_pad` - Get detailed pad properties
- `set_pad_net` - Assign a net to a pad
- `set_pad_shape` - Change pad shape
- `set_pad_size` - Change pad size

#### Text/Shape Operations
- `list_texts` - List all text elements
- `list_shapes` - List all graphic shapes
- `create_text` - Create a new text element
- `create_shape` - Create a new graphic shape (line, arc, circle, rectangle)
- `move_text` - Move text to new position
- `delete_text` - Delete text
- `delete_shape` - Delete a shape

#### Selection Operations
- `get_selection` - Get currently selected items
- `add_to_selection` - Add items to selection
- `remove_from_selection` - Remove items from selection
- `clear_selection` - Clear all selections

#### Utility Operations
- `get_version` - Get KiCad version
- `get_text_extents` - Calculate text bounding box
- `get_text_as_shapes` - Convert text to polygon shapes
- `get_item_bounding_box` - Get bounding box of an item

### MCP Resources
- `board://current` - Current board state as resource
- `board://layers` - Board layers as resource
- `board://nets` - Board nets as resource

## Data Formats

### Board Info Response
```python
{
    "title": str,
    "date": str,
    "company": str,
    "comment1-4": str,
    "revision": str
}
```

### Footprint Response
```python
{
    "reference": str,
    "value": str,
    "footprint": str,
    "position": {"x": int, "y": int},
    "rotation": float,
    "layer": str,
    "nets": list,
    "pads": list
}
```

### Net Response
```python
{
    "name": str,
    "netclass": str,
    "code": int,
    "connected_pads": list,
    "connected_tracks": list
}
```

### Layer Response
```python
{
    "id": int,
    "name": str,
    "type": str,
    "visible": bool,
    "enabled": bool
}
```

## Edge Cases

1. **No board open** - Return clear error when no board is loaded
2. **KiCad not running** - Detect and report when KiCad is not available
3. **API not enabled** - Check if KiCad API server is enabled in preferences
4. **Version mismatch** - Warn if kicad-python version doesn't match KiCad version
5. **Empty board** - Handle boards with no footprints, nets, etc.
6. **Network errors** - Handle socket connection failures gracefully
7. **Large boards** - Handle boards with thousands of elements (performance)
8. **Unicode in names** - Properly handle non-ASCII characters in net/footprint names

## Performance & Constraints

- Connection timeout: 2000ms default, configurable
- Large board queries may require pagination for some operations
- All operations are synchronous (blocking)
- Memory usage scales with board complexity (tracks, zones, etc.)
- Requires KiCad 9.0+ for IPC API support
- kicad-python library handles protobuf serialization internally

## Dependencies

- `fastmcp` - MCP server framework
- `kicad-python` - KiCad IPC API Python bindings (>=0.6.0)
- `protobuf` - Required by kicad-python
- `pynng` - Required by kicad-python