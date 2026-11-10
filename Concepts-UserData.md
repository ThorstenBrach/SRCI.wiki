# User data

`UserData` ([UserData](Structures-UserData)) is a summary of everything an operator panel or a higher-level
program usually wants to know about the robot – in one structure, updated by the
[MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) in every cycle. Connect a variable of this type to the `UserData` input of the
RobotTask; in Python it is `client.program.user_data`.

| Group | Members (examples) |
|---|---|
| Configuration | `SynchronizationModes`, `LifeSignTimeOut`, `DelayTime`, `WaitForNrOfCmd`, `MessageLevel`, `SyncReaction` – what the RobotTask was configured with |
| PLC identification | `PLCManufacturedID`, `PLCOrderID`, `PLCSerialNumber`, `PLCFirmwareVersion`, `PLCLibraryVersion` |
| Robot identification | `RCManufacturer`, `RCOrderID`, `RCSerialNumber`, `RASerialNumber`, `RCFirmwareVersion`, axes and units, `RCSupportedFunctions` |
| Connection | `Initialized`, `Synchronized`, `…Synchronizing` per data set |
| Robot state | `Enabled`, `Idle`, `Executing`, `Interrupted`, `IsMoving`, `IsBlending`, `ErrorPending`, `OperationMode`, `ActualOverride`, `PrimarySequencePaused`, `InPrimaryPos`, `SecondarySequenceActive` |
| Options | `BrakeTestRequired`, `PathAccuracyMode`, `AvoidSingularity`, `CollisionDetectionEnabled`, step mode, supported dynamic states |
| Position | the cyclic Cartesian and joint position, if configured (see [MC_ReadActualPositionCyclicFB](FunctionBlocks-Read-MC_ReadActualPositionCyclicFB)) |

`UserData` is read-only for your program; the RobotTask overwrites it. To change the
configuration, change `ParCfg` of the RobotTask (takes effect at the next initialization).

```python
ud = client.program.user_data
print(ud.RCManufacturer, ud.OperationMode.name, f"override {ud.ActualOverride} %")
if ud.ErrorPending:
    print("robot reports an error - see the message log")
```

## Typical uses

**An operator panel.** Most of what a panel shows comes directly from `UserData`: the state of the
robot, the operation mode, the override, whether an error is pending, the current position.

```iecst
// lamp "robot ready": connected, in step, drives on, no error
LampReady := UserData.Initialized AND UserData.Synchronized AND UserData.Enabled AND NOT UserData.ErrorPending;

// text of the operation mode for the HMI
ModeText  := OPERATION_MODE_TO_STRING(UserData.OperationMode);

// the robot is paused in the middle of a program and can be continued
CanContinue := UserData.PrimarySequencePaused AND UserData.InPrimaryPos;
```

**Interlocks.** Use the state bits to guard your own logic, e.g. open a door only while the robot
does not move (`NOT UserData.IsMoving`), or start the next part only when the robot is `Idle`.

**Diagnostics of the connection.** `Initialized`, `Synchronized` and the `…Synchronizing` flags
show at which point a start-up hangs; the identification members (`RCManufacturer`,
`RCFirmwareVersion`, `RCSRCIVersion`) belong into every report to a robot vendor.

## State bits at a glance

| Member | TRUE when ... |
|---|---|
| `Initialized` | the RobotTask is connected; commands can be sent |
| `Synchronized` | all selected data sets are in step |
| `Enabled` | the drives are on |
| `Idle` | no command is running on the robot |
| `Executing` | a command is running |
| `IsMoving` | the robot moves |
| `Interrupted` | the primary sequence is interrupted (GroupInterrupt, drives off, HoldToRun released) |
| `PrimarySequencePaused` | the primary sequence is paused, e.g. while the secondary one is active |
| `SecondarySequenceActive` | the secondary sequence is active (jog, return, own commands) |
| `InPrimaryPos` | the robot stands on the path of the primary sequence |
| `ErrorPending` | the robot reports an error; acknowledge with [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB) |
| `BrakeTestRequired` | the safety controller asks for a brake test ([MC_BrakeTestFB](FunctionBlocks-Additional-MC_BrakeTestFB)) |
| `CollisionDetected` | a collision was detected |
| `RestartInProgress` / `RestartRequested` | the robot controller restarts or asks for a restart |

The bits come from the status word of the robot; robots that do not offer a bit leave it FALSE
(e.g. `IsBlending` on some robots).
