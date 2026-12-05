import struct

from fastmcp import FastMCP
from fastmcp.prompts import Message
from fastmcp.resources import ResourceTemplate
from pymodbus.client import AsyncModbusTcpClient
from pymodbus.pdu.file_message import FileRecord
from starlette.requests import Request
from starlette.responses import JSONResponse

from modbus_mcp.settings import Settings
from modbus_mcp.utils import get_device

_READ_FN = {
    0: ("read_coils", 1),
    1: ("read_discrete_inputs", 10001),
    3: ("read_input_registers", 30001),
    4: ("read_holding_registers", 40001),
}

_WRITE_FN = {0: ("write_coils", 1), 4: ("write_registers", 40001)}


class ModbusMCP(FastMCP):
    def __init__(self, **kwargs):
        self.settings = Settings()

        auth = None
        if self.settings.auth.domain and self.settings.auth.url:
            from fastmcp.server.auth.providers.workos import AuthKitProvider

            auth = AuthKitProvider(
                authkit_domain=self.settings.auth.domain,
                base_url=self.settings.auth.url,
            )

        super().__init__(
            name="Modbus MCP Server",
            auth=auth,
            **kwargs,
        )

        self.add_template(
            ResourceTemplate.from_function(
                fn=self.read_registers,
                uri_template="tcp://{host}:{port}/{address}{?count,unit}",
            )
        )

        self.tool(
            self.read_coils,
            annotations={
                "title": "Read Coils",
                "readOnlyHint": True,
                "openWorldHint": True,
            },
        )

        self.tool(
            self.read_discrete_inputs,
            annotations={
                "title": "Read Discrete Inputs",
                "readOnlyHint": True,
                "openWorldHint": True,
            },
        )

        self.tool(
            self.read_registers,
            annotations={
                "title": "Read Registers",
                "readOnlyHint": True,
                "openWorldHint": True,
            },
        )

        self.tool(
            self.write_coil,
            annotations={
                "title": "Write Coil",
                "readOnlyHint": False,
                "openWorldHint": True,
            },
        )

        self.tool(
            self.write_coils,
            annotations={
                "title": "Write Coils",
                "readOnlyHint": False,
                "openWorldHint": True,
            },
        )

        self.tool(
            self.write_register,
            annotations={
                "title": "Write Register",
                "readOnlyHint": False,
                "openWorldHint": True,
            },
        )

        self.tool(
            self.write_registers,
            annotations={
                "title": "Write Registers",
                "readOnlyHint": False,
                "openWorldHint": True,
            },
        )

        self.tool(
            self.read_write_registers,
            annotations={
                "title": "Read Write Registers",
                "readOnlyHint": False,
                "openWorldHint": True,
            },
        )

        self.tool(
            self.mask_write_register,
            annotations={
                "title": "Mask Write Register",
                "readOnlyHint": False,
                "openWorldHint": True,
            },
        )

        self.tool(
            self.read_file_record,
            annotations={
                "title": "Read File Record",
                "readOnlyHint": True,
                "openWorldHint": True,
            },
        )

        self.tool(
            self.write_file_record,
            annotations={
                "title": "Write File Record",
                "readOnlyHint": False,
                "openWorldHint": True,
            },
        )

        self.tool(
            self.read_information,
            annotations={
                "title": "Read Information",
                "readOnlyHint": True,
                "openWorldHint": True,
            },
        )

        self.tool(
            self.read_exception,
            annotations={
                "title": "Read Exception Status",
                "readOnlyHint": True,
                "openWorldHint": True,
            },
        )

        self.prompt(self.modbus_error, name="modbus_error", tags={"modbus", "error"})
        self.prompt(self.modbus_help, name="modbus_help", tags={"modbus", "help"})

        self.custom_route("/health", methods=["GET"])(self.health_check)

    async def read_coils(
        self,
        address: int = 1,
        count: int = 1,
        name: str | None = None,
        host: str | None = None,
        port: int | None = None,
        unit: int | None = None,
    ) -> str:
        """Reads one or more coils on a remote unit."""
        try:
            host, port, unit = get_device(self.settings, name, host, port, unit)
            async with AsyncModbusTcpClient(host, port=port) as client:
                res = await client.read_coils(
                    address=address - 1,
                    count=count,
                    device_id=unit,
                )
                if res.isError():
                    raise RuntimeError(
                        f"Could not read {address} ({count}) from {host}:{port}"
                    )
                out = getattr(res, "bits", [])
                return (
                    ",".join(str(x) for x in out[:count]) if count > 1 else str(out[0])
                )
        except Exception as e:
            raise RuntimeError(f"{e}") from e

    async def read_discrete_inputs(
        self,
        address: int = 10001,
        count: int = 1,
        name: str | None = None,
        host: str | None = None,
        port: int | None = None,
        unit: int | None = None,
    ) -> str:
        """Reads one or more discrete inputs on a remote unit."""
        try:
            host, port, unit = get_device(self.settings, name, host, port, unit)
            async with AsyncModbusTcpClient(host, port=port) as client:
                res = await client.read_discrete_inputs(
                    address=address - 10001,
                    count=count,
                    device_id=unit,
                )
                if res.isError():
                    raise RuntimeError(
                        f"Could not read {address} ({count}) from {host}:{port}"
                    )
                out = getattr(res, "bits", [])
                return (
                    ",".join(str(x) for x in out[:count]) if count > 1 else str(out[0])
                )
        except Exception as e:
            raise RuntimeError(f"{e}") from e

    async def read_registers(
        self,
        address: int = 40001,
        count: int = 1,
        name: str | None = None,
        host: str | None = None,
        port: int | None = None,
        unit: int | None = None,
    ) -> str:
        """Reads the contents of one or more registers on a remote unit."""
        try:
            host, port, unit = get_device(self.settings, name, host, port, unit)
            async with AsyncModbusTcpClient(host, port=port) as client:
                func, offset = _READ_FN[address // 10000]
                method = getattr(client, func)
                res = await method(address - offset, count=count, device_id=unit)
                if res.isError():
                    raise RuntimeError(
                        f"Could not read {address} ({count}) from {host}:{port}"
                    )
                out = getattr(res, "registers", []) or getattr(res, "bits", [])
                return ",".join(str(x) for x in out) if count > 1 else str(out[0])
        except Exception as e:
            raise RuntimeError(f"{e}") from e

    async def write_coil(
        self,
        data: bool | int,
        address: int = 1,
        name: str | None = None,
        host: str | None = None,
        port: int | None = None,
        unit: int | None = None,
    ) -> str:
        """Writes data to a single coil on a remote unit."""
        try:
            host, port, unit = get_device(self.settings, name, host, port, unit)
            async with AsyncModbusTcpClient(host, port=port) as client:
                res = await client.write_coil(
                    address=address - 1,
                    value=data,
                    device_id=unit,
                )
                if res.isError():
                    raise RuntimeError(f"Could not write to {address} on {host}:{port}")
                return f"Write to {address} on {host}:{port} has succedeed"
        except Exception as e:
            raise RuntimeError(f"{e}") from e

    async def write_coils(
        self,
        data: list[bool | int],
        address: int = 1,
        name: str | None = None,
        host: str | None = None,
        port: int | None = None,
        unit: int | None = None,
    ) -> str:
        """Writes data to one or more coils on a remote unit."""
        try:
            host, port, unit = get_device(self.settings, name, host, port, unit)
            async with AsyncModbusTcpClient(host, port=port) as client:
                res = await client.write_coils(
                    address=address - 1,
                    values=data,
                    device_id=unit,
                )
                if res.isError():
                    raise RuntimeError(f"Could not write to {address} on {host}:{port}")
                return f"Write to {address} on {host}:{port} has succedeed"
        except Exception as e:
            raise RuntimeError(f"{e}") from e

    async def write_register(
        self,
        data: int,
        address: int = 40001,
        name: str | None = None,
        host: str | None = None,
        port: int | None = None,
        unit: int | None = None,
    ) -> str:
        """Writes data to a single register on a remote unit."""
        try:
            host, port, unit = get_device(self.settings, name, host, port, unit)
            async with AsyncModbusTcpClient(host, port=port) as client:
                res = await client.write_register(
                    address=address - 40001,
                    value=data,
                    device_id=unit,
                )
                if res.isError():
                    raise RuntimeError(f"Could not write to {address} on {host}:{port}")
                return f"Write to {address} on {host}:{port} has succedeed"
        except Exception as e:
            raise RuntimeError(f"{e}") from e

    async def write_registers(
        self,
        data: list[int],
        address: int = 40001,
        name: str | None = None,
        host: str | None = None,
        port: int | None = None,
        unit: int | None = None,
    ) -> str:
        """Writes data to one or more registers on a remote unit."""
        try:
            host, port, unit = get_device(self.settings, name, host, port, unit)
            async with AsyncModbusTcpClient(host, port=port) as client:
                func, offset = _WRITE_FN[address // 10000]
                method = getattr(client, func)
                res = await method(address - offset, data, device_id=unit)
                if res.isError():
                    raise RuntimeError(f"Could not write to {address} on {host}:{port}")
                return f"Write to {address} on {host}:{port} has succedeed"
        except Exception as e:
            raise RuntimeError(f"{e}") from e

    async def read_write_registers(
        self,
        read_address: int,
        read_count: int,
        write_address: int,
        write_data: list[int],
        name: str | None = None,
        host: str | None = None,
        port: int | None = None,
        unit: int | None = None,
    ) -> str:
        """Reads and writes data from/to one or more registers on a remote unit."""
        try:
            host, port, unit = get_device(self.settings, name, host, port, unit)
            async with AsyncModbusTcpClient(host, port=port) as client:
                res = await client.readwrite_registers(
                    read_address=read_address - _READ_FN[read_address // 10000][1],
                    read_count=read_count,
                    write_address=write_address - _READ_FN[write_address // 10000][1],
                    values=write_data,
                    device_id=unit,
                )
                out = getattr(res, "registers", []) or getattr(res, "bits", [])
                return ",".join(str(x) for x in out) if read_count > 1 else str(out[0])
        except Exception as e:
            raise RuntimeError(
                f"Could not read/write from/to {host}:{port} ({e})"
            ) from e

    async def mask_write_register(
        self,
        address: int = 40001,
        and_mask: int = 0xFFFF,
        or_mask: int = 0x0000,
        name: str | None = None,
        host: str | None = None,
        port: int | None = None,
        unit: int | None = None,
    ) -> str:
        """Mask writes data to a specified register."""
        try:
            host, port, unit = get_device(self.settings, name, host, port, unit)
            async with AsyncModbusTcpClient(host, port=port) as client:
                res = await client.mask_write_register(
                    address=(address - 40001),
                    and_mask=and_mask,
                    or_mask=or_mask,
                    device_id=unit,
                )
                if res.isError():
                    raise RuntimeError(
                        f"Could not mask write to {address} on {host}:{port}"
                    )
                return f"Mask write to {address} on {host}:{port} has succedeed"
        except Exception as e:
            raise RuntimeError(f"{e}") from e

    async def read_file_record(
        self,
        file_number: int = 1,
        record_number: int = 0,
        count: int = 1,
        name: str | None = None,
        host: str | None = None,
        port: int | None = None,
        unit: int | None = None,
    ) -> str:
        """Reads one or more 16-bit words from a file record on a remote unit."""
        try:
            host, port, unit = get_device(self.settings, name, host, port, unit)
            record = FileRecord(
                file_number=file_number,
                record_number=record_number,
                record_length=count * 2,
            )
            async with AsyncModbusTcpClient(host, port=port) as client:
                res = await client.read_file_record([record], device_id=unit)
                if res.isError():
                    raise RuntimeError(
                        f"Could not read file {file_number}, "
                        f"record {record_number} from {host}:{port}"
                    )
                data = res.records[0].record_data
                out = struct.unpack(f">{len(data) // 2}H", data)
                return ",".join(str(x) for x in out)
        except Exception as e:
            raise RuntimeError(f"{e}") from e

    async def write_file_record(
        self,
        data: list[int],
        file_number: int = 1,
        record_number: int = 0,
        name: str | None = None,
        host: str | None = None,
        port: int | None = None,
        unit: int | None = None,
    ) -> str:
        """Writes one or more 16-bit words to a file record on a remote unit."""
        try:
            host, port, unit = get_device(self.settings, name, host, port, unit)
            record = FileRecord(
                file_number=file_number,
                record_number=record_number,
                record_data=struct.pack(f">{len(data)}H", *data),
            )
            async with AsyncModbusTcpClient(host, port=port) as client:
                res = await client.write_file_record([record], device_id=unit)
                if res.isError():
                    raise RuntimeError(
                        f"Could not write file {file_number}, "
                        f"record {record_number} on {host}:{port}"
                    )
                return (
                    f"Write to file {file_number}, record {record_number} "
                    f"on {host}:{port} has succeeded"
                )
        except Exception as e:
            raise RuntimeError(f"{e}") from e

    async def read_information(
        self,
        code: int = 1,
        object_id: int = 0,
        name: str | None = None,
        host: str | None = None,
        port: int | None = None,
        unit: int | None = None,
    ) -> str:
        """Reads device information from a remote unit."""
        try:
            host, port, unit = get_device(self.settings, name, host, port, unit)
            async with AsyncModbusTcpClient(host, port=port) as client:
                res = await client.read_device_information(
                    read_code=code,
                    object_id=object_id,
                    device_id=unit,
                )
                return str(res.information)
        except Exception as e:
            raise RuntimeError(
                f"Could not read {object_id} ({code}) from {host}:{port}"
            ) from e

    async def read_exception(
        self,
        name: str | None = None,
        host: str | None = None,
        port: int | None = None,
        unit: int | None = None,
    ) -> str:
        """Reads exception status from a remote unit."""
        try:
            host, port, unit = get_device(self.settings, name, host, port, unit)
            async with AsyncModbusTcpClient(host, port=port) as client:
                res = await client.read_exception_status(device_id=unit)
                return str(res)
        except Exception as e:
            raise RuntimeError(f"Could not read from {host}:{port}") from e

    def modbus_help(self) -> list[Message]:
        """Provides examples of how to use the Modbus MCP server."""
        return [
            Message("Here are examples of how to read and write registers:"),
            Message("Please read the value of register 40001 on 127.0.0.1:502."),
            Message("Set register 40005 to 123 on host 192.168.1.10, unit 3."),
            Message("Write [1, 2, 3] to holding registers starting at address 40010."),
            Message("What is the status of input register 30010 on 10.0.0.5?"),
        ]

    def modbus_error(self, error: str | None = None) -> list[Message]:
        """Asks the user how to handle an error."""
        return (
            [
                Message(f"ERROR: {error!r}"),
                Message("Would you like to retry, change parameters, or abort?"),
            ]
            if error
            else []
        )

    async def health_check(self, request: Request) -> JSONResponse:
        return JSONResponse({"status": "ok"})
