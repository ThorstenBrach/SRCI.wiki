# Updating to a new version

New versions of the PLC library and of the Python and C++ clients correct errors and follow the
specification more closely. Some corrections change what your program sees – a start value, an
error code, the moment an output changes. This guide shows how to update safely and lists, per
version, what to check in your program.

The complete list of changes per version is on [Versions](Reference-Versions).

## Which version to install

The PLC library `RobotLibrary` and the Python client `srci-client` have **the same version
number**: `srci-client` {{clientversion}} is generated from `RobotLibrary` {{libversion}} and
behaves like it. A release that only concerns Python gets a fourth digit ({{clientversion}}.1,
{{clientversion}}.2, ...); its function blocks are still those of the library {{libversion}}. The C++
client follows the same rule and counts its fourth digit on its own; the current release is
{{cppversion}}.

- Use library and client **of the same first three digits** in one plant, for example a PLC cell
  and a Python or C++ test program for the same robot. Then both behave the same.
- In Python, pin the behaviour of the library version and still get the Python-only fixes
  ({{clientversion}}, {{clientversion}}.1, ..., but not the next library version):

  ```text
  srci-client~={{clientversion}}.0
  ```
- In C++ the version is fixed by the tag in `FetchContent` (`GIT_TAG v{{cppversion}}`) or by the
  package you unpacked; nothing changes until you change it.

## Five steps

{{figure gd_upgrade_steps}}

1. **Read** the behaviour changes of *all* versions between yours and the new one
   ([Versions](Reference-Versions#changes-of-behaviour-you-may-notice)) – also the ones you skip.
2. **Search** your program for the inputs, outputs and codes they name (the tables below give the
   search terms).
3. **Set explicitly** every value your program relied on. A program that sets all parameters of
   its motions itself is not affected by new start values.
4. **Build and simulate** without the robot: the library checks many values before anything is
   sent; new checks show up here as errors with `ErrorAddTxt`.
5. **Test at the robot** with low override, step by step, the first time with every motion of the
   cell. Check especially arm poses (configuration) and the reaction to errors.

**Installing.** PLC: install the new `RobotLibrary` (and the matching `RobotLibrarySysDep`) in the
library repository and select the version in the Library Manager of your project (see
[TwinCAT](GettingStarted-TwinCAT#1-install-the-library) / [CODESYS](GettingStarted-CODESYS#1-install-the-library)).
Python: `pip install --upgrade srci-client`. C++: change `GIT_TAG` in your `CMakeLists.txt`, or unpack
the new package and set `CMAKE_PREFIX_PATH` to it, then configure and build your program completely
again (headers and library must be of the same version; with the DLL also copy the new DLL).

## What to check, per version

### To 1.5.8 (library 1.5.8.0)

| Search for | Why | What to do |
|---|---|---|
| motion blocks without `ConfigMode` / `TurnMode` | the start values are now `SAME` / `FREE` (before `USE_CONFIG` / `USE_TURN_NUMBER`) | taught positions that must be reached with their stored arm pose: set `USE_CONFIG` / `USE_TURN_NUMBER` explicitly |
| `ProcessingMode`, `SequenceFlag` changed in the program | a change while the block is `Busy` is now reported (`16#8609`, `16#7606`, `16#6650`, ...) | change them only while the block is idle; end continuous commands with `DEACTIVATE` first ([Sequences](Concepts-Sequences#changing-processingmode-while-a-command-runs)) |
| error handling that expects `16#8612` or a timeout after a connection loss | waiting blocks now end at once with `16#8617` | treat `16#8617` as a consequence of the RobotTask ([Error handling](Guide-ErrorHandling)) |
| `GroupStop` / `GroupInterrupt` started from a loop | more than 15 in one cycle are now the fatal error `16#9001` | one rising edge per stop |
| tool / frame numbers above the PLC limits | numbers are checked against the robot now, not against `TOOL_MAX` / `FRAME_MAX` | none, unless you relied on the PLC check |
| `UserData.ConstantVelocitySupported` | was wrong when the robot sent the safe referencing bits; new `SafeReferencingRequired(Soon)` | use the new flags for safe referencing |

### To 1.5.7.0

| Search for | Why | What to do |
|---|---|---|
| `ReadSafeReferencePositionRecvData.CartesianPositionExt` | removed; the external axes follow J6 | read the external axes from the joint position |

### To 1.5.6.0

| Search for | Why | What to do |
|---|---|---|
| `ChangeSpeedOverride`, `GroupJog` without `Override` | start value 10 % (was 5 %) | set the override explicitly |
| read blocks for tool, frame, load without a number | start value 1 (was 0) | set the number |
| `ReadActualPositionCyclic` | reads Cartesian **and** joint position by default | set the flag of a position you do not configure to FALSE |
| `WriteRobotDefaultDynamics`, `WriteRobotReferenceDynamics` | start values -1 (= do not change, was 0) | none – unset values keep the robot's values now |
| `MoveTime` above 65.535 s, `ReturnToPrimary.DistanceLimit` | now refused | keep the values in range |
| `START_POSITION_TCP_VELOCITY_ABSOLUTE`, error ID names | renamed | use the new names |
| `MoveAxesAbsoluteParCmd.ConfigMode` | removed (joint motions have no configuration) | delete the assignment |
| blocks whose `AxesGroup` changes while busy | now `ERR_AXESGROUP_CHANGED` (`16#8614`) | one axes group per instance |

### To 1.5.4.0 and 1.5.5.0

| Search for | Why | What to do |
|---|---|---|
| Enable blocks that wait for `Enabled` to fall | `Enabled` falls in the same cycle as `Enable` | no waiting needed |
| `GroupJog` without evaluation of `CommandAborted` | an aborted jog is now reported | evaluate it |
| `RobotTask.ParCfg` `AxesGroupID` | 0 ... 15, a second RobotTask on the same group is refused | one RobotTask per axes group |
| write blocks for tool / frame / load data | the PLC copy keeps the old value when the robot refuses | none |

## See also

[Versions](Reference-Versions) · [Error handling](Guide-ErrorHandling) ·
[Motion parameters](Concepts-MotionParameters) · [Commissioning](Guide-Commissioning)
