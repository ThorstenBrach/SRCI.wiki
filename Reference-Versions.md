# Versions and compatibility

## Which version fits which

| Part | Version | Notes |
|---|---|---|
| SRCI specification | specification V1.5.9 | the profile all parts are built for |
| SRCI interface (telegram) | major version 1 | compared at every connection; another major version is refused (`16#80A4`) |
| PLC library `RobotLibrary` | 1.5.x.y | `1.5` = profile V1.5, `x.y` counts the releases of the library |
| Python client `srci-client` | 1.5.z | generated from the PLC library; `1.5` = profile V1.5, `z` counts the releases of the client |
| Robot controller | interpreter of the vendor | reports its versions in `UserData` (`RCFirmwareVersion`, `RCInterpreterVersion`, `RCSRCIVersion`) |

The PLC library and the Python client implement the same function blocks with the same behaviour.
A Python client is generated from one library version and names it in its changelog; the client
1.5.0 is generated from the library 1.5.5.0, 1.5.1 from 1.5.6.0 and 1.5.2 from 1.5.7.0.

Robots implement SRCI in different depths. What a robot offers is its **profile** (Core, Extended,
Optional) plus the functions it reports in `RCSupportedFunctions` – see
[Profiles](Concepts-Profiles) and the [vendor pages](Introduction-RobotVendors). A block that the
robot does not report ends with `ERR_FUNCTION_NOT_SUPPORTED`.

## Releases of the PLC library

| Version | Date | Main content |
|---|---|---|
| 1.5.7.0 | 2026-11-15 | telegram layout of SafeReferencing and ReadSafeReferencePosition as the robot controllers send them |
| 1.5.6.0 | 2026-11-14 | start values and behaviour checked against the specification V1.5.9 (about 30 corrections) |
| 1.5.5.0 | 2026-11-10 | restart of the RobotTask when the robot is still initialized from an earlier connection; GroupJog reports an aborted jog as `CommandAborted` |
| 1.5.4.0 | 2026-11-03 | four new blocks (`MC_MoveDirectCamFB`, `MC_ReadAnalogOutputFB`, `MC_ReadSafeReferencePositionFB`, `MC_SafeReferencingFB`); 40 corrections found with the validation against the SDK |
| 1.5.3.0 | 2026-10-25 | server logs (`MC_CreateServerLogFB`, `MC_ReadServerLogFB`) |
| 1.5.2.0 | 2026-10-23 | continuous and trigger commands can be deactivated again; corrections |
| 1.5.1.0 | 2026-10-18 | more than 100 corrections found while porting the library to Python and testing both against the SDK |
| 1.5.0.0 | 2026-09-19 | first release for the profile V1.5; license MIT |

Every correction is marked in the code with `// ST-FIX Fnn` and listed in the changelog of the
library.

## Changes of behaviour you may notice

When you update from an older library, these corrections change what your program sees. They make
the blocks behave as the specification describes; check your program where it relies on the old
behaviour.

| Since | What changed |
|---|---|
| 1.5.7.0 | **SafeReferencing:** a reserved byte follows `ToolNo` (as the robot controllers expect); `ReadSafeReferencePosition` reads the external axes directly after J6, `ReadSafeReferencePositionRecvData.CartesianPositionExt` is removed. |
| 1.5.6.0 | **Start values from the specification:** override of ChangeSpeedOverride and GroupJog 10 % (was 5 %); tool / frame / load number of the read blocks 1 (was 0); ReadActualPositionCyclic reads Cartesian and joint position by default (set the flag of an area you do not configure to FALSE); work area type BOX; superimposed dynamics and Write…Dynamics -1 (= do not change). |
| 1.5.6.0 | **Checks:** `MoveTime` above 65.535 s, an invalid `DistanceLimit` of ReturnToPrimary and trigger modes of ReadActualTCPVelocity are refused; `ERR_AXESGROUP_CHANGED` when the `AxesGroup` changes while a block is busy. |
| 1.5.6.0 | **RobotTask:** a refused write of the start-up synchronization is a warning, the start-up goes on; no false lifesign timeout after a short disable. |
| 1.5.6.0 | **Renamed:** `TriggerCondition.START_POSITION_TCP_VELOCITY_ABSOLUTE` (was `…VELOCIT…`), error IDs with one name per value; `MoveAxesAbsoluteParCmd.ConfigMode` removed. |
| 1.5.5.0 | **GroupJog:** when the robot aborts a jog, the block shows `CommandAborted` (before: nothing). |
| 1.5.5.0 | **RobotTask:** if the robot is still initialized from an earlier connection, the RobotTask resets the interface and starts normally (before: it could hang). |
| 1.5.4.0 | **Enable blocks:** `Enabled` falls in the same cycle as `Enable` (before: only after the answer of the robot). |
| 1.5.4.0 | **ReturnToPrimary:** `Enable` FALSE really stops the robot; the block shows `CommandAborted` for one cycle. |
| 1.5.4.0 | **Write tool / frame / load data:** when the robot refuses the value, the PLC copy is not changed any more. |
| 1.5.4.0 | **RobotTask:** an invalid or not allowed synchronization mode gives only a warning for this data set (before: an error that stopped the start-up). |
| 1.5.4.0 | **RobotTask:** `AxesGroupID` 0 … 15 (default 0); a second RobotTask on the same axes group or telegram buffers is refused. |
| 1.5.4.0 | **WriteIntegers:** negative values are accepted. |
| 1.5.4.0 | **Motion blocks with an EmitterID:** `OutCmd.FollowID` is the ID the triggered actions report as `OriginID`. |
| 1.5.2.0 | **Continuous and trigger commands** end with a new rising edge and `ProcessingMode` *deactivate*. |

## Known open points

These points are known in the current version and will be corrected in a later one:

| | |
|---|---|
| F113 | A new rising edge of `Execute` while a motion block is `Busy` is ignored (no new command). This is intended: every command gets its own answer; use a second instance for a second command. |
| F167 | [MC_FreeDriveFB](FunctionBlocks-Additional-MC_FreeDriveFB) runs in the primary sequence and aborts an interrupted motion; the specification wants the secondary sequence, which the robot controllers do not accept yet. |

## See also

[Commissioning](Guide-Commissioning) · [Profiles](Concepts-Profiles) · [Error IDs](Reference-ErrorIDs)
