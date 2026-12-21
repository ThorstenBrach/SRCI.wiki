# TCP/IP bridge (SRCI_SERVER_BRIDGE_TCP_IP)

The PLC forwards SRCI telegrams between a client on a PC – the
[Python client](https://github.com/ThorstenBrach/SRCI_CLIENT_PY) or the
[C++ client](https://github.com/ThorstenBrach/SRCI_CLIENT_CPP) – and a robot on PROFINET. The whole
SRCI logic – RobotTask, commands, sequences – runs in the client; the PLC only copies bytes. The
bridge does not know which client it serves, so everything on this page applies to both. The repository
contains a ready-to-use example for **TwinCAT 3** and one for **CODESYS V3.5**.

```
Client (Python or C++)                 PLC (bridge)                              Robot controller
  SrciClient + TcpTransport  --TCP-->  FB_SrciTcpIpBridge  --PROFINET outputs-->  SRCI server
  (cycle 10 ms)              <--TCP--                      <--PROFINET inputs---
```

Protocol (the one `TcpTransport` of both clients uses):

- The PLC is the TCP server, the PC the client. One client at a time; a new client replaces the old one.
- Raw SRCI telegrams without framing, with fixed lengths (e.g. 256/256 bytes).
- Lockstep: the client sends one telegram, the PLC answers with exactly one. The PLC never sends on its own.

## Contents

| Path | Content |
|---|---|
| [`TwinCAT/`](https://github.com/ThorstenBrach/SRCI_SERVER_BRIDGE_TCP_IP/blob/main/TwinCAT) | TwinCAT 3 solution `SRCI_TcpIp_Bridge.sln`: PLC project with `FB_SrciTcpIpBridge`, `GVL_Bridge`, `MAIN`, and the I/O configuration used with a JAKA MiniCobo (EL6631 PROFINET controller, GSDML of JAKA, modules `SRCI_256_R2P` / `SRCI_256_P2R`) |
| [`Codesys/SRCI_TcpIp_Bridge.project`](https://github.com/ThorstenBrach/SRCI_SERVER_BRIDGE_TCP_IP/blob/main/Codesys/SRCI_TcpIp_Bridge.project) | CODESYS V3.5 project (created with SP22 Patch 2): `FB_SrciTcpIpBridge` with the method `FB_exit` (library SysSocket), `GVL_Bridge`, `PLC_PRG` |

## FB_SrciTcpIpBridge

Both versions have the same interface:

```
GVL_Bridge.Bridge( Enable            := TRUE,
                   LocalHost         := '',      // '' = all network adapters
                   LocalPort         := 5000,
                   LengthPlcToRob    := 256,     // = PROFINET module size = TcpTransport(..., 256, 256)
                   LengthRobToPlc    := 256,
                   AnswerDelayCycles := 0,
                   RobotOutData      := GVL_Bridge.RobotOutData,   // PROFINET outputs to the robot
                   RobotInData       := GVL_Bridge.RobotInData );  // PROFINET inputs from the robot
```

| Situation | Behaviour |
|---|---|
| Request complete (`LengthPlcToRob` bytes, also in several TCP parts) | copied to `RobotOutData`, answer with `RobotInData` (`LengthRobToPlc` bytes) |
| `AnswerDelayCycles = 0` (default) | the answer holds the inputs of the cycle in which the request was complete |
| `AnswerDelayCycles = n` | the answer is sent n PLC cycles later, after the outputs went out over PROFINET: newer inputs, longer round trip |
| The client reconnects (e.g. after a timeout) | the new client replaces the old one, also after a half-open connection (cable break) |
| Client disconnects | the last telegram stays in the outputs. Its LifeSign no longer changes, so the RC leaves the state INITIALIZED (LifeSign timeout), as with a stopped PLC |
| `Enable = FALSE` | client and server port are closed |
| Start / download | TwinCAT: `FB_SocketCloseAll` closes sockets left open (`CloseAllOnStart`). CODESYS: `FB_exit` closes the sockets, `SO_REUSEADDR` allows to open the port again at once |

Diagnosis: `Listening`, `Connected`, `Connections`, `Telegrams`, `Interval` (time between two
requests = real cycle time of the client), `MaxInterval` (largest gap since the connection – check it
against the LifeSign timeout), `Error`, `ErrorID`, `ErrorStep`. `ErrorID`: TwinCAT Tc2_TcpIp
code, CODESYS runtime error code (CmpErrors, e.g. 16#207 address in use); 16#FFFD buffers too
small for the telegram lengths, 16#FFFE invalid step.

## TwinCAT 3

1. Open `TwinCAT/SRCI_TcpIp_Bridge.sln` and choose your target system.
2. **PROFINET:** the example contains the configuration of a JAKA MiniCobo (EL6631, slot 11
   `SRCI_256_R2P`, slot 12 `SRCI_256_P2R`). For another robot add it with its GSDML as PROFINET
   device and link `GVL_Bridge.RobotInData` with the input module of the SRCI telegrams,
   `RobotOutData` with the output module.
   - If the GSDML splits the telegram into several modules (e.g. 4 × 64 bytes), link the array
     sections one by one in the order of the telegram.
   - The lengths in `MAIN` must match the module size; the client uses the same lengths.
3. **Task:** the example runs with 10 ms (tested with the JAKA, PROFINET cycle 8 ms).
   `FB_SocketReceive`/`FB_SocketSend` need at least one cycle each, so a request takes 2 to 3 PLC
   cycles; a shorter task (1 to 2 ms) gives shorter round trips.
4. **Network:** TF6310 uses the TCP/IP stack of Windows / TwinCAT BSD. The client connects through a
   normal network adapter, not through the PROFINET adapter. Allow the incoming TCP port 5000 in
   the firewall.
5. **License:** TF6310 (TCP/IP); a trial license is enough for tests.

Libraries: Tc2_Standard, Tc2_System, Tc2_TcpIp (the SRCI RobotLibrary is not needed).

## CODESYS V3.5

1. Open `Codesys/SRCI_TcpIp_Bridge.project` (CODESYS V3.5 SP22 Patch 2 or newer) and select your
   device (*Update device* – e.g. CODESYS Control Win / RTE / for Linux, or a PLC with CODESYS
   runtime). To use the bridge in an existing project, copy `FB_SrciTcpIpBridge` (folder `Bridge`)
   and `GVL_Bridge` into it.
2. **Libraries** (already in the project): **SysSocket** (`SysSocket Implementation`) for the
   socket functions and **SysTypes2 Interfaces** for `RTS_IEC_HANDLE` / `RTS_IEC_RESULT` – SysSocket
   uses it internally but does not publish its types. Standard (`LEN`, `TON`) is part of every
   project.
3. **Task:** call `PLC_PRG` in a cyclic task (e.g. 2 to 10 ms) – the same task that is the bus
   cycle task of the PROFINET controller, so the telegram goes out in the cycle in which it was
   received. The sockets are non-blocking: a request and its answer usually take one PLC cycle.
4. **PROFINET:** add *Ethernet → PROFINET IO Controller* and the robot from its GSDML (device
   repository) with the modules of the SRCI telegrams. In the *I/O Mapping* of the modules map the
   channel of the input module to `GVL_Bridge.RobotInData` and the output module to
   `GVL_Bridge.RobotOutData` (*Map to existing variable*). If the module data are shown as
   single bytes, map them element by element in the order of the telegram.
5. **Network:** the client connects to an IP address of the controller on a normal network adapter;
   allow TCP port 5000 in the firewall of the controller.

## Python side

```python
from srci.api import SrciClient
from srci.fb import MC_EnableRobotFB, MC_GroupResetFB, MC_MoveAxesAbsoluteFB
from srci.transport import TcpTransport

transport = TcpTransport("192.168.2.10", 5000, 256, 256, response_timeout=0.1)
with SrciClient(transport) as client:
    # Python is not real-time (scheduler, GC) and some RCs pause their LifeSign: some reserve
    client.program.ParCfg.Com.LifeSignTimeOut = 500
    client.wait_initialized()
    client.execute(MC_GroupResetFB())
    enable = client.enable(MC_EnableRobotFB())
    move = MC_MoveAxesAbsoluteFB()
    move.ParCmd.JointPosition.J1 = 10.0
    client.execute(move)
    client.disable(enable)
```

## C++ side

```cpp
TcpOptions options;
options.response_timeout = 0.1;                            // [s] for one answer of the bridge
TcpTransport transport("192.168.2.10", 5000, 256, 256, options);
SrciClient client(transport);
client.program().ParCfg.Com.LifeSignTimeOut = 500;         // a PC is not real-time: some reserve
client.wait_initialized();
client.execute<MC_GroupResetFB>();
auto& enable = client.create<MC_EnableRobotFB>();
client.enable(enable);
MC_MoveAxesAbsoluteFB move;
move.ParCmd.JointPosition.J1 = 10.0F;
client.execute(move);
client.disable(enable);
```

## Testing the connection

`transport.statistics` shows the round-trip times on the side of the client, `MaxInterval` the side of
the PLC. Without a robot you can test the connection with an echo: declare `RobotInData` /
`RobotOutData` without I/O link and add `RobotInData := RobotOutData` in the program – the client then
receives its own telegram.

## Status

| Example | Status |
|---|---|
| TwinCAT 3 | runs with a JAKA MiniCobo (SRCI 1.1, profile Core), with the Python and the C++ client |
| CODESYS | project for CODESYS V3.5 SP22 with the library SysSocket (non-blocking sockets via `SysSockIoctl(SOCKET_FIONBIO)`); **not tested with a robot yet** – please report your results |

## Safety

SRCI is not a safety interface, and a client on a PC runs without real time. Emergency stop, safeguards and
safe speeds belong to the safety controller of the robot or the safety PLC. If the client stops, the
bridge stops forwarding; the RC detects it by the LifeSign and leaves the initialization. Whether
it also stops the motion is defined by the manufacturer – check it before the first test with a
real robot.

## License

MIT, see [LICENSE](https://github.com/ThorstenBrach/SRCI_SERVER_BRIDGE_TCP_IP/blob/main/LICENSE). The software is based on the SRCI technology of PROFIBUS and PROFINET
International (PI) but is not an official publication of PI. It is provided without any guarantee;
any use is at your own risk.

---

[![Donate with PayPal](https://raw.githubusercontent.com/stefan-niedermann/paypal-donate-button/master/paypal-donate-button.png)](https://www.paypal.com/donate/?hosted_button_id=ERN6VH9WA95J6)

Source code and projects: [SRCI_SERVER_BRIDGE_TCP_IP](https://github.com/ThorstenBrach/SRCI_SERVER_BRIDGE_TCP_IP).
