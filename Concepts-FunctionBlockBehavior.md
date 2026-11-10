# Function block behavior

Every command of the library is a function block. The blocks follow the conventions of PLCopen
Motion Control, so anyone who has used `MC_MoveAbsolute` on a drive will feel at home. This page
explains the common rules once; the pages of the single blocks only describe what is special.

## Two kinds of blocks

| Kind | Start input | Typical blocks | The command ... |
|---|---|---|---|
| **Execute behavior** | `Execute` (rising edge) | motions, read and write commands, GroupReset | is sent once and ends by itself |
| **Enable behavior** | `Enable` (level) | EnableRobot, cyclic reads, jogging, superimposed motion | runs as long as `Enable` is TRUE |

A few blocks have `Execute` and a `ProcessingMode` input. With `ProcessingMode` *continuous* they
behave like Enable blocks: the parameters can be changed while the command runs.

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

### Execute shorter than the command

![Execute behavior: Execute is reset before the motion ends](images/timing/execute_short.svg)

The falling edge of `Execute` does **not** stop the command. The robot completes the motion, and
the block shows `Done` for exactly one cycle. If your program reacts to `Done`, evaluate it in
every cycle or keep `Execute` TRUE until you have seen it.

> [!IMPORTANT]
> To stop a motion, use [GroupStop](FunctionBlocks-BasicMove-MC_GroupStopFB) or
> [GroupInterrupt](FunctionBlocks-BasicMove-MC_GroupInterruptFB) - not the falling edge of `Execute`.

### Several motions in a row: the buffer

![Two motions in the buffer (AbortingMode BUFFER)](images/timing/execute_buffered.svg)

With `AbortingMode = BUFFER` (default) a new motion is appended to the motions that are already
running or waiting. You can start the next motion right after the previous one; the robot
controller executes them in order. The second block is `Busy` and `CommandBuffered` while it
waits, and becomes `Active` when the robot starts its path. With a
[BlendingMode](Enumerations-BlendingMode) other than `EXACT_STOP` the robot does not stop between
the two motions but blends the corner.

Every motion needs its **own block instance**. A new rising edge of `Execute` while a motion block
is still `Busy` is ignored: no new command is sent and a changed target is not used (known issue
F113, open). Wait for `Done`, `Error` or `CommandAborted`, or use a second instance. Blocks with a
`ProcessingMode` start the command again with the current inputs.

### Aborting a motion

![Execute behavior: the motion is aborted by a new command (AbortingMode ABORT)](images/timing/execute_aborted.svg)

A motion with `AbortingMode = ABORT` replaces the motion that is running and deletes all buffered
motions. The aborted block reports `CommandAborted` (reset like `Done`), the new block continues
from the current position of the robot.

### Interrupting and continuing

![GroupInterrupt and GroupContinue during a motion](images/timing/execute_interrupted.svg)

[GroupInterrupt](FunctionBlocks-BasicMove-MC_GroupInterruptFB) stops the robot on its path
without deleting anything. The interrupted block shows `CommandInterrupted` instead of `Active`,
`Busy` stays TRUE. [GroupContinue](FunctionBlocks-BasicMove-MC_GroupContinueFB) resumes the path;
the block becomes `Active` again and finally `Done`.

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
also written to the message buffer of the axes group (see [Diagnostics](Concepts-Diagnostics)).
An error of the robot arm itself (for example a collision) also ends the motion with `Error`; the
robot must then be reset with [GroupReset](FunctionBlocks-General-MC_GroupResetFB).

## Enable behavior

![Enable behavior](images/timing/enable_behavior.svg)

- The rising edge of `Enable` sends the command, `Busy` becomes TRUE.
- `Enabled`: the robot controller has started the function. While `Enabled` is TRUE, changed
  input values are sent to the robot controller.
- `Valid`: the outputs carry current values (for example a cyclically read position). `Valid` and
  `Error` are never TRUE at the same time.
- The falling edge of `Enable` ends the function: `Enabled` falls in the same cycle, `Busy` and
  the other outputs return to FALSE as soon as the robot controller has confirmed.

## How many commands at once

Every command that is on its way or running takes an entry in the **command register** – on the
client side (the *active command register* of the library, `ACTIVE_CMD_REGISTER_ENTRIES_MAX` = 50
entries) and on the robot controller.

- An entry is taken with the rising edge of `Execute` / `Enable` and given back when the command
  has ended and the block has taken its result.
- **Continuous** and **trigger** commands keep their entry until they are deactivated – many of
  them at the same time fill the register.
- When 80 % of the entries are in use, the blocks report the warning `WARN_ACR_FREE_ENTRIES_LOW`;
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

## Inputs of every block

| Input | Meaning |
|---|---|
| `Execute` / `Enable` | starts the command, see above |
| `Name` | free text of the user to identify the command; the library adds it to `ErrorAddTxt`. It is not sent to the robot controller |
| `ExecMode` | where the robot controller executes the command: in the primary sequence (default), in the secondary sequence or in parallel to the motions; see [Sequences](Concepts-Sequences) |
| `Priority` | how urgent a command is when several are waiting to be sent |
| `AxesGroup` | the robot this block commands. All blocks of one robot use the same `AxesGroup` variable, and [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) must run in the same task |

Motion blocks additionally have `AbortingMode` (buffer or abort, see above) and `SequenceFlag`.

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

To queue several motions (buffer, blending), start the next block as soon as the previous one
reports `CommandBuffered` or `Active`, without waiting for `Done`. Every block page shows this
pattern with its own parameters.

## The same in Python

The Python client uses the same blocks. You can call them like in a PLC, once per cycle of a
runner, or let `SrciClient` do the edge handling:

```python
from srci.api import SrciClient
from srci.fb import MC_MoveLinearAbsoluteFB

client = SrciClient(transport)            # runs the RobotTask cyclically in the background
move = MC_MoveLinearAbsoluteFB()
move.ParCmd.Position = target

client.execute(move)                      # rising edge, wait for Done, falling edge
# or, without waiting:
client.start(move)                        # rising edge only - the next motion can follow
client.wait_done(move)                    # wait for Done (raises on Error), then falling edge
```

`execute` and `wait_done` raise `srci.api.CommandError` (with the `ErrorID`) if the block ends with
`Error` or `CommandAborted`; with `check=False` they return the block and you evaluate the outputs
yourself.
