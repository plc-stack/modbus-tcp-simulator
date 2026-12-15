# Read the test values from the simulator. Tested with pymodbus 3.16.3.
#   pip install pymodbus==3.16.3
#   python examples/read.py
import struct
from pymodbus.client import ModbusTcpClient

client = ModbusTcpClient("127.0.0.1", port=5020)
print("connected:", client.connect())

hr = client.read_holding_registers(0, count=3, device_id=1).registers
print("holding registers 0..2:", hr)
print("float from registers 1-2:", struct.unpack(">f", struct.pack(">HH", hr[1], hr[2]))[0])
print("coils 0..1:", client.read_coils(0, count=2, device_id=1).bits[:2])
print("input register 0:", client.read_input_registers(0, count=1, device_id=1).registers)
client.close()
