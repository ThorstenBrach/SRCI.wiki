## How it works

Reads the **fixed data of the robot**: manufacturer (`RCManufacturer`), order and serial numbers
of controller and arm, firmware and interface version (`RCFirmwareVersion`,
`RCInterpreterVersion`), the unique `RobotID` of the arm, which joints and external axes are used
and whether each one is linear [mm] or rotary [°] (`AxisJointUsed`, `AxisExternalUsed`,
`AxisJointUnit`, `AxisExternalUnit`), the cycle time of the interpreter [ms]
(`InterpreterCycleTime`) and the list of functions the robot supports (`RCSupportedFunctions`).

You normally **do not call this block yourself**: the {{fb MC_RobotTaskFB}} runs it once during the
initialization; the result is in `AxesGroup.State.RobotData`. Call it only if you want to read the
data again.

**RCSupportedFunctions** is the key to the profiles: every block checks its bit before it sends
its command. If the robot does not support the function, the block ends at once with
`ERR_FUNCTION_NOT_SUPPORTED`, without asking the robot. `ExchangeConfiguration`, `ReadRobotData`
and `ReadMessages` are always marked as supported, because the connection needs them. Check the
list before you design a cell around an optional function – see [Profiles](Concepts-Profiles)
and the vendor pages.

The check at the start-up:

{{figure ca_profile_check}}

**When to use the data.** Show manufacturer, serial number and firmware on a service screen, log
them with production data, check `RobotID` to detect an exchanged arm, or scale displays with the
axis units. `InterpreterCycleTime` tells how often the robot works on new commands.

<!-- parameters -->

## Examples

The RobotTask reads the robot data once while connecting; read them from the axes group:

```iecst
Manufacturer := AxesGroup.State.RobotData.RCManufacturer;
CycleTime    := AxesGroup.State.RobotData.InterpreterCycleTime;            // [ms]
CanJog       := AxesGroup.State.RobotData.RCSupportedFunctions.GroupJog;
```

### Python

```python
rd = client.program.axes_group.State.RobotData
print(rd.RCManufacturer, rd.RobotID, rd.InterpreterCycleTime)
print("jog supported:", rd.RCSupportedFunctions.GroupJog)
```

### C++

```cpp
const auto& rd = client.program().axes_group.State.RobotData;
std::printf("%s, cycle time %d\n", rd.RCManufacturer.c_str(), int(rd.InterpreterCycleTime));
std::printf("jog supported: %s\n", rd.RCSupportedFunctions.GroupJog ? "yes" : "no");
```

## See also

{{fb MC_RobotTaskFB}} · {{fb MC_ExchangeConfigurationFB}} · [Profiles](Concepts-Profiles) · [RobotTask and initialization](Concepts-RobotTask#the-start-up-sequence)
