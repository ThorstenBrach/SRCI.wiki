# Profiles

Not every robot can do everything. The SRCI specification therefore groups the functions into
**profiles**. A robot vendor states which profile its interpreter supports; the library learns at
start-up which functions the robot really offers (`AxesGroup.State.RobotData.RCSupportedFunctions`,
read during the initialization of [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB)).

| Profile | Meaning |
|---|---|
| **Core** | The minimum every SRCI robot supports: initialization, enabling, the basic motions (axes, direct, linear), jogging, stopping, interrupting, reading and writing tools, frames and loads, messages. |
| **Extended** | Everything of Core plus relative and offset motions, circles, digital I/O and registers, triggers, kinematic calculations and subprograms. |
| **Optional** | Single functions a vendor may offer in addition: work areas, conveyor tracking, force control, splines, superimposed motions, measuring inputs and more. |

A block whose function the robot does not support ends with an error of the library before
anything is sent. Within a supported function, single parameter values can still be optional
(column *M/O* of the parameter tables).

{{profiles}}
