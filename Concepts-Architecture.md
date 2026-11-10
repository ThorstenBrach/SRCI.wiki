# Architecture

## Client and server

SRCI splits the work between two partners:

| | Client | Server |
|---|---|---|
| Who | the PLC with the SRCI Robot Library, or a Python program with `srci` | the robot controller (RC) of the robot vendor |
| Role | decides **what** the robot shall do: sends commands with their parameters | decides **how**: plans the path, drives the axes, watches the safety |
| Software | function blocks of this library | the **robot interpreter** (RI) of the vendor, an add-on of the robot controller |

The principle is a remote procedure call: the client calls a function of the robot (move to a
position, read a tool, switch the drives on), the robot executes it and answers with the result.
Only the client starts motions; the robot controller never moves the robot on its own while SRCI
is in control.

![command_flow](images/figures/command_flow.svg)

## Layers

A command passes four layers on its way to the robot and back. You only work with the top one;
the others run inside [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) and the robot
interpreter.

| Layer | Task |
|---|---|
| **Application** | the function blocks (client) and the robot functions (server). Inputs, outputs, `Done`, `Error` |
| **Command management** | turns a function block call into a command with an ID, a priority and a state; keeps all open commands in the *active command register* and decides which one is sent next |
| **Transport** | cuts long commands and responses into fragments that fit into the telegram, puts them together again and makes sure nothing is lost or mixed (numbered telegram sequences with acknowledge) |
| **Network** | builds the telegram that is exchanged in every cycle: header, optional cyclic data, the acyclic part with the fragments, footer; establishes and supervises the connection |

## The telegram

Client and robot exchange one telegram in each direction in **every cycle**, whether there is a
command to send or not. Its size is fixed when the connection is set up (typically 256 bytes,
the same as the I/O area of the fieldbus module).

![telegram_layout](images/figures/telegram_layout.svg)

- The **header** carries the information that is needed in every cycle: the SRCI version, a
  LifeSign that changes in every cycle (connection supervision), a FastStop counter (immediate
  stop, see [GroupStop](FunctionBlocks-BasicMove-MC_GroupStopFB)), the state of the connection, the
  status word of the robot and the current speed override.
- **Optional cyclic data** (actual positions, forces, currents, subprogram data) are chosen at
  start-up and then sent in every cycle, without a command.
- The **acyclic part** carries the commands and responses. A command that does not fit is split into
  fragments over several cycles; the receiver acknowledges each telegram sequence.
- The **footer** repeats the LifeSign; if header and footer differ, the frame was not consistent
  and is ignored.

If the LifeSign of the other side stops for longer than `LifeSignTimeOut`, the connection counts
as lost: the robot stops, and the client must set it up again (see
[RobotTask and initialization](Concepts-RobotTask)).

## Independent of the fieldbus

SRCI only needs a way to exchange a block of bytes consistently in both directions. PROFINET is the
most common carrier (the robot controller is an IO device of the PLC), but the same telegrams can
travel over other fieldbuses or over TCP/IP. The Python client uses TCP: either directly to a robot
that offers SRCI over TCP, or to a PLC that forwards the telegrams to the fieldbus
([SRCI_SERVER_BRIDGE_TCP_IP](https://github.com/ThorstenBrach/SRCI_SERVER_BRIDGE_TCP_IP)).

```mermaid
flowchart LR
  subgraph PLC
    A[Your program] --> B[Function blocks]
    B --> C[MC_RobotTaskFB]
  end
  subgraph Python
    P[Your script] --> Q[srci function blocks]
    Q --> R[SrciClient / RobotProgram]
  end
  C -- "fieldbus, e.g. PROFINET" --> RC[(Robot controller<br>robot interpreter)]
  R -- "TCP/IP" --> BR[PLC bridge] -- fieldbus --> RC
  R -. "TCP/IP (robot with SRCI over TCP)" .-> RC
```

## What runs where

| Part | Runs in | Called |
|---|---|---|
| Your command blocks (`MC_Move...`, `MC_Read...`) | PLC task / Python program | every cycle while in use |
| [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) | the same PLC task, **after** the command blocks | every cycle, always |
| `AxesGroup` | a global variable of the PLC / an attribute of the Python program | passed to every block of this robot |
| Robot interpreter | robot controller | by the vendor's software |

One `AxesGroup` and one `MC_RobotTaskFB` belong to each robot. Several robots on one PLC each get
their own pair.
