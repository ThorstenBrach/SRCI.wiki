# FAQ

## General

**Does my robot support SRCI?**
SRCI runs on the robot controller as an option (the *robot interpreter*) of the robot vendor. Ask
the vendor for it and for the GSDML file. Which functions a robot offers depends on its
[profile](Concepts-Profiles): every SRCI robot has the Core profile, many offer more. After the
connection is set up, `AxesGroup.State.RobotData` lists the supported functions. The
[robot vendor pages](Introduction-RobotVendors) collect what is known about individual robots.

**PLC, Python or C++ – which one should I use?**
Use the PLC library when the robot is part of a machine that a PLC controls anyway: it runs in
real time on the fieldbus. Use Python for test benches, laboratory setups, data collection or
tools such as a teach pendant. Use C++ when the robot belongs to an application that is written in
C++, for example a machine control on an industrial PC or an image processing system. All three have
the same blocks, so you can move programs and knowledge from one to the other.

**Which version of SRCI does the library implement?**
The specification V1.5.9. The library is independent of the vendor; the robot reports its own SRCI version
when the connection is set up, and the RobotTask refuses a robot with a different major version.

**Is SRCI a safety interface?**
No. Emergency stop, protective stop, safe speeds and safe zones belong to the safety controller of
the robot or a safety PLC. The [work areas](FunctionBlocks-WorkAreas-MC_WriteWorkAreaFB) of SRCI are
not safety functions either.

## Connection

**All blocks end with `ERR_COMMANDS_NOT_ENABLED`.**
The RobotTask is not initialized. Check that it is called in every cycle, that `Enable` is TRUE,
that `RobotInData` / `RobotOutData` are linked to the robot and that the telegram lengths match.
See [RobotTask and initialization](Concepts-RobotTask).

**The connection keeps getting lost (`ERR_LIFESIGN_TIMEOUT_0x80A5`).**
The LifeSign of one side did not change in time. Increase `ParCfg.Com.LifeSignTimeOut`
(default 50 ms), check the cycle time of the PLC task and of the fieldbus, and with Python or C++
the load of the computer. Some robots stop their LifeSign for a few hundred milliseconds after an error;
500 ms are a safe value.

**Can I control several robots?**
Yes: one `MC_RobotTaskFB` and one `AxesGroup` for each robot, each with its own I/O area. A command
block belongs to the robot whose `AxesGroup` it gets.

**Can Python or C++ talk to the robot without a PLC?**
Only if the robot controller offers SRCI over TCP/IP. Usually the robot is a PROFINET device; then
a PLC is needed as bridge between TCP/IP and PROFINET (see
[SRCI_SERVER_BRIDGE_TCP_IP](https://github.com/ThorstenBrach/SRCI_SERVER_BRIDGE_TCP_IP)).

## Motion

**The robot refuses a motion with `16#8E..`.**
An optional value is not supported by this robot, typically a `BlendingMode`, `TurnMode` or
`ConfigMode`. Use a value the robot supports; the [Error IDs](Reference-ErrorIDs#optional) name the
parameter.

**The robot stops at every point. How do I get a continuous path?**
Send the next motion before the previous one is done (`AbortingMode` BUFFER) and set a
`BlendingMode` other than `EXACT_STOP`. The robot then blends from one motion into the next. See
[Motion parameters](Concepts-MotionParameters) and `start` / `wait_done` in Getting started for
[Python](GettingStarted-Python#4-several-moves-and-blending) and [C++](GettingStarted-Cpp#5-several-moves-and-blending).

**After a stop the motions stay `CommandInterrupted`.**
Acknowledge the error ([MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB)), enable the robot again and continue with
[MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB). If the robot was moved away from its path in between, bring it back
with [MC_ReturnToPrimaryFB](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB) first.

**Why should I set parameters that have a default value?**
Some start values of the library are not valid for every robot (for example a rate of 0 or an
enumeration that starts at a value the robot does not accept). The block pages point out
such parameters – set them in your program.

## Python

**Is Python fast enough?**
For SRCI it is: the robot plans and interpolates the motion itself, Python only sends commands.
The cycle (default 10 ms) must stay well below the LifeSign timeout; a short pause of the
operating system is tolerated if the timeout is generous.

**Can I test without a robot?**
The library is tested automatically against a simulated robot controller. That simulator is not
part of the public packages. Without a robot you can still run your program against your own
`LoopbackTransport` (see [Python API](Python-API#transports)).

## C++

**Which compilers and systems are supported?**
Every C++17 compiler with CMake 3.16 or newer: Visual Studio 2022, GCC, Clang, on Windows and
Linux. The library has no further dependencies. The ready-made packages are for Visual Studio 2022 or
newer and for GCC on Ubuntu 22.04 or newer; for everything else build the source code.

**Source code, static library or DLL?**
`FetchContent` with the source code is the simplest way and works everywhere. The ready-made package
saves the first long build. Take the DLL only if several programs share it or if you want to exchange it
without building your program again; otherwise the static library gives you one single file. See
[Getting started: C++](GettingStarted-Cpp#1-install).

**Can I use it in a real-time task?**
Yes, without the background thread: call `RobotProgram::step(in, out)` once per cycle in your own
task and exchange the two telegrams yourself, see [C++ API](Cpp-API#robotprogram). The real-time
behaviour then depends on your operating system.

**My program crashes a moment after `client.start(...)`.**
The block was probably a local variable that no longer exists, while the cycle still calls it.
Create blocks that keep running with `client.create<FB>()`.

**Can I use OPC UA?**
Not yet in C++; the Python client has an OPC UA transport. You can write your own class derived from
`Transport`.

## Help

Report problems and questions as an issue in the
[SRCI repository](https://github.com/ThorstenBrach/SRCI_CLIENT_PLC/issues) (PLC library and wiki), in
[SRCI_CLIENT_PY](https://github.com/ThorstenBrach/SRCI_CLIENT_PY/issues) (Python) or in
[SRCI_CLIENT_CPP](https://github.com/ThorstenBrach/SRCI_CLIENT_CPP/issues) (C++). The log of the
library (`SystemLog`) and the messages of the robot (`MessageLog`) help a lot.
