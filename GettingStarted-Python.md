# Getting started: Python

The Python client `srci` contains the same function blocks as the PLC library, with the same
names, parameters and outputs. A script uses them like a PLC program would, but sequentially:
set the inputs, start the block, wait for the result.

> [!WARNING]
> The robot moves. Make sure that the working area is clear and that the safety functions of the
> robot work before you start a motion. Python is not a real-time system and SRCI is not a safety
> interface.

## What you need

| | |
|---|---|
| Python | 3.12 or newer, Windows or Linux; no further packages |
| Package | `srci-client` (import `srci`) from [SRCI_CLIENT_PY](https://github.com/ThorstenBrach/SRCI_CLIENT_PY) |
| Connection | a PLC as TCP/IP bridge to the fieldbus of the robot ([SRCI_SERVER_BRIDGE_TCP_IP](https://github.com/ThorstenBrach/SRCI_SERVER_BRIDGE_TCP_IP), TwinCAT or CODESYS), or a robot that offers SRCI directly over TCP |

## 1. Install

Download the wheel of the latest [release](https://github.com/ThorstenBrach/SRCI_CLIENT_PY/releases)
and install it, or install from a clone of the repository:

```bash
pip install srci_client-<version>-py3-none-any.whl
# or
git clone https://github.com/ThorstenBrach/SRCI_CLIENT_PY
pip install -e SRCI_CLIENT_PY
```

## 2. The connection

Python talks to the robot through a **transport** that exchanges one telegram per cycle. With a
PLC bridge, the PLC is the TCP server; it copies each telegram of Python to the fieldbus outputs of
the robot and answers with the inputs:

```
Python (srci)  --TCP-->  PLC bridge  --PROFINET-->  robot controller
```

```python
from srci.transport import TcpTransport

transport = TcpTransport("192.168.2.10", 5000, 256, 256)   # host, port, length out, length in
```

The two lengths are the telegram lengths in both directions; they must match the configuration
of the bridge and of the robot. See [Python API](Python-API#transports) for the options.

## 3. The first script

```python
from srci.api import SrciClient
from srci.fb import MC_EnableRobotFB, MC_GroupResetFB, MC_MoveAxesAbsoluteFB, MC_ReadActualPositionFB
from srci.transport import TcpTransport

with SrciClient(TcpTransport("192.168.2.10", 5000, 256, 256)) as client:
    client.program.ParCfg.Com.LifeSignTimeOut = 500    # [ms], configure before the first wait
    client.wait_initialized(timeout=15.0)             # connect: RobotTask Initialized

    client.execute(MC_GroupResetFB())                 # acknowledge pending errors
    enable = client.enable(MC_EnableRobotFB())        # drives on (stays on until disable)

    position = client.execute(MC_ReadActualPositionFB()).OutCmd.ActualJointPosition
    move = MC_MoveAxesAbsoluteFB()
    move.ParCmd.JointPosition = position             # start from the current position ...
    move.ParCmd.JointPosition.J1 += 10.0              # ... and turn joint 1 by 10°
    move.ParCmd.VelocityRate = 10.0                   # [%] of the reference velocity
    client.execute(move, timeout=60.0)                # returns when the robot is there

    client.disable(enable)                            # drives off
```

What happens:

- `SrciClient` creates a `RobotProgram` (the RobotTask with its data) and runs it in a background
  thread every 10 ms – like a PLC task. Your script never has to call the blocks itself.
- `wait_initialized` starts the cycle and waits until the connection is set up.
- `execute` gives a rising edge on `Execute`, waits for `Done` and resets `Execute`. If the block
  ends with `Error` or `CommandAborted`, it raises `CommandError` (with the `ErrorID`).
- `enable` / `disable` do the same for blocks with an `Enable` input.

## 4. Several moves and blending

`execute` waits until a move is done, so the robot stops after each move. To blend moves into a
continuous path, send them in advance with `start` and wait afterwards with `wait_done` – one
instance per move:

```python
moves = []
for target in targets:                                 # Cartesian positions
    m = MC_MoveLinearAbsoluteFB()
    m.ParCmd.Position = target
    m.ParCmd.BlendingMode = BlendingMode.MAX_CORNER_DEVIATION
    m.ParCmd.BlendingParameter[0] = 20.0               # [mm]
    moves.append(m)
moves[-1].ParCmd.BlendingMode = BlendingMode.EXACT_STOP

for m in moves:
    client.start(m)                                    # all moves into the buffer of the robot
for m in moves:
    client.wait_done(m, timeout=60.0)
```

While a block runs you can do other things: the cycle keeps going in the background, and you can
read its outputs (`m.Busy`, `m.Active`, `m.Done`) at any time.

## 5. Errors and stopping

```python
try:
    client.execute(move, timeout=60.0)
except CommandError as e:
    print(e)                                           # MC_MoveAxesAbsoluteFB: error (ErrorID 16#8D37)
    client.execute(MC_GroupStopFB(), timeout=5.0, check=False)
```

Stop the robot with [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB) when your script ends because of an exception or Ctrl+C.
`check=False` returns the block instead of raising, if you want to look at its outputs yourself.
All waiting calls have a `timeout` and raise `WaitTimeoutError` when it expires.

## 6. Messages and log

The messages of the robot arrive in `client.program.axes_group.MessageLog`
(see [Diagnostics](Concepts-Diagnostics)). To get the log of the library and the messages of the
robot in Python `logging`:

```python
import logging
from srci.api import RobotProgram, SrciClient
from srci.logging_bridge import PythonLogger, forward_rc_messages
from srci.types import Severity

logging.basicConfig(level=logging.INFO)
logger = PythonLogger()                                     # loggers "srci.plc" and "srci.rc"
program = RobotProgram(256, 256, external_logger=logger, log_level=Severity.INFO)
forward_rc_messages(program.axes_group, logger)
client = SrciClient(TcpTransport("192.168.2.10", 5000, 256, 256), program)
```

`Severity.DEBUG` logs every telegram and costs cycle time – use it only to find a problem.

## 7. A PLC-like program

If you prefer the cyclic style of a PLC, add blocks to the program and set their inputs yourself;
they are called in every cycle until you remove them:

```python
enable = client.add(MC_EnableRobotFB(), Enable=True)        # called in every cycle from now on
client.run_until(lambda: enable.Enabled or enable.Error, timeout=10.0)
# ... your program ...
client.set(enable, Enable=False)                             # inputs are set between two cycles
client.run_until(lambda: not enable.Busy, timeout=10.0)
client.remove(enable)
```

For a program without a background thread, `srci.runtime.Runner` runs any program with a transport
in a loop, and `RobotProgram.step(in_bytes) -> out_bytes` executes exactly one cycle without any
transport. See [Python API](Python-API).

## Examples

The repository contains complete examples in the folder
[examples](https://github.com/ThorstenBrach/SRCI_CLIENT_PY/tree/main/examples): a quickstart with
joint moves and a blended rectangle, a tour through every function of the Core profile, and the
first steps with a real robot behind a TwinCAT bridge.

For a graphical teach pendant built on this library see
[SRCI_CLIENT_PY_HMI](https://github.com/ThorstenBrach/SRCI_CLIENT_PY_HMI).
