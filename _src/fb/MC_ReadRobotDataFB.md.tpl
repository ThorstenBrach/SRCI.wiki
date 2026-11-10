## How it works

Reads the fixed data of the robot: manufacturer, controller and firmware, robot ID, the used axes
and their units, the cycle time of the interpreter and the list of functions the robot supports.

{{fb MC_RobotTaskFB}} runs it once during the initialization; the result is in
`AxesGroup.State.RobotData`. You only call it yourself if you want to read it again.

`RCSupportedFunctions` is checked by every block before it sends its command: if the robot does
not support a function, the block ends with an error at once, without asking the robot.

<!-- parameters -->

## Examples

The RobotTask reads the robot data once while connecting; read them from the axes group:

```iecst
Manufacturer := AxesGroup.State.RobotData.RCManufacturer;
CycleTime    := AxesGroup.State.RobotData.InterpreterCycleTime;
```

### Python

```python
rd = client.program.axes_group.State.RobotData
print(rd.RCManufacturer, rd.RobotID, rd.InterpreterCycleTime)
```

## See also

{{fb MC_RobotTaskFB}} · [Profiles](Concepts-Profiles)
