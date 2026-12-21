# Versions and compatibility

## Which version fits which

| Part | Version | Notes |
|---|---|---|
| SRCI specification | specification V1.5.9 | the profile all parts are built for |
| SRCI interface (telegram) | major version 1 | compared at every connection; another major version is refused (`16#80A4`) |
| PLC library `RobotLibrary` | 1.5.x.0 | `1.5` = profile V1.5, `x` counts the releases of the library |
| Python client `srci-client` | 1.5.x (1.5.x.n) | generated from the PLC library 1.5.x.0 and numbered like it; a fourth digit `n` counts releases of the Python part only |
| C++ client `srci_client` | 1.5.x (1.5.x.n) | the same rule as for Python; available from 1.5.8 on, 1.5.8.1 is the current release |
| Robot controller | interpreter of the vendor | reports its versions in `UserData` (`RCFirmwareVersion`, `RCInterpreterVersion`, `RCSRCIVersion`) |

The PLC library, the Python client and the C++ client implement the same function blocks with the
same behaviour.

**One number for all.** Since release 1.5.8 the clients carry the version of the PLC library they
are generated from: `srci-client` **1.5.8** is generated from `RobotLibrary` **1.5.8.0** and behaves
like it, and so does the C++ client **1.5.8**. A correction that only concerns one client
(packaging, the runner, the TCP transport) is released as 1.5.8.1, 1.5.8.2, ... of this client – the
function blocks stay those of library 1.5.8.0. So the first three digits always tell you which
library behaviour you get; the fourth digit is counted by each client on its own.

| `RobotLibrary` | Python `srci-client` | C++ `srci_client` |
|---|---|---|
| 1.5.8.0 | 1.5.8 (and 1.5.8.n) | 1.5.8 (and 1.5.8.n) |
| 1.5.7.0 | 1.5.2 | – |
| 1.5.6.0 | 1.5.1 | – |
| 1.5.5.0 | 1.5.0 | – |

> [!IMPORTANT]
> With C++ use **1.5.8.1** or newer. In 1.5.8, blocks without parameters (for example
> [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB) and [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB)) could send their command again and again.

Up to 1.5.2 the Python client counted its own releases; the numbers 1.5.3 to 1.5.7 were left out when the
two were aligned.

Robots implement SRCI in different depths. What a robot offers is its **profile** (Core, Extended,
Optional) plus the functions it reports in `RCSupportedFunctions` – see
[Profiles](Concepts-Profiles) and the [vendor pages](Introduction-RobotVendors). A block that the
robot does not report ends with `ERR_FUNCTION_NOT_SUPPORTED`.

## Releases of the PLC library

| Version | Date | Main content |
|---|---|---|
| 1.5.8.0 | 2026-12-01 | start values of `ConfigMode` / `TurnMode` from the specification; changes of `ProcessingMode` while a command runs are reported; safe referencing bits in `UserData`; clearer errors on connection loss, register reset and too many stops |
| 1.5.7.0 | 2026-11-15 | telegram layout of SafeReferencing and ReadSafeReferencePosition as the robot controllers send them |
| 1.5.6.0 | 2026-11-14 | start values and behaviour checked against the specification V1.5.9 (about 30 corrections) |
| 1.5.5.0 | 2026-11-10 | restart of the RobotTask when the robot is still initialized from an earlier connection; GroupJog reports an aborted jog as `CommandAborted` |
| 1.5.4.0 | 2026-11-03 | four new blocks (`MC_MoveDirectCamFB`, `MC_ReadAnalogOutputFB`, `MC_ReadSafeReferencePositionFB`, `MC_SafeReferencingFB`); 40 corrections found with the validation against the SDK |
| 1.5.3.0 | 2026-10-25 | server logs (`MC_CreateServerLogFB`, `MC_ReadServerLogFB`) |
| 1.5.2.0 | 2026-10-23 | continuous and trigger commands can be deactivated again; corrections |
| 1.5.1.0 | 2026-10-18 | more than 100 corrections found while porting the library to Python and testing both against the SDK |
| 1.5.0.0 | 2026-09-19 | first release for the profile V1.5; license MIT |

Every release lists its corrections in the changelog of the library and of the clients.

## Changes of behaviour you may notice

When you update from an older library, these corrections change what your program sees. They make
the blocks behave as the specification describes; check your program where it relies on the old
behaviour. The guide [Updating to a new version](Guide-Upgrading) turns this list into
search terms and actions.

| Since | What changed |
|---|---|
| 1.5.8.0 | **ConfigMode and TurnMode:** motion blocks start with `ConfigMode` SAME (shoulder, elbow, wrist) and `TurnMode` FREE, the defaults of the specification (before: use the configuration / turn number of the target). Set both explicitly if your taught positions rely on their configuration. See [Positions and coordinate systems](Concepts-PositionsAndFrames). |
| 1.5.8.0 | **ProcessingMode changed while a command runs:** a continuous or trigger command reports `16#6650` (change not applied); a new rising edge reports `16#7606` / `16#7607` or `16#6651` / `16#6652`; a command that runs once ends with `16#8609`. See [Sequences](Concepts-Sequences). |
| 1.5.8.0 | **RobotTask reset while commands run:** every block that still waits ends at once with `16#8617` (axes group cleared during execution) instead of `16#8612` or a timeout. |
| 1.5.8.0 | **Stops:** more than 15 `GroupStop` / `GroupInterrupt` in one cycle are a fatal error `16#9001`; the RobotTask stops the connection and must be enabled again. |
| 1.5.8.0 | **Tool, frame and load numbers** of commands are checked against what the robot reports (`HighestToolIndex`, ...), not against the PLC limits; `16#8413` / `16#8415` mean "not available on the robot". |
| 1.5.8.0 | **Connection lost:** reported as `ERR_CONNECTION_LOST` (`16#8AAD`). Two active commands in one sequence without blending give `16#7051`, more the error `16#8009`. |
| 1.5.8.0 | **New outputs** `SafeReferencingRequired` / `SafeReferencingRequiredSoon` in `UserData` (bit field of the configuration exchange; before, these bits were misread as `ConstantVelocitySupported`). Tool 0 (flange) and frame 0 (world) are `Available` after the initialization. |
| 1.5.8.0 | **Cyclic data:** optional cyclic data that leave no room for a telegram sequence give `16#80A6` at the start-up (before: the start-up waited). |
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

## Known limitations

| Topic | Behaviour |
|---|---|
| New edge while `Busy` | A new rising edge of `Execute` while a motion block is `Busy` is ignored (no new command). This is intended: every command gets its own answer; use a second instance for a second command. |
| Free drive | [MC_FreeDriveFB](FunctionBlocks-Additional-MC_FreeDriveFB) runs in the primary sequence and aborts an interrupted motion; the specification wants the secondary sequence, which the robot controllers do not accept yet. |

## See also

[Commissioning](Guide-Commissioning) · [Profiles](Concepts-Profiles) · [Error IDs](Reference-ErrorIDs)
