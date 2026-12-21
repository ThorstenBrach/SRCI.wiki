# Error handling in the application

A robot cell that runs for months will meet every kind of error: a wrong parameter after a
program change, a target the robot cannot reach, an operator who opens the safety door, a
fieldbus cable that is pulled. This guide shows how to structure the PLC program (or the Python
or C++ program) so that every error ends in a **defined state** and the cell can be restarted with one
button – without reading the code of every block.

It builds on [Diagnostics](Concepts-Diagnostics) (where errors show up) and on the step chain of
the [pick-and-place example](Guide-PickAndPlace).

## Four classes of errors

A single `ErrorID` tells you exactly what went wrong. For the **reaction** of the program you
only need to know its class:

![gd_error_classes](images/figures/gd_error_classes.svg)

| Class | How you recognize it in the program | Reaction |
|---|---|---|
| **1 Program or parameter** | a block ends with `Error` without ever showing `CommandBuffered`; the description of the code starts with *Client* | a bug or a wrong value: show the code, fix the program. The robot did not receive anything – no reset needed. |
| **2 Refused by the robot** | a block ends with `Error` after `CommandBuffered` or `Active`; the description starts with *Server*; often `UserData.ErrorPending` | remove the cause (target, tool, mode), [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB), switch the drives on again if they went off, then retry or start the cycle again |
| **3 Motion stopped** | `CommandInterrupted` or `CommandAborted` instead of `Done`; `UserData.Interrupted`, `Enabled` FALSE | safety door, enabling switch or a stop block. Wait for the operator, then GroupReset, EnableRobot and [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB) (interrupted) or restart (aborted) |
| **4 Connection or interface** | `RobotTask.Initialized` falls, `RobotTask.Error`; every waiting block ends with `ERR_AXESGROUP_CLEARED` (`16#8617`) | the blocks' errors are only consequences. Restart the RobotTask (Enable off and on), wait for `Initialized`, then start from home |

**Warnings and infos** (`WarningID`, `InfoID`) never end a command. Write them to a log or show
them on the HMI, but do not stop the cell for them.

> [!TIP]
> Look at the RobotTask **first**. If it is not `Initialized`, every other error in the cell is a
> consequence of class 4, whatever its code says.

## One error handler for the whole cell

The most robust structure has exactly **one** place that reacts to errors, outside the step chain:

1. **Detect.** After the calls of all blocks, one expression checks the `Error` of every block of
   the cell and of the RobotTask. No step of the chain can forget it.
2. **Stop.** The handler sends [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB): all buffered motions are removed, the robot
   stands. (Skip this for class 4 – there is no connection to send it.)
3. **Reset the blocks.** `Execute` of every command block goes to FALSE, so the outputs are
   cleared and the next rising edge starts a new command.
4. **Wait** for the operator, or for the cause to disappear (door closed, connection back).
5. **Recover** in the order connection → acknowledge → drives → position: RobotTask initialized,
   GroupReset, EnableRobot, a move to a safe home position.
6. **Start again** from the beginning of the cycle – never from the middle with an unknown
   gripper or part state.

![gd_recovery_chain](images/figures/gd_recovery_chain.svg)

### Structured Text

