from unittest.mock import AsyncMock, MagicMock

import pytest
from fastmcp.exceptions import McpError, ToolError
from pydantic import AnyUrl
from pymodbus.pdu.file_message import FileRecord
from starlette.requests import Request


@pytest.mark.asyncio
async def test_read_coils(server, mcp, client):
    """Test read_coils tool."""
    result = await client.call_tool(
        "read_coils",
        {
            "address": 1,
            "count": 3,
            "host": server.host,
            "port": server.port,
            "unit": 1,
        },
    )
    assert len(result.content) == 1
    assert result.content[0].text == "False,True,False"

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "read_coils",
            {
                "address": 1001,
                "count": 1,
                "host": server.host,
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "read_coils",
            {
                "address": 1,
                "count": 1,
                "host": "none",
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)


@pytest.mark.asyncio
async def test_discrete_inputs(server, mcp, client):
    """Test read_discrete_inputs tool."""
    result = await client.call_tool(
        "read_discrete_inputs",
        {
            "address": 10001,
            "count": 3,
            "host": server.host,
            "port": server.port,
            "unit": 1,
        },
    )
    assert len(result.content) == 1
    assert result.content[0].text == "True,False,True"

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "read_discrete_inputs",
            {
                "address": 11001,
                "count": 1,
                "host": server.host,
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "read_discrete_inputs",
            {
                "address": 10001,
                "count": 1,
                "host": "none",
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)


@pytest.mark.asyncio
async def test_read_registers(server, mcp, client):
    """Test read_registers resource and tool."""
    result = await client.read_resource(
        AnyUrl(f"tcp://{server.host}:{server.port}/40010?count=1&unit=1")
    )
    assert len(result) == 1
    assert result[0].text == "10"

    with pytest.raises(McpError) as e:
        await client.read_resource(AnyUrl("tcp://none:502/40010?count=1&unit=1"))
    assert "Error reading resource" in str(e.value)

    result = await client.call_tool(
        "read_registers",
        {
            "address": 40010,
            "count": 1,
            "host": server.host,
            "port": server.port,
            "unit": 1,
        },
    )
    assert len(result.content) == 1
    assert result.content[0].text == "10"

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "read_registers",
            {
                "address": 41010,
                "count": 1,
                "host": server.host,
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "read_registers",
            {
                "address": 40010,
                "count": 1,
                "host": "none",
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)


@pytest.mark.asyncio
async def test_write_coil(server, mcp, client):
    """Test write_coil tool."""
    result = await client.call_tool(
        "write_coil",
        {
            "address": 1,
            "data": 1,
            "host": server.host,
            "port": server.port,
            "unit": 1,
        },
    )
    assert len(result.content) == 1
    assert "succedeed" in result.content[0].text

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "write_coil",
            {
                "address": 1000,
                "data": 0,
                "host": server.host,
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "write_coil",
            {
                "address": 1,
                "data": 1,
                "host": "none",
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)


@pytest.mark.asyncio
async def test_write_coils(server, mcp, client):
    """Test write_coils tool."""
    result = await client.call_tool(
        "write_coils",
        {
            "address": 1,
            "data": [1, 0],
            "host": server.host,
            "port": server.port,
            "unit": 1,
        },
    )
    assert len(result.content) == 1
    assert "succedeed" in result.content[0].text

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "write_coils",
            {
                "address": 1000,
                "data": [1, 0],
                "host": server.host,
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "write_coils",
            {
                "address": 1,
                "data": [1, 0],
                "host": "none",
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)


@pytest.mark.asyncio
async def test_write_register(server, mcp, client):
    """Test write_register tool."""
    result = await client.call_tool(
        "write_register",
        {
            "data": 565,
            "address": 40001,
            "host": server.host,
            "port": server.port,
            "unit": 1,
        },
    )
    assert len(result.content) == 1
    assert "succedeed" in result.content[0].text

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "write_register",
            {
                "data": 565,
                "address": 41001,
                "host": server.host,
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "write_register",
            {
                "data": 565,
                "address": 40001,
                "host": "none",
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)


@pytest.mark.asyncio
async def test_write_registers(server, mcp, client):
    """Test write_registers tool."""
    result = await client.call_tool(
        "write_registers",
        {
            "host": server.host,
            "port": server.port,
            "address": 40001,
            "data": [565],
            "unit": 1,
        },
    )
    assert len(result.content) == 1
    assert "succedeed" in result.content[0].text

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "write_registers",
            {
                "host": server.host,
                "port": server.port,
                "address": 41001,
                "data": [565],
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "write_registers",
            {
                "host": "none",
                "port": server.port,
                "address": 40001,
                "data": [565],
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)


@pytest.mark.asyncio
async def test_read_write_registers(server, mcp, client):
    """Test read_write_registers tool."""
    result = await client.call_tool(
        "read_write_registers",
        {
            "read_address": 40010,
            "read_count": 1,
            "write_address": 40010,
            "write_data": [11],
            "host": server.host,
            "port": server.port,
            "unit": 1,
        },
    )
    assert len(result.content) == 1
    assert result.content[0].text == "11"

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "read_write_registers",
            {
                "read_address": 40010,
                "read_count": 1,
                "write_address": 40010,
                "write_data": [11],
                "host": "none",
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)


@pytest.mark.asyncio
async def test_mask_write_register(server, mcp, client):
    """Test mask_write_register tool."""
    result = await client.call_tool(
        "mask_write_register",
        {
            "host": server.host,
            "port": server.port,
            "address": 40001,
            "and_mask": 0xFFFF,
            "or_mask": 0x0000,
            "unit": 1,
        },
    )
    assert len(result.content) == 1
    assert "succedeed" in result.content[0].text

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "mask_write_register",
            {
                "host": "none",
                "port": server.port,
                "address": 40001,
                "and_mask": 0xFFFF,
                "or_mask": 0x0000,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)


@pytest.mark.asyncio
async def test_read_file_record(client, monkeypatch):
    """Test read_file_record tool."""
    response = MagicMock()
    response.isError.return_value = False
    response.records = [
        FileRecord(
            file_number=1,
            record_number=0,
            record_data=b"\x00\x64\x00\xc8\x01\x2c",
        )
    ]

    modbus = AsyncMock()
    modbus.read_file_record.return_value = response

    connection = MagicMock()
    connection.__aenter__ = AsyncMock(return_value=modbus)
    connection.__aexit__ = AsyncMock(return_value=None)

    monkeypatch.setattr(
        "modbus_mcp.server.AsyncModbusTcpClient",
        MagicMock(return_value=connection),
    )

    result = await client.call_tool(
        "read_file_record",
        {
            "file_number": 1,
            "record_number": 0,
            "count": 3,
            "host": "127.0.0.1",
            "port": 5020,
            "unit": 1,
        },
    )
    assert len(result.content) == 1
    assert result.content[0].text == "100,200,300"

    args, kwargs = modbus.read_file_record.call_args
    assert kwargs["device_id"] == 1
    assert len(args[0]) == 1
    assert args[0][0].file_number == 1
    assert args[0][0].record_number == 0
    assert args[0][0].record_length == 3

    response.isError.return_value = True

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "read_file_record",
            {
                "file_number": 1,
                "record_number": 0,
                "count": 3,
            },
        )
    assert "Error calling tool" in str(e.value)


@pytest.mark.asyncio
async def test_write_file_record(client, monkeypatch):
    """Test write_file_record tool."""
    response = MagicMock()
    response.isError.return_value = False

    modbus = AsyncMock()
    modbus.write_file_record.return_value = response

    connection = MagicMock()
    connection.__aenter__ = AsyncMock(return_value=modbus)
    connection.__aexit__ = AsyncMock(return_value=None)

    monkeypatch.setattr(
        "modbus_mcp.server.AsyncModbusTcpClient",
        MagicMock(return_value=connection),
    )

    result = await client.call_tool(
        "write_file_record",
        {
            "file_number": 1,
            "record_number": 0,
            "data": [100, 200, 300],
            "host": "127.0.0.1",
            "port": 5020,
            "unit": 1,
        },
    )
    assert len(result.content) == 1
    assert "succeeded" in result.content[0].text

    args, kwargs = modbus.write_file_record.call_args
    assert kwargs["device_id"] == 1
    assert len(args[0]) == 1
    assert args[0][0].file_number == 1
    assert args[0][0].record_number == 0
    assert args[0][0].record_length == 3
    assert args[0][0].record_data == b"\x00\x64\x00\xc8\x01\x2c"

    response.isError.return_value = True

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "write_file_record",
            {
                "file_number": 1,
                "record_number": 0,
                "data": [100, 200, 300],
            },
        )
    assert "Error calling tool" in str(e.value)


@pytest.mark.asyncio
async def test_read_information(server, mcp, client):
    """Test read_information tool."""
    result = await client.call_tool(
        "read_information",
        {
            "code": 1,
            "object_id": 0,
            "host": server.host,
            "port": server.port,
            "unit": 1,
        },
    )
    assert len(result.content) == 1
    assert "Test Vendor" in result.content[0].text

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "read_information",
            {
                "code": 1,
                "object_id": 0,
                "host": "none",
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)


@pytest.mark.asyncio
async def test_read_exception(server, mcp, client):
    """Test read_exception tool."""
    result = await client.call_tool(
        "read_exception",
        {
            "host": server.host,
            "port": server.port,
            "unit": 1,
        },
    )
    assert len(result.content) == 1
    assert result.content[0].text

    with pytest.raises(ToolError) as e:
        await client.call_tool(
            "read_exception",
            {
                "host": "none",
                "port": server.port,
                "unit": 1,
            },
        )
    assert "Error calling tool" in str(e.value)


@pytest.mark.asyncio
async def test_help_prompt(mcp, client):
    """Test help prompt."""
    result = await client.get_prompt("modbus_help", {})
    assert len(result.messages) == 5


@pytest.mark.asyncio
async def test_error_prompt(mcp, client):
    """Test error prompt."""
    result = await client.get_prompt("modbus_error", {"error": "Could not read data"})
    assert len(result.messages) == 2

    result = await client.get_prompt("modbus_error", {"error": ""})
    assert len(result.messages) == 0


@pytest.mark.asyncio
async def test_health_check(mcp):
    response = await mcp.health_check(
        Request(
            {
                "type": "http",
                "method": "GET",
                "path": "/health",
                "headers": [],
            }
        )
    )
    assert response.status_code == 200
