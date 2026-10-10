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
