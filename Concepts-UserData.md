# User data

`UserData` ([UserData](Structures-UserData)) is a summary of everything an operator panel or a higher-level
program usually wants to know about the robot – in one structure, updated by the
[MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) in every cycle. Connect a variable of this type to the in-out `UserData` of
the RobotTask; in Python it is `client.program.user_data`, in C++
`client.program().user_data`.

| Group | Members (examples) |
|---|---|
| Configuration | `SynchronizationModes`, `LifeSignTimeOut`, `DelayTime`, `WaitForNrOfCmd`, `MessageLevel`, `SyncReaction` – what the RobotTask was configured with |
| PLC identification | `PLCManufacturedID`, `PLCOrderID`, `PLCSerialNumber`, `PLCFirmwareVersion`, `PLCLibraryVersion` |
| Robot identification | `RCManufacturer`, `RCOrderID`, `RCSerialNumber`, `RASerialNumber`, `RCFirmwareVersion`, axes and units, `RCSupportedFunctions` |
| Connection | `Initialized`, `Synchronized`, `…Synchronizing` per data set |
| Robot state | `Enabled`, `Idle`, `Executing`, `Interrupted`, `IsMoving`, `IsBlending`, `ErrorPending`, `OperationMode`, `ActualOverride`, `PrimarySequencePaused`, `InPrimaryPos`, `SecondarySequenceActive` |
| Options | `BrakeTestRequired`, `SafeReferencingRequired`(`Soon`), `PathAccuracyMode`, `AvoidSingularity`, `CollisionDetectionEnabled`, step mode, supported dynamic states |
| Position | the cyclic Cartesian and joint position, if configured (see [MC_ReadActualPositionCyclicFB](FunctionBlocks-Read-MC_ReadActualPositionCyclicFB)) |

`UserData` is read-only for your program; the RobotTask overwrites it. To change the
configuration, change `ParCfg` of the RobotTask (takes effect at the next initialization).

```python
ud = client.program.user_data
print(ud.RCManufacturer, ud.OperationMode.name, f"override {ud.ActualOverride} %")
if ud.ErrorPending:
    print("robot reports an error - see the message log")
```

