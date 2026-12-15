# Modbus TCP simulator

A generic Modbus TCP server in one Docker container, with preset values for testing Modbus clients. It uses the open-source [modbus-server](https://github.com/cybcon/modbus-server) image, version 2.3.0, exactly as PLCstack tested it.

It is a protocol simulator. It does not imitate any PLC brand or model.

## Requirements

- Docker with the `docker compose` command. The test used Docker 24.0.7 (Docker Desktop) and Compose v2.23.3 on macOS, arm64.
- Port 5020 free on 127.0.0.1.

## Start

```sh
docker compose up -d
```

The server is ready when its log shows these lines (`docker compose logs`):

```
Starting Modbus Server, v2.3.0
Persistence disabled in configuration
Loaded registers from configuration file
Starting Modbus TCP server on 0.0.0.0:5020
Server listening.
```

Modbus TCP is then on `127.0.0.1:5020`. The test clients used unit ID (slave ID) 1.

## Read a value

There is no tested copy-paste command for this package yet. In the test, two clients ran in their own containers on the same Docker network as the server: Telegraf 1.40.4 and libmodbus 3.1.11. Reading from the host through port 5020 was not tested.

Settings that worked with both clients: unit ID 1, 0-based addresses as in the table below, float in word order ABCD (high word first).

What libmodbus 3.1.11 read in the test:

```
coil0=1 coil1=0
di0=1
hr0=1234 hr1=0x42F6 hr2=0xE979 float_hr1_2(ABCD)=123.456001
ir0=4321
```

Telegraf 1.40.4 read the same values (`float_hr1_2=123.45600128173828,hr0=1234u`).

### Read from your machine (tested)

```sh
pip install pymodbus==3.16.3
python examples/read.py
```

Output on 2026-12-15, Linux x86_64, Docker 29, Python 3.13:

```
connected: True
holding registers 0..2: [1234, 17142, 59769]
float from registers 1-2: 123.45600128173828
coils 0..1: [True, False]
input register 0: [4321]
```

## Register map

The values come from `config/modbus_server.json`, the file used in the test. JSON has no comments, so each value is explained here.

Addresses are 0-based Modbus addresses, as a client sends them. The JSON key is one higher (see "Known issues").

| Modbus address | Area | Type | Value | JSON key | Note |
|---|---|---|---|---|---|
| 0 | Coil | Boolean (1 bit) | true (1) | `coils` "1" | A bit that is on. |
| 1 | Coil | Boolean (1 bit) | false (0) | `coils` "2" | A bit that is off. |
| 0 | Discrete input | Boolean (1 bit) | true (1) | `discreteInput` "1" | Read-only bit. |
| 0 | Holding register | 16-bit unsigned integer | 1234 | `holdingRegister` "1" | One register. |
| 1 and 2 | Holding registers | 32-bit float, IEEE 754, word order ABCD | 123.456 (0x42F6, 0xE979) | `holdingRegister` "2", "3" | High word first. Clients read 123.456001. |
| 0 | Input register | 16-bit unsigned integer | 4321 | `inputRegister` "1" | Read-only register. |
| 10 | Holding register | 16-bit unsigned integer | 0 | not in the file | Free register. The test wrote 42 here and both clients read 42 back. |

The tested file has no 32-bit integer and no text value, so this map has none.

## Known issues

**Every JSON key is served one address lower than written.** A value under key N is served at Modbus address N-1. The value under key "0" cannot be read at any address. The upstream README calls keys "the register number" and shows examples with key "0"; it does not mention an offset.

With keys starting at "0", both test clients read shifted values, for example:

```
hr0=17142 hr1=0xE979 hr2=0x0000
```

17142 is 0x42F6, the value written under key "1".

Workaround: add 1 to every key. To serve a value at Modbus address 0, write it under key "1". The file in this repository already does this.

## What was tested

- Date: 2026-12-15.
- Image: `oitc/modbus-server:2.3.0@sha256:32bfe144512e1f070cf7e7e2513cdcb774d74db142ee5dbad45b21d6d705ab97`. The server logs `Starting Modbus Server, v2.3.0`. Inside the image: pymodbus 3.12.1.
- Host: macOS 14.1.2, arm64, Docker 24.0.7 (Docker Desktop), Compose v2.23.3-desktop.2. No emulation: the image has an arm64 variant.
- Clients: Telegraf 1.40.4 and libmodbus 3.1.11, each in a container on an internal Docker network with the server.

Steps:

| Step | Result |
|---|---|
| Start the pinned image with this config file | Passed, after adding 1 to every key |
| Read all values with two clients | Passed. Both clients read the same values |
| Write holding register 10 = 42, read it back | Passed. Both clients read 42 |
| A value that changes over time | Not available. The server serves fixed values |
| Restart the container | Configured values came back. The written value went back to 0 |

A separate run with persistence turned on and a named volume on `/data` kept a written value across a restart. This package ships with persistence off, as in the main test.

Second check, 2026-12-15, on Linux x86_64 with Docker 29: the setup in this repository was started as it is here, with port 5020 published on 127.0.0.1, and `examples/read.py` read the values above from the host with pymodbus 3.16.3. Note that the image is built on pymodbus, so this client is not independent of the server.

## Not tested

- The published port `127.0.0.1:5020` and `examples/read.py` were checked on Linux x86_64 and on macOS arm64 (see above). The restart policy `unless-stopped` was not tested (the first test used `"no"`).
- Reading or writing from the host, or from any client other than Telegraf 1.40.4 and libmodbus 3.1.11.
- Other CPU architectures (for example amd64), other operating systems, other Docker versions.
- Other image versions.
- UDP mode, TLS, the metrics endpoint, and persistence in this package.
- 32-bit integers, other word orders, other function codes than those used in the test.
- Long runs, many clients, load.

## Stop

```sh
docker compose down
```

## Links

- Test results on PLCstack: https://plcstack.com/tools/modbus-server/
- More simulators: https://plcstack.com/simulators/

## Credit and licence

The simulator itself is the [modbus-server](https://github.com/cybcon/modbus-server) project. Its Docker image is `oitc/modbus-server`. It is released under the MIT licence: see [its LICENSE file](https://github.com/cybcon/modbus-server/blob/main/LICENSE).

The files in this repository (compose file, config, README) are by PLCstack, under the MIT licence in `LICENSE`. The Docker image is not part of this repository and is not covered by that licence. See `NOTICE`.
