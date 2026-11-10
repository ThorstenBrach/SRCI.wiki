# SRCI Robot Library

<p align="center"><img src="images/SRCI_Logo.png" width="260" alt="SRCI"></p>

The **Standard Robot Command Interface (SRCI)** lets a machine controller command an industrial or
collaborative robot through one vendor-neutral interface. Instead of learning the programming
language of every robot brand, you program the robot from your own application: a PLC program in
TwinCAT or CODESYS, or a Python script. The robot controller runs a small interpreter from its
vendor that receives the commands and executes them.

This wiki is the **user manual of the SRCI Robot Library**. It covers both implementations:

| | PLC library | Python client |
|---|---|---|
| Runs in | TwinCAT 3, CODESYS V3 | Python 3.12 or newer, any operating system |
| Package | `RobotLibrary` (PLC library) | `srci-client` (`import srci`) |
| Program style | function blocks called in the PLC task | the same function blocks, called by a cyclic runner or with `SrciClient.execute(...)` |
| Connection to the robot | fieldbus (e.g. PROFINET) | TCP/IP to a PLC bridge, or directly to a robot that speaks SRCI over TCP |

Both use the **same function blocks with the same names, parameters and data types**, so every
page of this wiki applies to both. Where they differ, the page shows both variants.

This manual is valid for the SRCI specification V1.5.9.

## Where to start

| I want to ... | Read |
|---|---|
| understand how SRCI works | [Architecture](Concepts-Architecture), then [Function block behavior](Concepts-FunctionBlockBehavior) |
| move a robot from a PLC | [Getting started: TwinCAT](GettingStarted-TwinCAT) / [CODESYS](GettingStarted-CODESYS) |
| move a robot from Python | [Getting started: Python](GettingStarted-Python) |
| put a new robot into operation | [Commissioning](Guide-Commissioning) |
| build a complete cell (step chain, errors, pause) | [Application example: pick and place](Guide-PickAndPlace) |
| look up a function block | [Function blocks](Reference-FunctionBlocks) (also in the sidebar) |
| look up a data type | [Structures](Reference-Structures), [Enumerations](Reference-Enumerations) |
| know what a robot brand supports | [Profiles](Concepts-Profiles) and [Robot vendors](Introduction-RobotVendors) |
| solve a problem | [Troubleshooting](Troubleshooting), [Error IDs](Reference-ErrorIDs), [FAQ](FAQ) |
| use the Python classes | [Python API](Python-API) |
| set up and teach a robot with a tablet | [Teach pendant (HMI)](HMI-Introduction) |
| connect Python to a PROFINET robot through a PLC | [TCP/IP bridge](Bridge-TcpIp) |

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
  PLC task (or of the Python runner). Animated diagrams have a red time cursor.
- *M/O* in the parameter tables tells whether a robot controller must (M) or may (O) support a
  parameter according to the SRCI specification. A robot that does not support an optional value
  answers with an error.
