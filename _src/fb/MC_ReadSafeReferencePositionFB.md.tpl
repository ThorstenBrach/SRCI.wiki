## How it works

Reads a **safe reference position** of the robot. These joint positions are defined during the
safety commissioning of the robot; the safety controller uses them to check that the position
measurement of the axes is still correct. The block only reads – it does not move the robot.

- `ParCmd.Index` (1 … n, default 1) selects the position; `0` is invalid.
- `OutCmd.Position` returns the joint position, `OutCmd.NumberOfPositions` how many reference
  positions are defined (0: none).
- The command runs in the parallel buffer: it works while motions are running and without power.

Typical use: read all reference positions once (Index 1 … `NumberOfPositions`) and hand each of
them to {{fb MC_SafeReferencingFB}}.

The figure shows this sequence with two reference positions:

{{figure fbb_safe_referencing}}

<!-- parameters -->

## Examples

<!-- st ReadRef -->
ReadRef.ParCmd.Index := 1;
<!-- done -->
RefPos[1]      := ReadRef.OutCmd.Position;
RefPosCount    := ReadRef.OutCmd.NumberOfPositions;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadSafeReferencePositionFB

read = MC_ReadSafeReferencePositionFB()
read.ParCmd.Index = 1
out = client.execute(read).OutCmd
positions = [out.Position]
for index in range(2, out.NumberOfPositions + 1):
    read = MC_ReadSafeReferencePositionFB()
    read.ParCmd.Index = index
    positions.append(client.execute(read).OutCmd.Position)
```

### C++

```cpp
MC_ReadSafeReferencePositionFB read;
read.ParCmd.Index = 1;
client.execute(read);
const int count = read.OutCmd.NumberOfPositions;
std::vector<RobotJointPosition> positions{read.OutCmd.Position};
for (int index = 2; index <= count; ++index) {
    read.ParCmd.Index = static_cast<USINT>(index);
    positions.push_back(client.execute(read).OutCmd.Position);
}
```

## See also

{{fb MC_SafeReferencingFB}} · {{fb MC_BrakeTestFB}} · [Operation modes and safety](Concepts-OperationModes)
