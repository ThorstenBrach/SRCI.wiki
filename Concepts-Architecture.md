# Architecture

This page explains how the library talks to a robot: who does what, how a command travels to the
robot controller and back, and what is exchanged in every cycle. You do not need these details to
move a robot, but they explain timing, error messages and the limits of the interface.

## Client and server

SRCI splits the work between two partners:

| | Client | Server |
|---|---|---|
| Who | the PLC with the SRCI Robot Library, or a Python or C++ program with the client `srci` | the robot controller (RC) of the robot vendor |
| Role | decides **what** the robot shall do: sends commands with their parameters | decides **how**: plans the path, drives the axes, watches the safety |
| Software | function blocks of this library | the **robot interpreter** (RI) of the vendor, an add-on of the robot controller |

The principle is a remote procedure call: the client calls a function of the robot (move to a
position, read a tool, switch the drives on), the robot executes it and answers with the result.
Only the client starts motions; the robot controller never moves the robot on its own while SRCI
is in control.

![command_flow](images/figures/command_flow.svg)

What stays with the robot controller:

- **Path planning and motion control.** The library sends a target and the motion parameters; the
  robot computes the path, the speed profile and the blending.
- **Safety.** Emergency stop, enabling switch, safe speeds and work-space limits are functions of
  the robot's safety controller. SRCI does not replace them; it only reports their state.
- **Its own data.** Tools, frames, loads and limits are stored in the robot controller. The
  library keeps a copy in the PLC and keeps both in step (see
  [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data)).

## Layers

A command passes four layers on its way to the robot and back. You only work with the top one;
the others run inside [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) and the robot
interpreter.

![ca_layers](images/figures/ca_layers.svg)

| Layer | Task | Where in the library |
|---|---|---|
| **Application** | the function blocks (client) and the robot functions (server). Inputs, outputs, `Done`, `Error` | the `MC_...FB` blocks |
| **Command management** | turns a function block call into a command with an ID, a priority and a state; keeps all open commands in the *active command register* (ACR) and decides which one is sent next | `AxesGroup.Acyclic`, filled by the blocks |
| **Transport** | cuts long commands and responses into fragments that fit into the telegram, puts them together again and makes sure nothing is lost or mixed (numbered telegram sequences with acknowledgement) | inside `MC_RobotTaskFB` |
| **Network** | builds the telegram that is exchanged in every cycle: header, optional cyclic data, the acyclic part with the fragments, footer; establishes and supervises the connection | inside `MC_RobotTaskFB` |

The layers are the reason why the blocks are so simple to use: a block only describes one
command. When it is sent, in how many pieces and in which cycle the answer arrives is handled
below it.

## The telegram

Client and robot exchange one telegram in each direction in **every cycle**, whether there is a
command to send or not. Its size is fixed when the connection is set up
(`ParCfg.Com.TelegramLengthPlcToRob` and `TelegramLengthRobToPlc`, default 256 bytes, at least
64 bytes). It is usually the size of the I/O area of the fieldbus module, and the robot controller
must be configured with the same lengths; otherwise the start-up ends with a telegram length error
(`16#80A3` from the library, `16#00A3` from the robot).

![telegram_layout](images/figures/telegram_layout.svg)

- The **header** carries the information that is needed in every cycle: the SRCI version, the
  LifeSign, the FastStop counter, the state of the connection, the numbers of the telegram
  sequences, the status word of the robot and the current speed override. The status word is the
  source of most of [UserData](Concepts-UserData) and of the [states](Concepts-States).
- **Optional cyclic data** (actual positions, forces, currents, subprogram data) are chosen at
  start-up (`ParCfg.Plc.OptionalCyclic`, `ParCfg.Rob.OptionalCyclic`) and then sent in every cycle,
  without a command. They take room from the acyclic part.
- The **acyclic part** carries the commands and responses. A command that does not fit is split into
  fragments over several cycles; the receiver acknowledges each telegram sequence.
- The **footer** repeats the LifeSign. If header and footer differ, the frame was not copied
  consistently (for example half old, half new data) and the RobotTask ignores it.

### LifeSign: is the partner still there?

Both sides count their LifeSign up by one in each of their cycles (a 4-bit counter, 1 … 15, then
again from 1). Each side watches the counter of the other:

