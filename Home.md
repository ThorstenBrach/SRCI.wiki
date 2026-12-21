# SRCI Robot Library

<p align="center"><img src="images/SRCI_Logo.png" width="260" alt="SRCI"></p>

The **Standard Robot Command Interface (SRCI)** lets a machine controller command an industrial or
collaborative robot through one vendor-neutral interface. Instead of learning the programming
language of every robot brand, you program the robot from your own application: a PLC program in
TwinCAT or CODESYS, a Python script or a C++ program. The robot controller runs a small interpreter from its
vendor that receives the commands and executes them.

This wiki is the **user manual of the SRCI Robot Library**. It covers all three implementations:

| | PLC library | Python client | C++ client |
|---|---|---|---|
| Runs in | TwinCAT 3, CODESYS V3 | Python 3.12 or newer, any operating system | C++17 on Windows and Linux (Visual Studio, GCC, Clang) |
| Package | `RobotLibrary` (PLC library) | `srci-client` (`import srci`) | `srci_client` (CMake target `srci::client`), as source code or ready-made package |
| Program style | function blocks called in the PLC task | the same function blocks, called by a cyclic runner or with `SrciClient.execute(...)` | as in Python: `SrciClient::execute(...)`, or cycle by cycle in your own task |
| Connection to the robot | fieldbus (e.g. PROFINET) | TCP/IP to a PLC bridge, or directly to a robot that speaks SRCI over TCP | the same as Python |

All three use the **same function blocks with the same names, parameters and data types**, so every
page of this wiki applies to all of them. Where they differ, the page shows the variants.

This manual is valid for the SRCI specification V1.5.9, the PLC library `RobotLibrary` 1.5.8.0 and the
Python client `srci-client` 1.5.8 and the C++ client 1.5.8.1 (the first three digits are the same, see
[Versions](Reference-Versions)).

> [!NOTE]
> **New in 1.5.8:** motion blocks start with `ConfigMode` `SAME` and `TurnMode` `FREE` (the
> defaults of the specification), changes of `ProcessingMode` while a command runs are reported,
> and the safe referencing flags are in `UserData`. Check the
> [behaviour changes](Reference-Versions#changes-of-behaviour-you-may-notice) before you update.

## Reading paths

Pick the path that fits your role; each step builds on the one before.

| PLC programmer | Python or C++ developer | Commissioning engineer |
|---|---|---|
| 1. [Architecture](Concepts-Architecture) | 1. [Architecture](Concepts-Architecture) | 1. [Profiles](Concepts-Profiles) and your [robot vendor](Introduction-RobotVendors) |
| 2. [Getting started: TwinCAT](GettingStarted-TwinCAT) or [CODESYS](GettingStarted-CODESYS) | 2. Getting started: [Python](GettingStarted-Python) or [C++](GettingStarted-Cpp) | 2. [Commissioning](Guide-Commissioning) |
| 3. [Function block behavior](Concepts-FunctionBlockBehavior) | 3. [Python API](Python-API) or [C++ API](Cpp-API) | 3. [RobotTask and initialization](Concepts-RobotTask) |
| 4. [Sequences](Concepts-Sequences) and [Motion parameters](Concepts-MotionParameters) | 4. [Function block behavior](Concepts-FunctionBlockBehavior) | 4. [Operation modes](Concepts-OperationModes) and [States](Concepts-States) |
| 5. [Application example: pick and place](Guide-PickAndPlace) | 5. [TCP/IP bridge](Bridge-TcpIp), if the robot is on a fieldbus | 5. [Teach pendant (HMI)](HMI-Introduction) |
| 6. [Error handling](Guide-ErrorHandling) and [Diagnostics](Concepts-Diagnostics) | 6. [Error handling](Guide-ErrorHandling) | 6. [Troubleshooting](Troubleshooting) |

## Where to start

| I want to ... | Read |
|---|---|
| understand how SRCI works | [Architecture](Concepts-Architecture), then [Function block behavior](Concepts-FunctionBlockBehavior) |
| move a robot from a PLC | [Getting started: TwinCAT](GettingStarted-TwinCAT) / [CODESYS](GettingStarted-CODESYS) |
| move a robot from Python | [Getting started: Python](GettingStarted-Python) |
| move a robot from C++ | [Getting started: C++](GettingStarted-Cpp) |
| put a new robot into operation | [Commissioning](Guide-Commissioning) |
| build a complete cell (step chain, errors, pause) | [Application example: pick and place](Guide-PickAndPlace) |
| look up a function block | [Function blocks](Reference-FunctionBlocks) (also in the sidebar) |
| look up a data type | [Structures](Reference-Structures), [Enumerations](Reference-Enumerations) |
| know what a robot brand supports | [Profiles](Concepts-Profiles) and [Robot vendors](Introduction-RobotVendors) |
| solve a problem | [Troubleshooting](Troubleshooting), [Error IDs](Reference-ErrorIDs), [FAQ](FAQ) |
| make the program react correctly to errors | [Error handling in the application](Guide-ErrorHandling) |
| update to a new version | [Updating to a new version](Guide-Upgrading), [Versions](Reference-Versions) |
| use the Python or C++ classes | [Python API](Python-API), [C++ API](Cpp-API) |
| set up and teach a robot with a tablet | [Teach pendant (HMI)](HMI-Introduction) |
| connect Python or C++ to a PROFINET robot through a PLC | [TCP/IP bridge](Bridge-TcpIp) |

## How a command works, in one picture

![command_flow](images/figures/command_flow.svg)

1. Your program sets the inputs of a function block, for example the target position of
   [MC_MoveLinearAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveLinearAbsoluteFB), and starts it with a rising edge at `Execute`.
2. The library packs the command into the cyclic telegram to the robot controller (RC).
3. The RC confirms the command (`CommandBuffered`), executes it (`Active`) and reports the result
   (`Done`, or `Error` with an `ErrorID`).
4. Your program reacts to these outputs, exactly as with any PLCopen motion block.

Commands are **buffered** in the RC: you can send the next motion while the robot is still moving,
and the RC blends them into a continuous path if you want. Details: [Function block
behavior](Concepts-FunctionBlockBehavior).

## Conventions in this wiki

- **RC** robot controller, **RA** robot arm, **RI** robot interpreter (the SRCI software on the RC),
  **TCP** tool center point.
- Signal-time diagrams show inputs in blue and outputs in green; each column is one cycle of the
  PLC task (or of the Python / C++ runner). Animated diagrams have a red time cursor.
- The examples of the block pages start where the connection is already set up: `client` is the
  `SrciClient` from Getting started ([Python](GettingStarted-Python), [C++](GettingStarted-Cpp)). The
  C++ examples also need `#include "srci/api.hpp"`, `#include "srci/fb.hpp"` and `using namespace srci;`.
- *M/O* in the parameter tables tells whether a robot controller must (M) or may (O) support a
  parameter according to the SRCI specification. A robot that does not support an optional value
  answers with an error.
