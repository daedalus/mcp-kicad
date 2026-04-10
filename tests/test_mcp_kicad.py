from unittest.mock import MagicMock, patch

import pytest


class TestKiCadConnection:
    def test_kicad_connection_init(self):
        from mcp_kicad.adapters.kicad import KiCadConnection

        conn = KiCadConnection()
        assert conn.client is None
        assert not conn.is_connected()

    def test_connect_kicad_returns_connected_false_when_not_running(self):
        from mcp_kicad.adapters import kicad

        with patch("mcp_kicad.adapters.kicad.kipy.KiCad") as mock_kicad:
            mock_kicad.side_effect = Exception("Connection failed")
            result = kicad.connect_kicad()
            assert result["connected"] is False
            assert "error" in result

    def test_check_connection_when_not_connected(self):
        from mcp_kicad.adapters import kicad

        result = kicad.check_connection()
        assert result["connected"] is False


class TestBoardServices:
    @patch("mcp_kicad.adapters.kicad._CONNECTION")
    def test_get_board_info_raises_when_not_connected(self, mock_conn):
        mock_conn.is_connected.return_value = False
        from mcp_kicad.services import board

        with pytest.raises(RuntimeError, match="Not connected"):
            board.get_board_info()

    @patch("mcp_kicad.adapters.kicad._CONNECTION")
    def test_get_board_info_raises_when_no_board(self, mock_conn):
        mock_conn.is_connected.return_value = True
        mock_conn.get_board.return_value = None
        from mcp_kicad.services import board

        with pytest.raises(RuntimeError, match="No board is currently open"):
            board.get_board_info()

    @patch("mcp_kicad.adapters.kicad._CONNECTION")
    def test_get_layers_returns_list(self, mock_conn):
        mock_board = MagicMock()
        mock_layer = MagicMock()
        mock_layer.id = 0
        mock_layer.name = "Copper"
        mock_layer.type = "signal"
        mock_layer.visible = True
        mock_layer.enabled = True
        mock_board.layers = [mock_layer]
        mock_conn.is_connected.return_value = True
        mock_conn.get_board.return_value = mock_board

        from mcp_kicad.services import board

        result = board.get_layers()
        assert len(result) == 1
        assert result[0]["name"] == "Copper"

    @patch("mcp_kicad.adapters.kicad._CONNECTION")
    def test_list_footprints_returns_list(self, mock_conn):
        mock_board = MagicMock()
        mock_fp = MagicMock()
        mock_fp.reference = "U1"
        mock_fp.value = "ATmega328P"
        mock_fp.footprint = "Package:DIP-8"
        mock_fp.position = MagicMock(x=100, y=200)
        mock_fp.rotation = 0
        mock_fp.layer = "Top"
        mock_fp.enabled = True
        mock_fp.visible = True
        mock_board.footprints = [mock_fp]
        mock_conn.is_connected.return_value = True
        mock_conn.get_board.return_value = mock_board

        from mcp_kicad.services import board

        result = board.list_footprints()
        assert len(result) == 1
        assert result[0]["reference"] == "U1"

    @patch("mcp_kicad.adapters.kicad._CONNECTION")
    def test_get_footprint_returns_none_when_not_found(self, mock_conn):
        mock_board = MagicMock()
        mock_fp = MagicMock()
        mock_fp.reference = "U1"
        mock_fp.pads = []
        mock_board.footprints = [mock_fp]
        mock_conn.is_connected.return_value = True
        mock_conn.get_board.return_value = mock_board

        from mcp_kicad.services import board

        result = board.get_footprint("U999")
        assert result is None

    @patch("mcp_kicad.adapters.kicad._CONNECTION")
    def test_search_footprints_finds_by_reference(self, mock_conn):
        mock_board = MagicMock()
        mock_fp = MagicMock()
        mock_fp.reference = "U1"
        mock_fp.value = "ATmega328P"
        mock_fp.footprint = "Package:DIP-8"
        mock_fp.position = MagicMock(x=100, y=200)
        mock_board.footprints = [mock_fp]
        mock_conn.is_connected.return_value = True
        mock_conn.get_board.return_value = mock_board

        from mcp_kicad.services import board

        result = board.search_footprints("U1")
        assert len(result) == 1
        assert result[0]["reference"] == "U1"

    @patch("mcp_kicad.adapters.kicad._CONNECTION")
    def test_list_nets_returns_list(self, mock_conn):
        mock_board = MagicMock()
        mock_net = MagicMock()
        mock_net.name = "GND"
        mock_net.code = 0
        mock_netclass = MagicMock()
        mock_netclass.name = "Default"
        mock_net.netclass = mock_netclass
        mock_board.nets = [mock_net]
        mock_conn.is_connected.return_value = True
        mock_conn.get_board.return_value = mock_board

        from mcp_kicad.services import board

        result = board.list_nets()
        assert len(result) == 1
        assert result[0]["name"] == "GND"

    @patch("mcp_kicad.adapters.kicad._CONNECTION")
    def test_list_zones_returns_list(self, mock_conn):
        mock_board = MagicMock()
        mock_zone = MagicMock()
        mock_zone.name = "GND Zone"
        mock_zone.net = None
        mock_zone.layer = "Copper"
        mock_zone.fill_mode = "solid"
        mock_zone.priority = 0
        mock_board.zones = [mock_zone]
        mock_conn.is_connected.return_value = True
        mock_conn.get_board.return_value = mock_board

        from mcp_kicad.services import board

        result = board.list_zones()
        assert len(result) == 1
        assert result[0]["name"] == "GND Zone"


class TestMCPServer:
    def test_connect_kicad_tool_exists(self):
        from mcp_kicad import mcp_server

        assert hasattr(mcp_server, "connect_kicad")

    def test_check_connection_tool_exists(self):
        from mcp_kicad import mcp_server

        assert hasattr(mcp_server, "check_connection")

    def test_list_footprints_tool_exists(self):
        from mcp_kicad import mcp_server

        assert hasattr(mcp_server, "list_footprints")

    def test_list_nets_tool_exists(self):
        from mcp_kicad import mcp_server

        assert hasattr(mcp_server, "list_nets")

    def test_board_resource_exists(self):
        from mcp_kicad import mcp_server

        assert hasattr(mcp_server, "board_resource")

    def test_create_net_tool_exists(self):
        from mcp_kicad import mcp_server

        assert hasattr(mcp_server, "create_net")

    def test_move_footprint_tool_exists(self):
        from mcp_kicad import mcp_server

        assert hasattr(mcp_server, "move_footprint")

    def test_create_track_tool_exists(self):
        from mcp_kicad import mcp_server

        assert hasattr(mcp_server, "create_track")

    def test_create_via_tool_exists(self):
        from mcp_kicad import mcp_server

        assert hasattr(mcp_server, "create_via")

    def test_create_zone_tool_exists(self):
        from mcp_kicad import mcp_server

        assert hasattr(mcp_server, "create_zone")

    def test_create_text_tool_exists(self):
        from mcp_kicad import mcp_server

        assert hasattr(mcp_server, "create_text")

    def test_save_board_tool_exists(self):
        from mcp_kicad import mcp_server

        assert hasattr(mcp_server, "save_board")