| Situation | Reaction |
|---|---|
| the LifeSign of the robot does not change for longer than `ParCfg.Com.LifeSignTimeOut` (plus one PLC cycle) | the RobotTask reports `16#80A5` (LifeSign timeout); `Initialized` and `Synchronized` fall; running blocks end with an error |
| the LifeSign of the PLC stops (PLC stopped, task too slow, cable pulled) | the robot controller stops the robot and reports the loss of the connection; how it stops depends on the robot |
| the robot does not acknowledge a telegram sequence for 4 × `LifeSignTimeOut` | the RobotTask reports `16#80A8`; the interface must be initialized again |

`LifeSignTimeOut` is also sent to the robot during the start-up, so both sides use the same value.
The default is 50 ms; values below 10 ms are raised to 10 ms (info of the RobotTask). Choose it
clearly larger than the worst cycle time of both sides: a few cycles of the PLC task plus the
jitter of the network. Over TCP/IP and with a PC program, 200 … 500 ms are common.

### FastStop: stopping without waiting

A stop must not wait behind other commands. [GroupStop](FunctionBlocks-BasicMove-MC_GroupStopFB)
and [GroupInterrupt](FunctionBlocks-BasicMove-MC_GroupInterruptFB) therefore increase the
**FastStop counter** in the header at the rising edge of `Execute`, in the same cycle in which they
enter their command. The robot sees the changed counter in the next telegram and can start to
brake at once, even while the command itself is still on its way in the acyclic part.

## A command on its way

What happens between the rising edge of `Execute` and `Done`:

1. **Entry in the register.** The block checks its parameters and whether the robot supports the
   function ([Profiles](Concepts-Profiles)). If both are fine, it builds the command (type,
   `ExecMode`, `Priority`, parameters) and takes a free entry in the active command register.
   The number of this entry is the **command ID**; it identifies the command and all its
   responses until the command is finished. `Busy` becomes TRUE.
2. **Sending.** In every cycle the RobotTask fills the acyclic part of the telegram from the
   register: entries with a higher priority first, entries with the same priority in the order in
   which they were created. A short command fits into one fragment; a long one (for example a
   motion with many parameters, or a block that carries an array) is cut into several fragments
   that are sent in consecutive telegrams. Several fragments of different commands can share one
   telegram.
3. **Acknowledgement.** Each telegram sequence has a number. The robot acknowledges it in its
   answer; only then does the PLC send the next sequence with new content. Nothing gets lost when a
   frame is invalid or the robot is busy - the content is simply sent again.
4. **Responses.** The robot answers with the state of the command, again under the same ID and,
   if necessary, in several fragments: buffered, active, done, error, aborted. The block turns
   these states into its outputs `CommandBuffered`, `Active`, `Done`, `Error`,
   `CommandAborted`, and copies the results into `OutCmd`.
5. **End.** When the command has reached a final state and the block has taken the result, the
   register entry is free again.

![ca_telegram_exchange](images/figures/ca_telegram_exchange.svg)

The figure shows a best case. In practice the robot often answers one or two cycles later, and a
long telegram sequence of the robot (for example a block with many results) also needs several
cycles. From the rising edge of `Execute` to `CommandBuffered` you should expect a few cycles,
not one.

**Priority.** Every block has a `Priority` input (`VERY_HIGH`, `HIGH`, `NORMAL`, `LOW`). The
blocks start with `NORMAL`; [ReadServerLog](FunctionBlocks-General-MC_ReadServerLogFB) starts with
`LOW`. The priority only decides the order of **sending** when several commands are waiting; it
does not change the order in which the robot executes motions of one sequence. Raise it for a read
or write command that must not wait behind a large data transfer.

**Changing parameters of a running command.** Some blocks, above all those with `Enable`, send
changed parameters while their command is active. The library sends them as an update under the
same command ID; the robot replaces the old values. The page of each block says whether this is
possible.

