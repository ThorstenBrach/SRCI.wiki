# Getting started: C++

The C++ client contains the same function blocks as the PLC library, with the same names,
parameters and outputs. A program uses them like a PLC program would, but sequentially: set the
inputs, start the block, wait for the result. It suits applications that are written in C++ anyway,
for example a machine control on an industrial PC, an image processing system or a test bench.

> [!WARNING]
> The robot moves. Make sure that the working area is clear and that the safety functions of the
> robot work before you start a motion. A PC is not a real-time system and SRCI is not a safety
> interface.

## What you need

| | |
|---|---|
| Compiler | C++17: Visual Studio 2022 or newer, GCC or Clang; Windows or Linux |
| Build tool | CMake 3.16 or newer (part of the Visual Studio workload *Desktop development with C++*) |
| Library | [SRCI_CLIENT_CPP](https://github.com/ThorstenBrach/SRCI_CLIENT_CPP), as source code or as ready-made package; no further dependencies |
| Connection | a PLC as TCP/IP bridge to the fieldbus of the robot ([SRCI_SERVER_BRIDGE_TCP_IP](https://github.com/ThorstenBrach/SRCI_SERVER_BRIDGE_TCP_IP), TwinCAT or CODESYS), or a robot that offers SRCI directly over TCP |

## 1. Install

There are two ways into your project. Both end with the CMake target `srci::client`, so your
program is the same in both cases.

![cl_cpp_install](images/figures/cl_cpp_install.svg)

| | Source code with `FetchContent` | Ready-made package |
|---|---|---|
| You need | internet access or a clone of the repository | the archive of the release |
| Compilers | every C++17 compiler | Windows: Visual Studio 2022 or newer; Linux: GCC, Ubuntu 22.04 or newer |
| First build | compiles the library once (takes a while) | only your program |
| Library parameters (`TOOL_MAX`, ...) | can be changed | fixed to the defaults |
| Choose it when | you want one build for all platforms, or other parameters | you want to start quickly, or need the DLL |

### Source code: FetchContent

CMake downloads the library and builds it together with your program. This is the complete
`CMakeLists.txt`:

```cmake
cmake_minimum_required(VERSION 3.16)
project(my_robot_program LANGUAGES CXX)

include(FetchContent)
FetchContent_Declare(srci_client
    GIT_REPOSITORY https://github.com/ThorstenBrach/SRCI_CLIENT_CPP.git
    GIT_TAG v1.5.8.1)
FetchContent_MakeAvailable(srci_client)

add_executable(my_robot_program main.cpp)
target_link_libraries(my_robot_program PRIVATE srci::client)
```

Without internet access add the repository as a submodule or copy and replace the
`FetchContent` lines by `add_subdirectory(SRCI_CLIENT_CPP)`.

### Ready-made package: find_package

Every [release](https://github.com/ThorstenBrach/SRCI_CLIENT_CPP/releases) has a package for
Windows and one for Linux. It contains the headers, a static and a shared library and the CMake
configuration:

| Package | Compiler | Content |
|---|---|---|
| `srci_client-1.5.8.1-win-x64.zip` | Visual Studio 2022 or newer, runtime `/MD` or `/MDd` | `.lib` and `.dll`, Release and Debug |
| `srci_client-1.5.8.1-linux-x64.tar.gz` | GCC, Ubuntu 22.04 or newer | `.a` and `.so`, Release |

Unpack it, then use it in your `CMakeLists.txt`:

```cmake
find_package(srci_client REQUIRED)

add_executable(my_robot_program main.cpp)
target_link_libraries(my_robot_program PRIVATE srci::client)   # or srci::client_shared (DLL / .so)
```

Tell CMake where the package is when you configure the project:

```bash
cmake -S . -B build -DCMAKE_PREFIX_PATH=C:/srci_client-1.5.8.1-win-x64
cmake --build build --config Release
```

- With `srci::client` (static) your program is one file. With `srci::client_shared` the DLL
  (folder `bin` of the package) must be next to the program.
- The packages are built with the default [library parameters](Reference-Constants#parameters) and
  must not be used with other values. For other values, compilers or platforms use the source code.

A complete project to copy is
[examples/use_package](https://github.com/ThorstenBrach/SRCI_CLIENT_CPP/tree/main/examples/use_package).

## 2. The connection

The program talks to the robot through a **transport** that exchanges one telegram per cycle. With a
PLC bridge, the PLC is the TCP server; it copies each telegram of the program to the fieldbus
outputs of the robot and answers with the inputs:

```
C++ (srci)  --TCP-->  PLC bridge  --PROFINET-->  robot controller
```

```cpp
TcpTransport transport("192.168.2.10", 5000, 256, 256);   // host, port, length out, length in
```

The two lengths are the telegram lengths in both directions; they must match the configuration
of the bridge and of the robot. See [C++ API](Cpp-API#transports) for the options.

## 3. The first program

```cpp
#include <cstdio>
#include <exception>

#include "srci/api.hpp"   // SrciClient, TcpTransport
#include "srci/fb.hpp"    // all function blocks

using namespace srci;

int main() {
    try {
        TcpTransport transport("192.168.2.10", 5000, 256, 256);
        SrciClient client(transport);
        client.program().ParCfg.Com.LifeSignTimeOut = 500;  // [ms], configure before the first wait
        client.wait_initialized(15.0);                      // connect: RobotTask Initialized

        client.execute<MC_GroupResetFB>();                  // acknowledge pending errors
        auto& enable = client.create<MC_EnableRobotFB>();
        client.enable(enable);                              // drives on (stays on until disable)

        MC_ReadActualPositionFB position;
        client.execute(position);

        MC_MoveAxesAbsoluteFB move;
        move.ParCmd.JointPosition = position.OutCmd.ActualJointPosition;  // from the current position ...
        move.ParCmd.JointPosition.J1 += 10.0F;              // ... turn joint 1 by 10 degrees
        move.ParCmd.VelocityRate = 10.0F;                   // [%] of the reference velocity
        client.execute(move, 60.0);                         // returns when the robot is there

        client.disable(enable);                             // drives off
    } catch (const std::exception& e) {
        std::printf("ERROR: %s\n", e.what());
        return 1;
    }
    return 0;
}
```

What happens:

- `SrciClient` creates a `RobotProgram` (the RobotTask with its data) and runs it in a background
  thread every 10 ms – like a PLC task. Your program never has to call the blocks itself.
- `wait_initialized` starts the cycle and waits until the connection is set up.
- `execute` gives a rising edge on `Execute`, waits for `Done` and resets `Execute`. If the block
  ends with `Error` or `CommandAborted`, it throws `CommandError` (with the `ErrorID`).
- `enable` / `disable` do the same for blocks with an `Enable` input.
- `execute<MC_GroupResetFB>()` is the short form for a block without parameters.

![cl_cpp_threads](images/figures/cl_cpp_threads.svg)

## 4. Two rules for the background thread

Because the cycle runs in its own thread, two rules apply that a PLC program does not need:

1. **A block that stays in the program must stay alive.** After `execute`, `wait_done` and `disable`
   the block is out of the program, so a local variable is fine. After `start`, `enable` and `add`
   the cycle keeps calling it. Create such a block with `client.create<FB>()`: it belongs to the
   client and lives as long as the client.
2. **Access a running block between two cycles.** Read or change a block that is still in the
   program, and the data of the robot, inside `client.call([&] { ... })`. After `execute`,
   `wait_done` and `disable` you can read the outputs directly.

```cpp
auto& jog = client.create<MC_GroupJogFB>();                 // rule 1: belongs to the client
jog.ParCmd.Mode = JogMode::JOG_TOOL;
client.enable(jog);
client.call([&] { jog.ParCmd.Control.Z_J3_Pos = true; });   // rule 2: between two cycles
client.idle(1.0);
client.call([&] { jog.ParCmd.Control.Z_J3_Pos = false; });
client.disable(jog);
```

## 5. Several moves and blending

`execute` waits until a move is done, so the robot stops after each move. To blend moves into a
continuous path, send them in advance with `start` and wait afterwards with `wait_done` – one
instance per move:

```cpp
std::vector<MC_MoveLinearAbsoluteFB*> moves;
for (const RobotCartesianPosition& position : targets) {    // Cartesian positions
    auto& m = client.create<MC_MoveLinearAbsoluteFB>();
    m.ParCmd.Position = position;
    m.ParCmd.BlendingMode = BlendingMode::MAX_CORNER_DEVIATION;
    m.ParCmd.BlendingParameter[0] = 20.0F;                  // [mm]
    moves.push_back(&m);
}
moves.back()->ParCmd.BlendingMode = BlendingMode::EXACT_STOP;

for (auto* m : moves) client.start(*m);                     // all moves into the buffer of the robot
for (auto* m : moves) client.wait_done(*m, 60.0);
```

While a block runs you can do other things: the cycle keeps going in the background.

Blocks made with `create` are released together with the client. A program that runs for a long time
should create its blocks once and use them again, instead of creating new ones in every cycle of the
machine.

## 6. Errors and stopping

```cpp
try {
    client.execute(move, 60.0);
} catch (const CommandError& e) {
    std::printf("%s\n", e.what());   // MC_MoveAxesAbsoluteFB: error (ErrorID 16#8D37)
    client.execute<MC_GroupStopFB>(5.0, false);
}
```

Stop the robot with [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB) when your program ends because of an exception. The third
argument `check = false` returns instead of throwing, if you want to look at the outputs
yourself. All waiting calls have a timeout in seconds and throw `WaitTimeoutError` when it
expires. Ctrl+C ends a C++ program at once, without exception and without destructors; if the
robot shall be stopped then, install a signal handler that sets a flag and check it in your
program.

## 7. Messages and log

The messages of the robot arrive in the message buffer (see [Diagnostics](Concepts-Diagnostics)):

```cpp
client.call([&] {
    const auto& log = client.program().axes_group.MessageLog;
    for (int i = 0; i < log.MessagesEntries; ++i) {         // newest first
        std::printf("%s\n", ALARM_MESSAGE_TO_STRING(log.Messages[i]).c_str());
    }
});
```

(`#include "srci/functions/Convert/TO_STRING/ALARM_MESSAGE_TO_STRING.hpp"`.) To get the log of the
library while the program runs, connect your own logger, see
[Logging in C++](Concepts-Diagnostics#logging-in-c).

## 8. A PLC-like program

If you prefer the cyclic style of a PLC, add blocks to the program and set their inputs yourself;
they are called in every cycle until you remove them:

```cpp
auto& enable = client.create<MC_EnableRobotFB>();
client.add(enable);                                         // called in every cycle from now on
client.call([&] { enable.Enable = true; });                 // inputs are set between two cycles
client.run_until([&] { return enable.Enabled || enable.Error; }, 10.0);
// ... your program ...
client.call([&] { enable.Enable = false; });
client.run_until([&] { return !enable.Busy; }, 10.0);
client.remove(enable);
```

For a program without a background thread, `RobotProgram::step(in, out)` executes exactly one cycle
without any transport, e.g. in the cyclic task of a real-time system. See [C++ API](Cpp-API).

## Examples

The repository contains complete examples in the folder
[examples](https://github.com/ThorstenBrach/SRCI_CLIENT_CPP/tree/main/examples):

| Example | What it shows |
|---|---|
| [quickstart](https://github.com/ThorstenBrach/SRCI_CLIENT_CPP/tree/main/examples/quickstart) | the compact template: switch on, joint moves, a rectangle with blended corners, switch off |
| [use_package](https://github.com/ThorstenBrach/SRCI_CLIENT_CPP/tree/main/examples/use_package) | an independent project with the ready-made package and the DLL; the robot does not move |
| [core_profile](https://github.com/ThorstenBrach/SRCI_CLIENT_CPP/tree/main/examples/core_profile) | every function of the Core profile, explained step by step |
| [jaka_minicobo](https://github.com/ThorstenBrach/SRCI_CLIENT_CPP/tree/main/examples/jaka_minicobo) | the first steps with a real robot behind a TwinCAT bridge |

## Typical mistakes

| Symptom | Cause | Remedy |
|---|---|---|
| The program crashes some time after `start` or `enable` | the block was a local variable and is gone, but the cycle still calls it | create it with `client.create<FB>()` |
| An output changes while you read it, or an input is taken over only in part | a running block was accessed without `call` | `client.call([&] { ... })` |
| The program hangs in `run_until` or `call` | the function inside calls the client again | only read and write variables inside |
| Strange compiler errors at `ERROR` or `DELETE` on Windows | `windows.h` defines macros with these names | include the SRCI headers first, or define `NOGDI` and `#undef DELETE` |
| The program does not start, a DLL is missing | `srci::client_shared` without the DLL next to the program | copy the DLL (see *use_package*) or link `srci::client` |
| Wrong values or a crash with the ready-made package | library parameters were changed for your program only | use the package with the default parameters, or build from source |

## See also

[C++ API](Cpp-API) · [Function block behavior](Concepts-FunctionBlockBehavior) ·
[TCP/IP bridge](Bridge-TcpIp) · [Versions](Reference-Versions)
