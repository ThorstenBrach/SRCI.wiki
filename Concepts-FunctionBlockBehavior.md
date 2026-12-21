# Function block behavior

Every command of the library is a function block. The blocks follow the conventions of PLCopen
Motion Control, so anyone who has used `MC_MoveAbsolute` on a drive will feel at home. This page
explains the common rules once; the pages of the single blocks only describe what is special.

## Two kinds of blocks

| Kind | Start input | Typical blocks | The command ... |
|---|---|---|---|
| **Execute behavior** | `Execute` (rising edge) | motions, read and write commands, GroupReset | is sent once and ends by itself |
| **Enable behavior** | `Enable` (level) | EnableRobot, cyclic reads, jogging, force control, conveyor tracking | runs as long as `Enable` is TRUE |

Many read, write and trigger blocks have `Execute` and a `ProcessingMode` input. With
`ProcessingMode` `CONTINUOUS` they behave like Enable blocks: the command stays active and keeps
updating until you end it (see [ProcessingMode](#processingmode-execute-blocks-that-keep-running)).

## What happens to a command

Behind every block is a command that travels to the robot controller and back. The robot
controller reports the state of the command in every answer; the block turns these states into its
outputs:

![cb_command_states](images/figures/cb_command_states.svg)

| State reported by the robot | Output of the block | Meaning |
|---|---|---|
| (sent, no answer yet) | `Busy` | the library has put the command into the telegram |
| `BUFFERED`, `BUFFERED_IN_PLANNER` | `CommandBuffered` | the robot has accepted the command and keeps it in its buffer |
| `ACTIVE` | `Active` | the command has taken over the robot (for a motion: the robot moves on its path) |
| `INTERRUPTED` | `CommandInterrupted` | paused, e.g. by GroupInterrupt or HoldToRun; can be continued |
| `DONE` | `Done` | completed |
| `ABORTED` | `CommandAborted` | replaced by another command or discarded by GroupStop |
| `ERROR` | `Error`, `ErrorID` | refused or failed |

`Busy` stays TRUE from the rising edge until one of the last three states arrives. How the telegram
carries the command is explained in [Architecture](Concepts-Architecture#the-telegram).

## Execute behavior

### The normal case

![Execute behavior: the motion completes](images/timing/execute_done.svg)

- With the **rising edge** of `Execute` the block takes over its parameters and sends the
  command. `Busy` becomes TRUE at once.
- `CommandBuffered`: the robot controller has received the command and put it into its buffer.
  It stays TRUE until the block is reset.
- `Active`: the command has taken over the robot - for a motion, the robot now moves on this
  command's path. Only one motion block can be active at a time.
- `Done`: the command is completed (the target is reached). `Busy` and `Active` fall at the same
  moment.
- `Done` stays TRUE as long as `Execute` is TRUE. The **falling edge** of `Execute` resets `Done`,
  `CommandBuffered` and all other status outputs.

The parameters are copied at the rising edge. Do not change `ParCmd` while the block is `Busy`: the
library passes such a change to the robot controller as a parameter update of the running command,
and whether and how the robot uses it depends on the command and the robot. Blocks that are meant
for changes while they run confirm them with `ParameterAccepted` (see their pages).

### Execute shorter than the command

![Execute behavior: Execute is reset before the motion ends](images/timing/execute_short.svg)

The falling edge of `Execute` does **not** stop the command. The robot completes the motion, and
the block shows `Done` for exactly one cycle. If your program reacts to `Done`, evaluate it in
every cycle or keep `Execute` TRUE until you have seen it.

> [!IMPORTANT]
> To stop a motion, use [GroupStop](FunctionBlocks-BasicMove-MC_GroupStopFB) or
> [GroupInterrupt](FunctionBlocks-BasicMove-MC_GroupInterruptFB) - not the falling edge of `Execute`.

While the block is `Busy`, the library holds `Execute` internally; a falling edge in this time
neither cancels the command nor resets the outputs early.

### Several motions in a row: the buffer

![Two motions in the buffer (AbortingMode BUFFER)](images/timing/execute_buffered.svg)

With `AbortingMode = BUFFER` (default) a new motion is appended to the motions that are already
running or waiting. You can start the next motion right after the previous one; the robot
controller executes them in order. The second block is `Busy` and `CommandBuffered` while it
waits, and becomes `Active` when the robot starts its path. With a
[BlendingMode](Enumerations-BlendingMode) other than `EXACT_STOP` the robot does not stop between
the two motions but blends the corner (see
[Motion parameters](Concepts-MotionParameters#blendingmode-corners-without-a-stop)).

Every motion needs its **own block instance**. A new rising edge of `Execute` while a motion block
is still `Busy` is ignored: no new command is sent and a changed target is not used. This is
intended: every command gets exactly one answer (`Done`, `Error` or `CommandAborted`), so the
program always knows which command a result belongs to. Wait for the result, or use a second
instance.

How many motions to send ahead: enough for blending – two or three. The robot also has a limit,
see [How many commands at once](#how-many-commands-at-once).

### Aborting a motion

![Execute behavior: the motion is aborted by a new command (AbortingMode ABORT)](images/timing/execute_aborted.svg)

A motion with `AbortingMode = ABORT` replaces the motion that is running and deletes all buffered
motions of the same sequence. The aborted block reports `CommandAborted` (reset like `Done`), the
new block continues from the current position of the robot. [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB) also ends all
motions of the sequence with `CommandAborted`.

Treat `CommandAborted` like "not done": the target was not reached. A step sequence should go back
to a defined step, not continue as if the motion had ended.

### Interrupting and continuing

![GroupInterrupt and GroupContinue during a motion](images/timing/execute_interrupted.svg)

[GroupInterrupt](FunctionBlocks-BasicMove-MC_GroupInterruptFB) stops the robot on its path
without deleting anything. The interrupted block shows `CommandInterrupted` instead of `Active`,
`Busy` stays TRUE. [GroupContinue](FunctionBlocks-BasicMove-MC_GroupContinueFB) resumes the path;
the block becomes `Active` again and finally `Done`. The same happens in the manual operation modes
when `HoldToRun` is released (see [Operation modes](Concepts-OperationModes)).

While a block is interrupted, nothing in your program has to change: it simply waits longer for
`Done`. A watchdog time on `Done` should therefore stop while the robot is interrupted
(`UserData.Interrupted`).

### Errors

An error can be found in two places:

![Execute behavior: invalid parameter, detected in the PLC](images/timing/execute_error_plc.svg)

**In the library**, before anything is sent: a parameter is outside its range, or an
enumeration has an undefined value. The block sets `Error` and an `ErrorID` of the library in the
first cycle; the robot controller never sees the command.

![Execute behavior: the robot controller rejects the command](images/timing/execute_error_rc.svg)

**In the robot controller**: it cannot execute the command (target out of reach, unsupported
option, robot not enabled, ...). `ErrorID` carries the error code of the robot controller.
`Busy` falls when the error arrives.

In both cases `Error` and `ErrorID` stay until the falling edge of `Execute`. The error code is
also written to the message buffer of the axes group (see
[Diagnostics](Concepts-Diagnostics#the-message-buffer)), together with the block type and its
`Name`.

Some errors of the library concern the situation, not the parameters:

| `ErrorID` | Cause |
|---|---|
| `ERR_COMMANDS_NOT_ENABLED` (`16#8612`) | the RobotTask is not initialized yet (or the connection is lost); start commands only after `Initialized` |
| `ERR_FUNCTION_NOT_SUPPORTED` (5) | the robot reported at start-up that it does not offer this function; `ErrorAddTxt` names the block and its `Name` |
| `ERR_TIMEOUT_CMD` (6) | the robot did not answer the command within 5 s |
| `ERR_NO_FREE_ACR_ENTRY` (`16#8618`) | too many commands at once, see below |
| `ERR_SYNC_STATE_PROHIBITS_COMMAND` (9) | the synchronization of data is not finished, see [RobotTask](Concepts-RobotTask#synchronization-of-data) |
| `ERR_PRIORITY_TOO_HIGH` / `_TOO_LOW` (`16#8611` / `16#8610`) | `Priority` outside `VERY_HIGH` … `LOW` |

An error of the robot arm itself (for example a collision or an emergency stop) ends the running
motions with `Error` and sets `ErrorPending` in the status word. The robot must then be reset with
[GroupReset](FunctionBlocks-General-MC_GroupResetFB) and enabled again:

![GroupReset after an error](images/timing/group_reset.svg)

`WarningID` and `InfoID` do not end a command: the block continues and reports them next to its
normal outputs (and in the message buffer).

> [!NOTE]
> A block whose `AxesGroup` input changes while it is `Busy` ends with `ERR_AXESGROUP_CHANGED`
> (`16#8614`). Use every block instance with one axes group only.

## Enable behavior

![Enable behavior](images/timing/enable_behavior.svg)

- The rising edge of `Enable` sends the command, `Busy` becomes TRUE.
- `Enabled`: the robot controller has started the function. While `Enabled` is TRUE, changed
  input values are sent to the robot controller; blocks that report it confirm them with
  `ParameterAccepted`.
- `Valid`: the outputs carry current values (for example a cyclically read position). `Valid` and
  `Error` are never TRUE at the same time.
- The falling edge of `Enable` ends the function: `Enabled` falls in the same cycle, `Busy` and
  the other outputs return to FALSE as soon as the robot controller has confirmed.

Further rules:

- An Enable block is accepted only after the RobotTask is initialized; before that it ends with
  `ERR_COMMANDS_NOT_ENABLED`.
- If the robot ends the function by itself (an error, the drives switched off), `Enabled` falls
  and the block usually reports `Error`. Remove the cause, then set `Enable` FALSE and TRUE again –
  a new rising edge is needed.
- A new rising edge of `Enable` while the previous function is still being ended starts a new
  command; the old error is cleared.

> [!NOTE]
> When [MC_ReadActualPositionCyclicFB](FunctionBlocks-Read-MC_ReadActualPositionCyclicFB) is disabled but the robot keeps sending the cyclic
> position, the block reports `WARN_CYCLIC_DATA_DISABLED_STILL_ACTIVE` (`16#7303`) once.
> `UserData.ReadingCartesianPosition` / `ReadingJointPosition` show what the robot still sends.

## ProcessingMode: Execute blocks that keep running

Blocks with a `ProcessingMode` input decide with it where and how often the command runs. The
library derives the execution mode that is sent from `ProcessingMode` and `SequenceFlag`:

| `ProcessingMode` | `SequenceFlag` | The command ... |
|---|---|---|
| `PARALLEL` (usual start value) | `NO_SEQUENCE` | runs at once, next to the motions, and ends with `Done` |
| `BUFFERED` | `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE` | waits in the sequence until the motions before it are done |
| `ABORTING` | `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE` | like `BUFFERED`, but first discards what is waiting in that sequence |
| `CONTINUOUS` | `NO_SEQUENCE` | stays active and delivers new results (`Valid`) until it is ended |
| `TRIGGER_...` | depends | starts when a trigger fires, `ParCmd.ListenerID` > 0 (see [Triggers](Concepts-Triggers)) |
| `DEACTIVATE` | any | ends a `CONTINUOUS` or trigger command of this block |

- A combination of `ProcessingMode` and `SequenceFlag` that does not fit is refused by the block.
- To end a continuous command, set `ProcessingMode := DEACTIVATE` and give a **new rising edge** of
  `Execute` while the block is still busy. The robot ends the command, and the block reports `Done`.
- Which modes a block offers is listed on its page; see also
  [Sequences](Concepts-Sequences#where-other-commands-go-processingmode).

## How many commands at once

Every command that is on its way or running takes an entry in the **command register** – on the
client side (the *active command register* of the library, `ACTIVE_CMD_REGISTER_ENTRIES_MAX` = 50
entries) and on the robot controller.

- An entry is taken with the rising edge of `Execute` / `Enable` and given back when the command
  has ended and the block has taken its result.
- **Continuous** and **trigger** commands keep their entry until they are deactivated – many of
  them at the same time fill the register.
- When more than 80 % of the entries are in use (`ACR_USAGE_WARNING_LIMIT`), the RobotTask reports
  the warning `WARN_ACR_FREE_ENTRIES_LOW`;
  when none is left, a new command ends with `ERR_NO_FREE_ACR_ENTRY` and is not sent.
- The robot controller has its own limit. It warns with `WARN_ACR_ALMOST_FULL`; when its register
  runs full, it disables the robot (`ERR_ACR_REGISER_IS_FULL`).

In practice: do not keep hundreds of commands waiting in advance. A few motions ahead are enough
for blending; send the rest when the first ones are done.

## Rules that always apply

- Of `Busy`, `Done`, `Error` and `CommandAborted` only one is TRUE at a time. While `Execute` is
  TRUE, exactly one of them is TRUE.
- Of `Active`, `Done`, `CommandInterrupted`, `CommandAborted` and `Error` only one is TRUE at a
  time.
- A result (`Done`, `Error`, `CommandAborted`) is shown for at least one cycle, even if `Execute`
  was already FALSE.
- Blocks that do not move the robot skip `Active`; they go from `Busy` straight to `Done`.
- `Error` follows `ErrorID` in the same cycle; with `Error`, `Busy`, `Active`, `Done`,
  `CommandInterrupted` and `CommandAborted` are FALSE.

## Inputs of every block

| Input | Meaning |
|---|---|
| `Execute` / `Enable` | starts the command, see above |
| `Name` | free text of the user to identify the command (up to 80 characters). It appears in the message buffer (`MC_MoveLinearAbsoluteFB [Name] : ...`) and, if the function is not supported, in `ErrorAddTxt`. It is not sent to the robot controller |
| `ExecMode` | where the robot controller executes the command: in the primary sequence, in the secondary sequence or in parallel to the motions. For motion blocks and blocks with `ProcessingMode` the library sets the execution mode itself from `AbortingMode`, `ProcessingMode` and `SequenceFlag`; leave `ExecMode` at its start value. See [Sequences](Concepts-Sequences) |
| `Priority` | how urgent a command is when several are waiting to be sent: `VERY_HIGH`, `HIGH`, `NORMAL` (start value), `LOW` |
| `AxesGroup` | the robot this block commands. All blocks of one robot use the same `AxesGroup` variable, and [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) must run in the same task |

Motion blocks additionally have `AbortingMode` (buffer or abort, see above) and `SequenceFlag`
(primary or secondary sequence, start value `PRIMARY_SEQUENCE`).

Outputs that every block has: `Error`, `ErrorID` (with `ErrorIdEnum` – the same value as an
enumeration, shown as text in the online view), `ErrorAddTxt`, `WarningID` / `WarningIdEnum` and
`InfoID` / `InfoIdEnum`. See [Diagnostics](Concepts-Diagnostics).

## Using the blocks in Structured Text

All blocks of a robot are called at **one central place in every cycle**, before the
[MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) (see
[RobotTask and initialization](Concepts-RobotTask#rules-for-the-plc-program)). The program logic does
not call the blocks again; it only sets the parameters and `Execute` / `Enable` and reads the
outputs. A second call of the same instance elsewhere would mix up the order of the commands.

```iecst
// central call, every cycle
MoveLin  (AxesGroup := AxesGroup);
ReadPos  (AxesGroup := AxesGroup);
RobotTask(Enable := TRUE, RobotInData := RobotIn, RobotOutData := RobotOut, AxesGroup := AxesGroup);
```

In the program: start a command only when the block is free, then wait for the result and reset
`Execute` again:

```iecst
CASE Step OF
  10: IF (( NOT MoveLin.Busy  ) AND
          ( NOT MoveLin.Error ))
      THEN
        MoveLin.ParCmd.Position := Target;
        MoveLin.Execute         := TRUE;
        Step := 20;
      END_IF

  20: IF ( MoveLin.Done )
      THEN
        MoveLin.Execute := FALSE;
        Step := 30;
      ELSIF (( MoveLin.Error          ) OR
             ( MoveLin.CommandAborted ))
      THEN
        MoveLin.Execute := FALSE;
        Step := 900;            // error handling with MoveLin.ErrorID
      END_IF
END_CASE
```

Copy `ErrorID` into a variable of your own before you reset `Execute`: the falling edge clears it.

To queue several motions (buffer, blending), start the next block as soon as the previous one
reports `CommandBuffered` or `Active`, without waiting for `Done`. Every block page shows this
pattern with its own parameters.

## The same in Python

The Python client uses the same blocks. You can call them like in a PLC, once per cycle of a
runner, or let `SrciClient` do the edge handling:

```python
from srci.api import CommandError, SrciClient
from srci.fb import MC_MoveLinearAbsoluteFB

client = SrciClient(transport)            # runs the RobotTask cyclically in the background
move = MC_MoveLinearAbsoluteFB()
move.ParCmd.Position = target

client.execute(move)                      # rising edge, wait for Done, falling edge
# or, without waiting:
client.start(move)                        # rising edge only - the next motion can follow
client.wait_done(move)                    # wait for Done (raises on Error), then falling edge
```

`execute` and `wait_done` raise `srci.api.CommandError` if the block ends with `Error` or
`CommandAborted`, and `srci.api.WaitTimeoutError` after `timeout` seconds. The error code is in the
exception, because `Execute` is already reset when it is raised:

```python
try:
    client.execute(move, timeout=60.0)
except CommandError as e:
    print(f"{e.block.Name or 'move'} failed: ErrorID 16#{e.error_id:04X}")
```

Enable blocks are started with `client.enable(block)` (returns when `Enabled`) and ended with
`client.disable(block)`.

## The same in C++

The C++ client works like the Python client; `SrciClient` does the edge handling in the background
thread:

```cpp
auto& move = client.create<MC_MoveLinearAbsoluteFB>();   // belongs to the client
move.ParCmd.Position = target;

client.execute(move);                     // rising edge, wait for Done, falling edge
// or, without waiting:
client.start(move);                       // rising edge only - the next motion can follow
client.wait_done(move);                   // wait for Done (throws on Error), then falling edge
```

`execute` and `wait_done` throw `CommandError` if the block ends with `Error` or `CommandAborted`,
and `WaitTimeoutError` after the timeout (second argument, in seconds):

```cpp
try {
    client.execute(move, 60.0);
} catch (const CommandError& e) {
    std::printf("%s failed: ErrorID 16#%04X\n", e.block.c_str(), unsigned(e.error_id));
}
```

Enable blocks are started with `client.enable(block)` and ended with `client.disable(block)`. A block
that keeps running (`start`, `enable`) must stay alive – create it with `client.create<FB>()` – and
is read and changed in `client.call(...)`, see
[Getting started: C++](GettingStarted-Cpp#4-two-rules-for-the-background-thread).

## Typical mistakes

| Symptom | Cause | Remedy |
|---|---|---|
| The second motion is never sent | the same instance was started again while `Busy` (ignored by design) | one instance per motion |
| `Done` is missed | `Execute` was reset early, `Done` was TRUE for one cycle only | keep `Execute` TRUE until `Done` is seen, or evaluate it in every cycle |
| The robot keeps moving after `Execute` was reset | expected: the falling edge does not stop | GroupStop or GroupInterrupt |
| Every command ends with `16#8612` | started before the RobotTask is initialized | wait for `Initialized` |
| `ErrorID` is 0 when the error step looks at it | `Execute` was reset first | copy `ErrorID` before resetting |
| Blocks behave erratically | an instance is called twice per cycle, or with two axes groups | one central call per instance and cycle |
| New commands end with `16#8618` | too many continuous or trigger commands active | deactivate the ones you no longer need |
