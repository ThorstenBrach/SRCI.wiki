# Python API

The package `srci` (distribution `srci-client`) is a port of the PLC library. The function blocks
and data types are the same as in Structured Text; on top there are a few Python classes that run
the blocks cyclically and let a sequential script wait for results. For a first script see
[Getting started: Python](GettingStarted-Python).

## Packages

| Package | Content |
|---|---|
| `srci.fb` | all function blocks, e.g. `from srci.fb import MC_MoveLinearAbsoluteFB` |
| `srci.types` | all structures, enumerations, constants and library parameters |
| `srci.functions` | the [functions](Reference-Functions) of the library |
| `srci.api` | `SrciClient`, `RobotProgram`, `CommandError`, `WaitTimeoutError` |
| `srci.transport` | the transports and their errors |
| `srci.runtime` | `Runner` (cycle loop), `CycleMonitor` / `CycleStatistics` |
| `srci.logging_bridge` | `PythonLogger`, `forward_rc_messages` – log to Python `logging` |
| `srci` | `configure(...)` / `parameters()` for the [library parameters](Reference-Constants#parameters), `__version__` |

The function blocks are ordinary objects with the inputs and outputs as attributes; calling an
instance executes one cycle of the block, exactly as in the PLC. Where the PLC would silently
cut a value or a buffer, the Python port raises an exception instead (see [Exceptions](#exceptions)).

## SrciClient

Runs a `RobotProgram` cyclically in a background thread and offers waiting calls for a script.
The cycle thread starts with the first waiting call, so the configuration (`client.program.ParCfg`)
can be changed before.

```python
SrciClient(transport, program=None, *, cycle_time=0.01)
```

| Method | Block type | What it does |
|---|---|---|
| `wait_initialized(timeout=10.0)` | – | waits until the RobotTask is initialized and commands are possible; `CommandError` if the RobotTask fails |
| `execute(fb, timeout=30.0, *, check=True, **inputs)` | Execute | sets `inputs`, rising edge on `Execute`, waits for `Done`, resets `Execute`, removes the block; returns the block |
| `start(fb, **inputs)` | Execute | only the rising edge; the block keeps running |
| `wait_done(fb, timeout=30.0, *, check=True)` | Execute | the second half of `execute` for a block given to `start` |
| `enable(fb, timeout=10.0, *, check=True, **inputs)` | Enable | sets `Enable` and waits until the block works (`Enabled`, `Valid`, `Active` or `Done`) |
| `disable(fb, timeout=10.0)` | Enable | resets `Enable`, waits until the block is no longer busy, removes it |
| `add(fb, **inputs)` | any | calls the block in every cycle from now on |
| `set(fb, **inputs)` | any | sets several inputs together between two cycles |
| `remove(fb)` | any | the block is no longer called |
| `run(cycles=1)`, `idle(seconds)` | – | wait for a number of cycles / a time while the cycle goes on |
| `run_until(condition, timeout=10.0)` | – | waits until `condition()` is true (checked after every cycle); returns the number of cycles |
| `close()` | – | stops the cycle and closes the transport (also at the end of `with`) |

`check=True` raises `CommandError` when a block ends with `Error` or `CommandAborted`; the
exception carries the block and its `error_id`. Every waiting call raises `WaitTimeoutError` after
its timeout; `execute` / `wait_done` reset `Execute` before (the command may still run on the
robot controller). Exceptions of the cycle thread, e.g. a programming error, are raised in the
script at the next call.

Properties: `program` (the `RobotProgram`), `transport`, `runner`, `cycle` (number of cycles).

## RobotProgram

The "PLC program" around [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB): the RobotTask,
its data and the command blocks, called once per cycle – first the blocks in the order they were
added, then the RobotTask.

```python
RobotProgram(send_size=256, recv_size=256, *, robot_name="Robot1", axes_group_id=0,
             ParCfg=None, external_logger=None, log_level=Severity.INFO)
```

| Attribute | Content |
|---|---|
| `ParCfg` | configuration of the RobotTask (`RobotTaskParCfg`), read at the start of the connection |
| `robot_task` | the `MC_RobotTaskFB` instance (`Initialized`, `Synchronized`, `Error`, ...) |
| `axes_group` | the `AxesGroup` shared by all blocks (`State.RobotData`, `MessageLog`, ...) |
| `tools`, `frames`, `loads`, `work_areas` | the arrays the RobotTask keeps in step with the robot |
| `sw_limits`, `default_dynamics`, `reference_dynamics`, `user_data` | further synchronized data |
| `message_log`, `system_log` | messages of the robot, log of the library |
| `initialized`, `commands_enabled`, `error` | state of the connection |

Methods: `add(fb, **inputs)`, `remove(fb)`, `blocks`, and `step(robot_in_data) -> bytes` – one
cycle without any transport: the telegram of the robot in, the telegram to the robot out.

## Runner

`srci.runtime.Runner(transport, program, cycle_time=0.01)` is the cycle loop that `SrciClient`
uses: in every cycle it exchanges the telegram with the transport and then calls
`program.cycle(ctx)`. Use it directly for a PLC-like program without waiting calls.

```python
from srci.api import RobotProgram
from srci.runtime import Runner

program = RobotProgram(256, 256)
move = program.add(MC_MoveAxesAbsoluteFB())

with Runner(transport, program, cycle_time=0.01):     # runs in a background thread
    ...                                               # set inputs with runner.call(fn)
```

- `step()` one cycle, `run(cycles=None)` in the calling thread, `start()` / `stop()` in a
  background thread (also as context manager).
- `call(fn)` / `call_soon(fn)` execute a function in the cycle thread between two cycles – the safe
  way to change inputs while the runner is running.
- If the transport fails, the program keeps running with the last received telegram (like
  fieldbus inputs that keep their value); the LifeSign supervision of the RobotTask detects a
  lasting loss.
- `runner.monitor.statistics` holds cycle times, overruns and jitter.

## Transports

| Class | Use |
|---|---|
| `TcpTransport(host, port, send_size, recv_size, *, response_timeout=0.1, connect_timeout=1.0, reconnect=None)` | PLC bridge or robot over TCP: raw telegrams without framing, one answer per request |
| `LoopbackTransport(handler, send_size, recv_size)` | in-process: `handler(out) -> in`, e.g. a simulator |
| `FaultInjectingTransport(inner, FaultPlan(...))` | tests: lost answers, disconnects, bit errors, stale answers |
| `Transport` | base class for your own transport: implement `connect()`, `close()`, `_exchange(out) -> bytes` |

`TcpTransport` reconnects by itself at the next cycle after an error, with an increasing pause
between attempts (`ReconnectPolicy`). A late answer closes the connection, because without
framing it would be taken for the answer of the next request. `transport.statistics` counts
exchanges, timeouts and errors and keeps the round-trip times.

Errors: `TransportError` with `TransportConnectError`, `TransportTimeoutError`,
`TransportClosedError` and `TransportProtocolError`.

## Exceptions

| Exception | Raised when |
|---|---|
| `SrciError` | base class of all exceptions of the package |
| `CommandError` | a block ended with `Error` or `CommandAborted` (`.block`, `.error_id`) |
| `WaitTimeoutError` | a waiting call of `SrciClient` timed out (also a `TimeoutError`) |
| `ValueRangeError` | a value does not fit its IEC data type |
| `PayloadOverflowError`, `PayloadUnderflowError` | a command or response does not fit its buffer (the PLC library would silently cut it) |
| `TransportError` and subclasses | see [Transports](#transports) |

## Logging

`PythonLogger` writes the log of the library to the logger `srci.plc` and the messages of the
robot to `srci.rc`; `srci.runtime` reports lost and restored communication. See
[Getting started: Python](GettingStarted-Python#6-messages-and-log).

## Differences to the PLC

- No `AT %I*`: the transport delivers the telegram; `RobotProgram` passes it to the RobotTask.
- No central call to write: `SrciClient` / `RobotProgram` call the blocks; you only add them.
- Library parameters are set with `srci.configure(...)` before the first block is created.
- Python is not real-time: keep the cycle time well below the LifeSign timeout of the robot and
  choose a generous `LifeSignTimeOut` (e.g. 500 ms).
