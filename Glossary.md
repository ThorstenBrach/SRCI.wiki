# Glossary

| Term | Meaning |
|---|---|
| **ACR** | *Active command register*: the list of all open commands of one robot, managed by the RobotTask. Its size is the library parameter `ACTIVE_CMD_REGISTER_ENTRIES_MAX`. |
| **AxesGroup** | The variable that connects the RobotTask and all blocks of one robot: state, robot data, messages, command register. |
| **Blending** | Rounding the transition between two motions, so that the robot does not stop at the point in between. See [Motion parameters](Concepts-MotionParameters). |
| **Client** | The side that sends the commands: the PLC with this library, or the Python or C++ program. |
| **CmdType** | The number of a command in the telegram, shown as *Command type* on every block page. |
| **Core / Extended / Optional** | The [profiles](Concepts-Profiles): which functions a robot must or may offer. |
| **Emitter / Listener** | IDs that connect a trigger function (emitter) with the actions that react to it (listener). See [Triggers](Concepts-Triggers). |
| **ExecMode** | Whether a command runs in parallel to the motions or waits in a sequence. |
| **FastStop** | A counter in the cyclic part of every telegram; raising it makes the robot stop at once, without waiting for a command (used by [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB)). |
| **Frame** | A user coordinate system, e.g. on a table or fixture. Positions are given in a frame. |
| **GSDML** | The device description file of a PROFINET device; the robot vendor supplies it. |
| **HoldToRun** | Input of [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB): buffered motions only run while it is TRUE; needed in T1/T2 External. |
| **LifeSign** | A counter in every telegram that changes each cycle. If it stops, the connection counts as lost. |
| **Load** | Mass, centre of gravity and inertia of what the robot carries. |
| **M / O** | Mandatory / optional: whether a robot must support a parameter or value. |
| **Override** | Speed scaling of the robot in percent, applied to all motions. |
| **ParCmd / OutCmd** | The parameters of a command and the results it returns, as structures of each block. |
| **ParCfg** | The configuration of the RobotTask. |
| **PROFINET** | The Ethernet fieldbus that usually carries SRCI between PLC and robot controller. |
| **RA** | Robot arm: the mechanics and drives. |
| **RC** | Robot controller: the controller of the robot vendor. |
| **RI** | Robot interpreter: the SRCI software of the vendor on the robot controller (the server). |
| **RobotTask** | [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB): the block that runs the connection to one robot. |
| **Sequence** | A queue of commands that the robot executes one after the other; there is a primary and a secondary sequence. See [Sequences](Concepts-Sequences). |
| **Server** | The side that executes the commands: the robot controller with its robot interpreter. |
| **Synchronization** | Keeping tools, frames, loads and other data the same in the PLC and in the robot. |
| **T1 / T2 / AUTO (External)** | Operation modes: manual reduced speed, manual full speed, automatic. See [Operation modes](Concepts-OperationModes). |
| **TCP** | *Tool center point*: the working point of the tool. (In "TCP/IP" the same letters stand for the network protocol.) |
| **Telegram** | The block of bytes exchanged in each direction in every cycle. See [Architecture](Concepts-Architecture#the-telegram). |
| **Tool** | Position and orientation of the TCP relative to the flange of the robot. |
| **Trigger** | An event (position on the path, input, error, ...) that starts an action on the robot without waiting for the PLC. |
| **Turn number** | For axes that can turn more than one revolution: which revolution a position is meant in. |
| **Work area** | A space or joint range the robot must not leave or enter; not a safety function. |