The handler below works with any step chain that uses step numbers below 900. It reuses the
blocks of the [pick-and-place example](Guide-PickAndPlace#declaration) and adds a few variables:

```iecst
VAR_GLOBAL
  ErrClass      : INT;          // 0 = no error, 1 ... 4 = class of the last error
  ErrCode       : WORD;         // ErrorID of the first block that failed
  ErrText       : STRING(255);  // for the HMI
  RestartComm   : BOOL;         // TRUE for a few cycles: RobotTask Enable off
  RestartTimer  : TON;
END_VAR
```

The RobotTask gets `AND NOT RestartComm` in its `Enable`, so the handler can restart the
connection:

```iecst
RobotTask(Enable := ( RobotDevState = 0 ) AND LocalTime.bValid AND NOT RestartComm,
          (* ... other inputs as in Getting started ... *)
          AxesGroup := AxesGroup);
```

Detection, after all blocks and the RobotTask were called:

```iecst
// 1. detect: the first error wins, the RobotTask first
IF Step < 900 THEN
  IF RobotTask.Error OR NOT RobotTask.Initialized THEN
    ErrClass := 4;  ErrCode := RobotTask.ErrorID;  Step := 900;
  ELSIF MoveHome.Error OR AbovePick.Error OR DownPick.Error OR UpPick.Error OR
        AbovePlace.Error OR DownPlace.Error OR UpPlace.Error OR
        GripClose.Error OR GripOpen.Error OR (EnableRobot.Enable AND EnableRobot.Error) THEN
    ErrClass := 2;  Step := 900;     // or 1, see the note on the codes below
  ELSIF MoveHome.CommandInterrupted OR DownPick.CommandInterrupted OR DownPlace.CommandInterrupted
        (* ... the other motions ... *) THEN
    ErrClass := 3;  Step := 900;
  END_IF
END_IF
```

The recovery chain:

```iecst
CASE Step OF
  900: // 2. stop - only if the connection is still there
       IF ErrClass = 4 THEN
         Step := 910;
       ELSE
         GroupStop.Execute := TRUE;
         IF GroupStop.Done OR GroupStop.Error THEN
           GroupStop.Execute := FALSE;
           Step := 910;
         END_IF
       END_IF

  910: // 3. reset all command blocks of the cell
       MoveHome.Execute   := FALSE;  GripOpen.Execute   := FALSE;  GripClose.Execute := FALSE;
       AbovePick.Execute  := FALSE;  DownPick.Execute   := FALSE;  UpPick.Execute    := FALSE;
       AbovePlace.Execute := FALSE;  DownPlace.Execute  := FALSE;  UpPlace.Execute   := FALSE;
       EnableRobot.Enable := FALSE;
       ErrText := MESSAGE_CODE_TO_STRING(MessageCode := WORD_TO_DWORD(ErrCode));
       Step := 920;

  920: // 4. wait for the operator
       IF ResetButton THEN
         RestartComm := ( ErrClass = 4 );     // class 4: restart the connection
         Step := 930;
       END_IF

  930: // 5a. connection: Enable off for 200 ms, then wait for Initialized
       RestartTimer(IN := RestartComm, PT := T#200MS);
       IF RestartTimer.Q THEN
         RestartComm := FALSE;
       END_IF
       IF NOT RestartComm AND RobotTask.Initialized THEN
         RestartTimer(IN := FALSE);
         GroupReset.Execute := TRUE;
         Step := 940;
       END_IF

  940: // 5b. acknowledge
       IF GroupReset.Done OR GroupReset.Error THEN
         GroupReset.Execute := FALSE;
         ErrClass := 0;  ErrCode := 0;  ErrText := '';
         Step := 0;                            // 5c/6: the chain switches the drives on and moves home
       END_IF
END_CASE
```

To fill `ErrCode`, take the `ErrorID` of the first block with `Error`, e.g. in a small loop over
an array of references, or with one `IF` per block. Class 1 can be told apart from class 2 by the
code: the library's own checks use the codes below `16#100` and the ranges `16#84xx` (values) and
`16#86xx` (sequence and processing rules); the [Error IDs](Reference-ErrorIDs) page names for every
code whether the library (*Client*) or the robot (*Server*) reports it. A class 1 error is a
program error – the operator cannot fix it with the reset button, so show it differently.

### Python

In Python the same structure is an exception handler around the cycle. `client.execute(...)`
raises `CommandError` with the block and its `error_id` when a block ends with `Error` or
`CommandAborted`, and `WaitTimeoutError` when no result comes in time (for example a motion that
was interrupted and waits for `GroupContinue`):

```python
from srci.api import CommandError, SrciClient, WaitTimeoutError
from srci.fb import MC_EnableRobotFB, MC_GroupResetFB, MC_GroupStopFB


def error_class(client, error: CommandError) -> int:
    task = client.program.robot_task
    if task.Error or not task.Initialized:
        return 4
    if getattr(error.block, "CommandAborted", False):
        return 3
    code = error.error_id
    if code < 0x100 or 0x8400 <= code <= 0x86FF:
        return 1                                     # found by the library: a program error
    return 2


def recover(client, cls: int) -> None:
    if cls == 4:                                     # restart the connection
        client.program.enable = False
        client.run(5)
        client.program.enable = True
        client.wait_initialized(timeout=15.0)
    else:
        client.execute(MC_GroupStopFB(), timeout=5.0, check=False)
    client.execute(MC_GroupResetFB(), check=False)


while True:
    try:
        run_cell(client, home_joints, pick_pos, place_pos, cycles=1000)   # see the pick-and-place guide
        break
    except CommandError as error:
        cls = error_class(client, error)
        print(f"class {cls}: {error}")
        if cls == 1:
            raise                                    # a bug: do not retry
        input("Remove the cause and press Enter to restart ...")
        recover(client, cls)
    except WaitTimeoutError as error:                # e.g. a motion interrupted by the safety door
        task = client.program.robot_task
        cls = 4 if task.Error or not task.Initialized else 3
        print(f"class {cls}, no result in time: {error}")
        input("Remove the cause and press Enter to restart ...")
        recover(client, cls)
```

### C++

The same in C++: `CommandError` carries the name of the block and its `error_id`; the text says
whether the block ended with an error or was aborted.

```cpp
bool connection_lost(SrciClient& client) {
    bool lost = false;
    client.call([&] {
        const auto& task = client.program().robot_task;
        lost = task.Error || !task.Initialized;
    });
    return lost;
}

int error_class(SrciClient& client, const CommandError& error) {
    if (connection_lost(client)) return 4;
    if (std::string(error.what()).find("aborted") != std::string::npos) return 3;
    const unsigned code = error.error_id;
    if (code < 0x100 || (code >= 0x8400 && code <= 0x86FF)) return 1;   // found by the library: a program error
    return 2;
}

void recover(SrciClient& client, int cls) {
    std::printf("Remove the cause and press Enter to restart ...\n");
    std::getchar();
    if (cls == 4) {                                                     // restart the connection
        client.call([&] { client.program().robot_task.Enable = false; });
        client.run(5);
        client.call([&] { client.program().robot_task.Enable = true; });
        client.wait_initialized(15.0);
    } else {
        client.execute<MC_GroupStopFB>(5.0, false);
    }
    client.execute<MC_GroupResetFB>(30.0, false);
}

void run_with_recovery(SrciClient& client, const std::function<void()>& run_cell) {
    for (;;) {
        try {
            run_cell();                                                 // see the pick-and-place guide
            return;
        } catch (const CommandError& error) {
            const int cls = error_class(client, error);
            std::printf("class %d: %s\n", cls, error.what());
            if (cls == 1) throw;                                        // a bug: do not retry
            recover(client, cls);
        } catch (const WaitTimeoutError& error) {                       // e.g. interrupted by the safety door
            const int cls = connection_lost(client) ? 4 : 3;
            std::printf("class %d, no result in time: %s\n", cls, error.what());
            recover(client, cls);
        }
    }
}
```

## Retry or not?

An automatic retry is tempting, but it can hide a real problem or move the robot unexpectedly.
A good rule set:

| Situation | Automatic retry? |
|---|---|
| Class 1: program or parameter error | **never** – the same command fails again |
| Class 2: robot refused a value (`16#8Dxx`, `16#8Exx`, unreachable target) | never; show the code and the target |
| Class 2: a motion error after a collision | never automatically; the operator must look at the cell |
| Class 3: interrupted by the safety door | yes, **after** the operator closed the door and acknowledged |
| Class 4: LifeSign timeout or connection lost | reconnect automatically a limited number of times, then wait for the operator; move only after a restart from home |
| `ERR_FATAL_ERROR_REINIT_REQUIRED` (`16#9001`) | reconnect once; if it comes again, the program sends too many stops in one cycle |

## Typical mistakes

| Symptom | Cause | Remedy |
|---|---|---|
| After a fieldbus interruption every block shows a different error | all waiting blocks end with `16#8617` when the connection is reset | look at the RobotTask first; the block errors are consequences |
| The cell restarts but the first motion fails at once | `Execute` of the failed block was never FALSE, the old `Error` is still shown | reset `Execute` of every block in the handler |
| The robot moves when the operator only wanted to acknowledge | the chain continued in the middle after the reset | after an error always start from the beginning (home) |
| Every restart ends with `ERR_FATAL_ERROR_REINIT_REQUIRED` | a stop block is started again in every cycle | start `GroupStop` / `GroupInterrupt` with one edge per stop |
| Warnings stop the cell | the error check also tests `WarningID <> 0` | test only `Error`; log warnings |

## See also

[Diagnostics](Concepts-Diagnostics) · [Function block behavior](Concepts-FunctionBlockBehavior) ·
[Error IDs](Reference-ErrorIDs) · [Troubleshooting](Troubleshooting) ·
[RobotTask and initialization](Concepts-RobotTask#when-the-connection-is-lost)
