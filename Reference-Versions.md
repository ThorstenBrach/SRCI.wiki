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
1.5.0 is generated from the library 1.5.5.0.

Robots implement SRCI in different depths. What a robot offers is its **profile** (Core, Extended,
Optional) plus the functions it reports in `RCSupportedFunctions` – see
[Profiles](Concepts-Profiles) and the [vendor pages](Introduction-RobotVendors). A block that the
robot does not report ends with `ERR_FUNCTION_NOT_SUPPORTED`.

## Releases of the PLC library

| Version | Date | Main content |
|---|---|---|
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
| F113 | A new rising edge of `Execute` while a motion block is `Busy` is ignored (no new command). |
| F116 | `ERR_AXESGROUP_CHANGED` is not reported when the `AxesGroup` input changes while a block is busy. |
| F117 | The default override of [MC_ChangeSpeedOverrideFB](FunctionBlocks-BasicMove-MC_ChangeSpeedOverrideFB) is 5 %; the specification names 10 %. Set it explicitly. |
| F125 | The warning `WARN_CYCLIC_DATA_DISABLED_STILL_ACTIVE` is not reported. |
| F126 | The default and reference dynamics start with 0.0 instead of "do not change"; set all values explicitly when you write them. |

## See also

[Commissioning](Guide-Commissioning) · [Profiles](Concepts-Profiles) · [Error IDs](Reference-ErrorIDs)