**How many at once.** The register of the library has 50 entries
(`ACTIVE_CMD_REGISTER_ENTRIES_MAX`), the robot has its own limit (`LengthACR`, reported at
start-up). See [Function block behavior](Concepts-FunctionBlockBehavior#how-many-commands-at-once).

### Bigger telegrams, faster transfer

The size of the telegram decides how many bytes of commands fit into one cycle. With 256 bytes and
no optional cyclic data, most commands fit into one telegram; with 64 bytes or with many optional
cyclic data, motions are split into several fragments and take more cycles. If the optional cyclic
data leave no room for a telegram sequence, the RobotTask stops the start-up with
`ERR_CYCLIC_DATA_TOO_LARGE_0x80A6` (`16#80A6`).

`ParCfg.Com.TwoSequences = TRUE` divides the acyclic part into two telegram sequences that are
acknowledged independently. This lets new content travel while the robot has not yet
acknowledged the previous sequence. Leave it FALSE unless the page of your robot recommends it.

## Independent of the fieldbus

SRCI only needs a way to exchange a block of bytes consistently in both directions. PROFINET is the
most common carrier (the robot controller is an IO device of the PLC), but the same telegrams can
travel over other fieldbuses or over TCP/IP. The Python and the C++ client use TCP: either directly to a
robot that offers SRCI over TCP, or to a PLC that forwards the telegrams to the fieldbus
([SRCI_SERVER_BRIDGE_TCP_IP](https://github.com/ThorstenBrach/SRCI_SERVER_BRIDGE_TCP_IP)).

```mermaid
flowchart LR
  subgraph PLC
    A[Your program] --> B[Function blocks]
    B --> C[MC_RobotTaskFB]
  end
  subgraph PC["PC: Python or C++"]
    P[Your program] --> Q[srci function blocks]
    Q --> R[SrciClient / RobotProgram]
  end
  C -- "fieldbus, e.g. PROFINET" --> RC[(Robot controller<br>robot interpreter)]
  R -- "TCP/IP" --> BR[PLC bridge] -- fieldbus --> RC
  R -. "TCP/IP (robot with SRCI over TCP)" .-> RC
```

"Consistently" matters: the whole telegram must be taken over in one piece. With PROFINET the I/O
area of one module is consistent; with other carriers check that the driver does not split the
frame. An inconsistent frame shows up as a difference between header and footer LifeSign and is
ignored.

| | PLC library | Python client | C++ client | PLC as bridge |
|---|---|---|---|---|
| Runs in | a cyclic PLC task (TwinCAT, CODESYS) | a Python program on a PC | a C++ program on a PC or industrial PC | a PLC task with the bridge block |
| Cycle | the task cycle, deterministic | `SrciClient(cycle_time=0.01)`, a thread of the PC, with jitter | the same, or `RobotProgram::step` in a task of your own | the task cycle |
| Carrier to the robot | the fieldbus of the PLC | TCP/IP | TCP/IP, or a transport of your own | TCP/IP to the PC, fieldbus to the robot |
| Typical use | production | tests, tools, teach pendant, research | robot in an existing C++ application, e.g. machine control on a PC, vision | to use a PC client with a robot that only offers a fieldbus |
| Logic | the same blocks | the same blocks, translated 1:1 | the same blocks, translated 1:1 | none: copies the telegrams |

Because the clients run the same logic, a program behaves the same in all of them; only the timing
differs. Give a PC program a larger `LifeSignTimeOut`.

## What runs where

| Part | Runs in | Called |
|---|---|---|
| Your command blocks (`MC_Move...`, `MC_Read...`) | PLC task / Python or C++ program | every cycle while in use |
| [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) | the same PLC task, **after** the command blocks | every cycle, always |
| `AxesGroup` | a global variable of the PLC / a member of the `RobotProgram` in Python and C++ | passed to every block of this robot |
| Robot interpreter | robot controller | by the vendor's software |

One `AxesGroup` and one `MC_RobotTaskFB` belong to each robot. Several robots on one PLC each get
their own pair. The order "blocks first, RobotTask last" lets a command started in this cycle go
out in the telegram of the same cycle; the other order costs one cycle.

The specification wants a block to report `ERR_AXESGROUP_CHANGED` (`16#8614`) when one instance is
called with a different `AxesGroup` while it is busy. The library reports this since 1.5.6.0;
still use one block instance per robot and never switch its `AxesGroup`.

## Typical mistakes

| Mistake | Effect | Remedy |
|---|---|---|
| RobotTask called before the blocks, or in another task | one cycle more for every command; with another task inconsistent data | call the blocks first and the RobotTask last, all in one task |
| a block is not called in every cycle | it does not see the answers; it hangs in `Busy` or misses `Done` | call every block in every cycle at one central place |
| telegram lengths differ between PLC and robot | the start-up stops with `16#80A3` / `16#00A3` | set the same lengths on both sides |
| `LifeSignTimeOut` too small for the network or the PC | sporadic `16#80A5`, robot stops | increase it; check the cycle time of the task |
| one `AxesGroup` used by two tasks | random errors, lost commands | one robot, one task |
| many optional cyclic data in a small telegram | slow command transfer, or `16#80A6` at the start-up | larger telegram, or fewer cyclic data |
