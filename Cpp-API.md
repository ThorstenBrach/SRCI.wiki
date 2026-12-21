# C++ API

The C++ client is generated from the PLC library. The function blocks and data types are the same
as in Structured Text; on top there are a few classes that run the blocks cyclically and let a
sequential program wait for results. For a first program see
[Getting started: C++](GettingStarted-Cpp).

## Headers

Everything is in the namespace `srci`.

| Header | Content |
|---|---|
| `srci/api.hpp` | `SrciClient`, `RobotProgram`, `CommandError`, `WaitTimeoutError`; includes the transports |
| `srci/fb.hpp` | all function blocks (`MC_...FB`); every block also has its own header, e.g. `srci/fb/BasicMove/MC_MoveLinearAbsolute/MC_MoveLinearAbsoluteFB.hpp` |
| `srci/structs.hpp`, `srci/enums.hpp` | all structures and enumerations |
| `srci/constants.hpp`, `srci/parameters.hpp` | constants and [library parameters](Reference-Constants#parameters) |
| `srci/functions/...` | the [functions](Reference-Functions) of the library, one header each |
| `srci/transport.hpp` | the transports and their errors |

The function blocks are ordinary objects with the inputs and outputs as members; calling an
instance (`block()`) executes one cycle of the block, exactly as in the PLC. The CMake targets are
`srci::client` (static library) and `srci::client_shared` (DLL / `.so`).

## SrciClient

Runs a `RobotProgram` cyclically in a background thread and offers waiting calls for a sequential
program. The cycle thread starts with the first waiting call, so the configuration
(`client.program().ParCfg`) can be changed before.

![cl_cpp_threads](images/figures/cl_cpp_threads.svg)

<!-- cpp: no check -->
```cpp
explicit SrciClient(Transport& transport, double cycle_time = 0.01);   // cycle time in seconds
```

The transport must live longer than the client: declare it first. All times are in seconds.

| Method | Block type | What it does |
|---|---|---|
| `wait_initialized(timeout = 10.0)` | – | waits until the RobotTask is initialized and commands are possible; `CommandError` if the RobotTask fails |
| `create<FB>()` | any | a new block that belongs to the client and lives as long as it; returns a reference |
| `execute(fb, timeout = 30.0, check = true)` | Execute | rising edge on `Execute`, waits for `Done`, resets `Execute`, removes the block; returns the block |
| `execute<FB>(timeout = 30.0, check = true)` | Execute | the same with a new block, for commands without parameters |
| `start(fb)` | Execute | only the rising edge; the block keeps running |
| `wait_done(fb, timeout = 30.0, check = true)` | Execute | the second half of `execute` for a block given to `start` |
| `enable(fb, timeout = 10.0, check = true)` | Enable | sets `Enable` and waits until the block works (`Enabled`, `Valid`, `Active` or `Done`) |
| `disable(fb, timeout = 10.0)` | Enable | resets `Enable`, waits until the block is no longer busy, removes it |
| `add(fb)` | any | calls the block in every cycle from now on |
| `remove(fb)` | any | the block is no longer called |
| `call(fn)` | – | executes `fn` between two cycles: set several inputs together, copy outputs |
| `run(cycles = 1)`, `idle(seconds)` | – | wait for a number of cycles / a time while the cycle goes on |
| `run_until(condition, timeout = 10.0)` | – | waits until `condition()` is true (checked after every cycle); returns the number of cycles |
| `close()` | – | stops the cycle and closes the transport (also done by the destructor) |

`check = true` throws `CommandError` when a block ends with `Error` or `CommandAborted`. Every
waiting call throws `WaitTimeoutError` after its timeout; `execute` / `wait_done` reset `Execute`
before (the command may still run on the robot controller).

Access: `program()` (the `RobotProgram`), `transport()`, `cycle()` (number of cycles),
`communication_error()` (text of the last failed exchange, empty if the last one was successful).

**Lifetime and threads.** A block that is still in the program after the call (`start`, `enable`,
`add`) must live until it is removed; `create` takes care of that. While it is in the program, the
cycle thread writes its outputs: read or change it in `call`. The functions given to `call` and
`run_until` run while the cycle waits, so keep them short and do not call the client inside.

## RobotProgram

The "PLC program" around [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB): the RobotTask,
its data and the command blocks, called once per cycle – first the blocks in the order they were
added, then the RobotTask.

<!-- cpp: no check -->
```cpp
explicit RobotProgram(std::size_t send_size = 256, std::size_t recv_size = 256, const char* robot_name = "Robot1");
```

| Member | Content |
|---|---|
| `ParCfg` | configuration of the RobotTask (`RobotTaskParCfg`), read at the start of the connection |
| `robot_task` | the `MC_RobotTaskFB` instance (`Initialized`, `Synchronized`, `Error`, ...) |
| `axes_group` | the `AxesGroup` shared by all blocks (`State.RobotData`, `MessageLog`, ...) |
| `tools`, `frames`, `loads`, `work_areas` | the arrays the RobotTask keeps in step with the robot |
| `sw_limits`, `default_dynamics`, `reference_dynamics`, `user_data` | further synchronized data |
| `message_log`, `system_log` | messages of the robot, log of the library (newest entry first) |
| `external_logger`, `log_level` | your own logger and its level; set both before the first block is added |
| `initialized()`, `commands_enabled()` | state of the connection |

Methods: `add(fb)`, `remove(fb)`, `contains(fb)`, and `step(robot_in_data, robot_out_data)` – one cycle
without any transport: the telegram of the robot in, the telegram to the robot out.

```cpp
auto program = std::make_unique<RobotProgram>(256, 256);    // large: not on the stack
std::vector<std::uint8_t> in(256), out(256);

for (int cycle = 0; cycle < 1000; ++cycle) {
    // read the telegram of the robot into "in" ...
    program->step(in.data(), out.data());                   // blocks, then the RobotTask
    // ... write "out" to the robot, wait for the next cycle
}
```

This is the way to use the library in your own cyclic task, for example in a real-time system or
together with a PROFINET stack in the same program.

## Transports

| Class | Use |
|---|---|
| `TcpTransport(host, port, send_size, recv_size, options)` | PLC bridge or robot over TCP: raw telegrams without framing, one answer per request |
| `LoopbackTransport(handler, send_size, recv_size)` | in-process: `handler(out, in)` fills `in` with the answer to `out`, e.g. your own simulation |
| `Transport` | base class for your own transport: implement `do_exchange(out, in)`, if needed also `connect()` and `close()` |

`TcpOptions`:

| Member | Default | Meaning |
|---|---|---|
| `response_timeout` | 0.1 s | time for one complete answer |
| `connect_timeout` | 1.0 s | time to open the connection |
| `reconnect` | `true` | connect again after an error |
| `reconnect_initial`, `reconnect_max` | 0.1 s, 2.0 s | pause after a failed attempt, doubled every time up to the maximum |
| `check_extra_bytes` | `true` | more bytes than one telegram are an error |

`TcpTransport` reconnects by itself at the next cycle after an error. A late answer closes the
connection, because without framing it would be taken for the answer of the next request.
`transport.statistics` counts exchanges, timeouts and errors and keeps the round-trip times.

If an exchange fails, the program keeps running with the last received telegram (like fieldbus
inputs that keep their value); the LifeSign supervision of the RobotTask detects a lasting loss.

A transport of your own, e.g. for a fieldbus card:

```cpp
class MyFieldbus : public Transport {
public:
    MyFieldbus() : Transport(256, 256) {}

protected:
    void do_exchange(const std::uint8_t* out, std::uint8_t* in) override {
        // write send_size bytes from "out" to the outputs, read recv_size bytes of the inputs into "in";
        // throw a TransportError if that fails
    }
};
```

An OPC UA transport is only available in the [Python client](Python-API#transports).

## Exceptions

| Exception | Thrown when |
|---|---|
| `SrciError` | base class of the errors of `SrciClient` (a `std::runtime_error`) |
| `CommandError` | a block ended with `Error` or `CommandAborted` (`block`: name of the block, `error_id`) |
| `WaitTimeoutError` | a waiting call of `SrciClient` timed out |
| `TransportError` | base class of the transport errors: `TransportConnectError`, `TransportTimeoutError`, `TransportClosedError`, `TransportProtocolError` |

`SrciClient` catches the transport errors in its cycle; you see them in `communication_error()` and
in the text of a `WaitTimeoutError`. You only have to catch them if you call a transport yourself.

## Data types

| Structured Text | C++ |
|---|---|
| `BOOL`, `INT`, `REAL`, ... | the same names in `srci`, e.g. `srci::REAL` = `float`, see [Elementary data types](Reference-ElementaryDataTypes) |
| enumeration `BlendingMode.EXACT_STOP` | `BlendingMode::EXACT_STOP` (`enum class`) |
| structure | `struct` with the same members, start values and memory layout as in the PLC |
| `ARRAY[a..b] OF T` | `ARRAY<a, b, T>`: index `a` to `b` as in the PLC, `fill(value)` sets all elements |
| `STRING(n)` | `STRING<n>`: assign a text, read it with `c_str()`; longer texts are cut as in the PLC |

Like in the PLC, an array index is not checked. For debugging define `SRCI_CHECK_BOUNDS` for the
library and your program; an index outside the bounds is then limited to them.

## Differences to the PLC

- No `AT %I*`: the transport delivers the telegram; `RobotProgram` passes it to the RobotTask.
- No central call to write: `SrciClient` / `RobotProgram` call the blocks; you only add them.
- Library parameters are CMake variables, e.g. `-DSRCI_TOOL_MAX=20`, because they change the size of
  the data types (see [Constants and library parameters](Reference-Constants#parameters)).
- A PC is not real-time: keep the cycle time well below the LifeSign timeout of the robot and
  choose a generous `LifeSignTimeOut` (e.g. 500 ms).

## Differences to the Python client

| | C++ | Python |
|---|---|---|
| Inputs of a block | set them before the call | also as keyword: `client.execute(fb, Name=value)` |
| Values out of range | the compiler converts them, as far as the type allows | `ValueRangeError` |
| Blocks that keep running | `client.create<FB>()` | every object, Python keeps it alive |
| Access while running | in `client.call(...)` | reading an output directly is safe; several inputs together with `client.set(...)` |
| Log | your own `IMessageLogger` | also with the module `logging` |
| Transports | TCP, loopback, your own | also OPC UA and fault injection for tests |