```cpp
client.call([&] {                       // the cycle writes user_data: read it between two cycles
    const auto& ud = client.program().user_data;
    std::printf("%s, override %.0f %%\n", ud.RCManufacturer.c_str(), double(ud.ActualOverride));
    if (ud.ErrorPending) std::printf("robot reports an error - see the message log\n");
});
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

**Programs for several robots.** `RCSupportedFunctions` tells which functions the connected robot
offers; see [Profiles](Concepts-Profiles#programs-for-several-robot-types).

## When the values are valid

The RobotTask writes `UserData` in every cycle, at the end of its call. The values therefore
describe the telegram of the robot received in **this** cycle; a block that you call before the
RobotTask sees the values of the previous cycle.

| Members | Valid from |
|---|---|
| configuration and PLC identification | the rising edge of `Enable` of the RobotTask (taken from `ParCfg`) |
| robot identification, `RCSupportedFunctions` | `Initialized` (read by ReadRobotData during the start-up) |
| options of the robot | the configuration exchange of the start-up; updated while it stays active |
| state bits, `OperationMode`, `ActualOverride` | the first valid telegram of the robot; then in every cycle |
| positions | the first cycle after the cyclic position was configured and requested |

After a lost connection the state bits no longer describe the robot. Always combine them with
`Initialized` before you rely on them, as in `LampReady` above.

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
| `SafeReferencingRequiredSoon` / `SafeReferencingRequired` | the safety controller will soon ask / asks for a safe referencing ([MC_SafeReferencingFB](FunctionBlocks-Additional-MC_SafeReferencingFB)); plan it in a pause of the cell before it becomes required |
| `CollisionDetected` | a collision was detected |
| `RestartInProgress` / `RestartRequested` | the robot controller restarts or asks for a restart |

The bits come from the status word of the robot; robots that do not offer a bit leave it FALSE
(e.g. `IsBlending` on some robots). `Idle`, `Executing` and `Interrupted` are the three values of
the sequence state; exactly one of them is TRUE while the robot reports a valid state (see
[States](Concepts-States)).

## All members

The tables list every member of `UserData` and where its value comes from.

### Configuration

Copied from `ParCfg` of the RobotTask when it starts; they show what was really sent to the robot.

| Member | Type | Meaning | Source |
|---|---|---|---|
| `SynchronizationModes` | [SynchronizationModes](Structures-SynchronizationModes) | direction of the synchronization per data set, during and after the start-up | `ParCfg.Plc.Parameter` |
| `EnableSync` | [DataEnableSync](Structures-DataEnableSync) | which data sets are synchronized at all, derived from `SynchronizationModes` | `ParCfg.Plc.Parameter` |
| `ActivateTwoSequences` | BOOL | two telegram sequences are used | `ParCfg.Com.TwoSequences` |
| `LifeSignTimeOut` | TIME | supervision time of the LifeSign | `ParCfg.Com` |
| `DelayTime` | UINT | waiting time [ms] of the robot before the first motion of an empty queue starts | `ParCfg.Rob.Parameter` |
| `WaitForNrOfCmd` | UINT | number of motions the robot waits for to plan the blending | `ParCfg.Rob.Parameter` |
| `WaitAtBlendingZone` | BOOL | a single motion stops at the start of the blending zone instead of at the target | `ParCfg.Rob.Parameter` |
| `AllowSecSeqWhileSubprogram` | BOOL | switching to the secondary sequence is allowed while a subprogram runs | `ParCfg.Rob.Parameter` |
| `AllowDynamicBlending` | BOOL | blending is allowed around a CallSubprogram in the sequence | `ParCfg.Rob.Parameter` |
| `SyncReaction` | USINT | reaction of the robot to data that are not in step | `ParCfg.Rob.Parameter` |
| `SyncDelay` | UINT | delay [ms] before the robot applies `SyncReaction` | `ParCfg.Rob.Parameter` |
| `MessageLevel` | [MessageLevel](Enumerations-MessageLevel) | lowest severity the robot sends to the message buffer | `ParCfg.Rob.Parameter` |
| `LogLevel` | [LogLevel](Enumerations-LogLevel) | level of the library's logs and of the robot's server log | input `LogLevel` of the RobotTask |

### PLC identification

| Member | Type | Meaning | Source |
|---|---|---|---|
| `PLCManufacturedID` | UINT | manufacturer ID of the PLC | `ParCfg.Plc.Parameter.ManufacturedID` |
| `PLCOrderID` | STRING(20) | order number of the PLC | `ParCfg.Plc.Parameter.OrderID` |
| `PLCSerialNumber` | STRING(16) | serial number of the PLC | `ParCfg.Plc.Parameter.SerialNumber` |
| `PLCFirmwareVersion` | STRING(8) | firmware version of the PLC | `ParCfg.Plc.Parameter.FirmwareVersion` |
| `PLCInterfaceVersion` | STRING(8) | version of the client interface | `ParCfg.Plc.Parameter.InterfaceVersion` |
| `PLCLibraryVersion` | [VersionStruct](Structures-VersionStruct) | version of this library | constant of the library |

The PLC members are only as good as what you enter in `ParCfg.Plc.Parameter`; the robot may show
them in its own diagnostics.

### Robot identification

Read by [MC_ReadRobotDataFB](FunctionBlocks-Read-MC_ReadRobotDataFB) during the start-up; valid from `Initialized`.

| Member | Type | Meaning |
|---|---|---|
| `RCManufacturer` | STRING(20) | vendor of the robot controller |
| `RCOrderID` | STRING(20) | order number of the robot controller |
| `RCSerialNumber` | STRING(16) | serial number of the robot controller |
| `RASerialNumber` | STRING(16) | serial number of the robot arm |
| `RCFirmwareVersion` | STRING(12) | firmware of the robot controller, in the vendor's format |
| `RCInterpreterVersion` | [VersionStruct](Structures-VersionStruct) | version of the robot interpreter (the SRCI part of the robot) |
| `RCSRCIVersion` | [VersionStruct](Structures-VersionStruct) | version of the SRCI specification the robot implements (from the telegram header) |
| `AxisJointUsed`, `AxisExternalUsed` | [AxisJointUsed](Structures-AxisJointUsed), [AxisExternalUsed](Structures-AxisExternalUsed) | one bit per robot axis / external axis: TRUE = used |
| `AxisJointUnit`, `AxisExternalUnit` | [AxisJointUnit](Structures-AxisJointUnit), [AxisExternalUnit](Structures-AxisExternalUnit) | one bit per axis: TRUE = linear axis [mm], FALSE = rotary axis [°] |
| `RCSupportedFunctions` | [RCSupportedFunctions](Structures-RCSupportedFunctions) | one bit per function: TRUE = the robot offers it (see [Profiles](Concepts-Profiles)) |

Since library 1.5.6.0 `RCInterpreterVersion` holds the numbers the robot sends (major, minor,
patch). Up to 1.5.5.0 the version was decoded character by character, so `MinorVersion` and
`PatchVersion` were wrong.

### Connection

| Member | Type | TRUE when ... |
|---|---|---|
| `Initialized` | BOOL | the interface is initialized; commands can be sent |
| `Synchronized` | BOOL | all selected data sets are in step |
| `ToolDataSynchronizing` | BOOL | tool data are being compared / copied |
| `FrameDataSynchronizing` | BOOL | frame data are being compared / copied |
| `LoadDataSynchronizing` | BOOL | load data are being compared / copied |
| `WorkAreaDataSynchronizing` | BOOL | work areas are being compared / copied |
| `SWLimitsSynchronizing` | BOOL | software limits are being compared / copied |
| `DefaultDynamicsSynchronizing` | BOOL | default dynamics are being compared / copied |
| `ReferenceDynamicsSynchronizing` | BOOL | reference dynamics are being compared / copied |

If a start-up hangs between `Initialized` and `Synchronized`, the flag that stays TRUE names the
data set; see [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data).

### Robot state

From the status word in the header of every telegram; see [States](Concepts-States#status-word).

| Member | Type | Meaning |
|---|---|---|
| `Enabled` | BOOL | power state of the robot arm: drives on |
| `Idle`, `Executing`, `Interrupted` | BOOL | sequence state of the robot arm |
| `IsMoving` | BOOL | the axes move (only in `Executing`) |
| `IsBlending` | BOOL | the robot blends between two motions (only in `Executing`) |
| `Accelerating`, `Decelerating`, `ConstantVelocity` | BOOL | phase of the speed profile, if the robot reports it |
| `PrimarySequencePaused` | BOOL | buffered motions of the primary sequence are not processed |
| `InPrimaryPos` | BOOL | the robot stands on the path of the primary sequence |
| `SecondarySequenceActive` | BOOL | the secondary sequence is active |
| `ErrorPending` | BOOL | an error must be acknowledged |
| `RestartInProgress` | BOOL | the robot controller is restarting |
| `RestartRequested` | BOOL | the robot controller asks for a restart (e.g. after new software limits or a system variable) |
| `CollisionDetectionEnabled` | BOOL | collision detection is on ([MC_CollisionDetectionFB](FunctionBlocks-Additional-MC_CollisionDetectionFB)) |
| `CollisionDetected` | BOOL | a collision was detected |
| `OperationMode` | [OperationMode](Enumerations-OperationMode) | current operation mode of the robot (see [Operation modes](Concepts-OperationModes)) |
| `ActualOverride` | REAL | current speed override [%] |

### Options of the robot

Reported by the robot in the configuration exchange of the start-up. The `…Supported` members
tell whether the matching state bit above is used at all.

| Member | Type | Meaning |
|---|---|---|
| `BrakeTestRequired` | BOOL | a brake test is due ([MC_BrakeTestFB](FunctionBlocks-Additional-MC_BrakeTestFB)) |
| `SafeReferencingRequired` | BOOL | a safe referencing is due ([MC_SafeReferencingFB](FunctionBlocks-Additional-MC_SafeReferencingFB)) |
| `SafeReferencingRequiredSoon` | BOOL | a safe referencing will be due soon |
| `PathAccuracyMode` | BOOL | path accuracy mode is on ([MC_PathAccuracyModeFB](FunctionBlocks-Additional-MC_PathAccuracyModeFB)) |
| `AvoidSingularity` | BOOL | singularity avoidance is on ([MC_AvoidSingularityFB](FunctionBlocks-Additional-MC_AvoidSingularityFB)) |
| `StepModeExactStopActive` | BOOL | step mode with a stop at every target is active (see [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB)) |
| `StepModeBlendingActive` | BOOL | step mode with blending is active |
| `AcceleratingSupported` | BOOL | the robot reports `Accelerating` |
| `DeceleratingSupported` | BOOL | the robot reports `Decelerating` |
| `ConstantVelocitySupported` | BOOL | the robot reports `ConstantVelocity` |

### Position

Only filled when the cyclic position is configured for the start-up (`ParCfg.Rob.OptionalCyclic`)
and requested with [MC_ReadActualPositionCyclicFB](FunctionBlocks-Read-MC_ReadActualPositionCyclicFB).

| Member | Type | Meaning |
|---|---|---|
| `ReadingCartesianPosition` | BOOL | the Cartesian position is received in every cycle |
| `ReadingExtCartesianPosition` | BOOL | the Cartesian position of the external axes is received in every cycle |
| `ReadingJointPosition` | BOOL | the joint position is received in every cycle |
| `ReadingExtJointPosition` | BOOL | the position of the external axes is received in every cycle |
| `CartesianPosition` | [RobotCartesianPositionShort](Structures-RobotCartesianPositionShort) | current TCP position in the tool and frame chosen by ReadActualPositionCyclic |
| `ExtCartesianPosition` | [RobotCartesianPositionExt](Structures-RobotCartesianPositionExt) | current Cartesian position of the external axes |
| `JointPosition` | [RobotJointPositionShort](Structures-RobotJointPositionShort) | current joint values |
| `ExtJointPosition` | [RobotJointPositionExt](Structures-RobotJointPositionExt) | current values of the external axes |

To read the position once, without configuring cyclic data, use [MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB).
