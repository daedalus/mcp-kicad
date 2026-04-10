# SPEC.md — mcp-kicad

## Purpose
An MCP (Model Context Protocol) server that exposes KiCad PCB Editor functionality via the kicad-python IPC API bindings. This server allows LLMs and other MCP clients to interact with a running KiCad instance to inspect, analyze, and modify PCB designs.

## Scope

### In Scope
- Connection management to a running KiCad instance (via IPC API)
- Board inspection: retrieve board metadata, layers, settings
- Footprint operations: list, search, get properties
- Net operations: list nets, netclasses, get net info
- Netclass operations: list and get properties
- Zone operations: list and get properties
- Track/via operations: list and get properties
- Pad operations: list and get properties
- Text/shape operations: list and get properties
- Schematic/Sheet operations (if accessible via IPC)
- Document management: open boards, save, close
- Project management: get project info
- General utilities: version info, text-to-shapes

### Not In Scope
- Footprint library management (create/edit footprints)
- PCB layout editing (placing/moving elements) - future consideration
- Plotting/Export operations (not supported by IPC API in KiCad 9/10)
- Running headless without kicad-cli
- Schematic symbol operations (separate tool)

## Public API / Interface

### MCP Tools

#### Connection Management
- `connect_kicad` - Connect to a running KiCad instance
- `check_connection` - Verify connection status and KiCad version

#### Board Operations
- `get_board_info` - Retrieve board metadata (title, date, company, etc.)
- `get_board_design_settings` - Get design rules, constraints
- `get_layers` - List all PCB layers with properties
- `get_properties` - Get arbitrary board properties

#### Footprint Operations
- `list_footprints` - List all footprints on the board
- `get_footprint` - Get detailed footprint properties
- `search_footprints` - Search footprints by reference designator or value
- `get_footprint_position` - Get X,Y position of a footprint
- `get_footprint_pads` - Get all pads for a specific footprint

#### Net Operations
- `list_nets` - List all nets on the board
- `get_net` - Get detailed net information (connected pads, tracks)
- `get_net_by_name` - Find net by name
- `get_netclass` - Get netclass properties
- `list_netclasses` - List all netclasses

#### Zone Operations
- `list_zones` - List all zones on the board
- `get_zone` - Get detailed zone properties

#### Track/Via Operations
- `list_tracks` - List all tracks on the board
- `list_vias` - List all vias on the board

#### Pad Operations
- `list_pads` - List all pads across all footprints
- `get_pad` - Get detailed pad properties

#### Text/Shape Operations
- `list_texts` - List all text elements
- `list_shapes` - List all graphic shapes

#### Document Operations
- `open_board` - Open a board file (headless mode)
- `save_board` - Save the current board
- `close_board` - Close the current board

#### Project Operations
- `get_project` - Get project information

#### Utility Operations
- `get_version` - Get KiCad version
- `get_text_extents` - Calculate text bounding box
- `get_text_as_shapes` - Convert text to polygon shapes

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