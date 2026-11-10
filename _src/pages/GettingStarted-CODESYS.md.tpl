# Getting started: CODESYS

The program is the same as in TwinCAT; this chapter shows what is different in CODESYS V3.5:
installing the library, the PROFINET controller and the system time. Read
[Getting started: TwinCAT](GettingStarted-TwinCAT) for the declarations, the call of the blocks
and the first motion – the code there works in CODESYS as well, except the system time.

> [!WARNING]
> The robot moves. Make sure that the working area is clear and that the safety functions of the
> robot work before you start a motion. SRCI is not a safety interface.

## What you need

| | |
|---|---|
| PLC | CODESYS V3.5 with a runtime, e.g. CODESYS Control Win, Control for Linux or a PLC with CODESYS runtime |
| PROFINET controller | **CODESYS PROFINET Controller SL** (licensed per target) |
| Robot | robot controller with the SRCI option of the vendor and its **GSDML** file |
| Library | `RobotLibrary.library` and `RobotLibrarySysDep_3S.library` from the [SRCI repository](https://github.com/ThorstenBrach/SRCI_CLIENT_PLC) |

## 1. Install the library

1. **Tools → Library Repository → Install** and choose `RobotLibrary.library` and
   `RobotLibrarySysDep_3S.library`.
2. In the **Library Manager** of the application: **Add Library → Robotics → SRCI →
   RobotLibrary**.

The placeholder `RobotLibrarySysDep` of the library is resolved by `RobotLibrarySysDep_3S`, the
CODESYS variant of the platform functions. Install only this one, not the TwinCAT variant. If the
Library Manager shows the placeholder as unresolved, set it under **Placeholders**.

[Library parameters](Reference-Constants#parameters) such as `TOOL_MAX` are set in the Library
Manager: select `RobotLibrary` and open the tab *Library Parameters*.

## 2. Configure PROFINET

1. Add **Ethernet** to the device and choose the network adapter connected to the robot, then
   **PROFINET IO Controller** below it.
2. Install the GSDML of the robot (**Tools → Device Repository → Install**) and add the robot
   below the controller. Set station name and IP address as on the robot controller.
3. Add the SRCI input and output modules (usually 256 bytes each, or several smaller modules).
4. Use the task of your robot program as **bus cycle task** of the PROFINET controller, so that
   a telegram goes out in the cycle in which the RobotTask wrote it.

Map the modules to the arrays `RobotIn` / `RobotOut` in the **I/O Mapping** of the modules
(*Map to existing variable*). If the module data are shown as single bytes or words, map them
in the order of the telegram. The telegram length must be the same as in
`ParCfg.Com.TelegramLengthPlcToRob` / `TelegramLengthRobToPlc` and on the robot.

Instead of `AT %I*` / `%Q*` you can also declare the arrays without an address and map them in
the I/O Mapping:

```iecst
VAR_GLOBAL
  RobotIn  : ARRAY[0..255] OF BYTE;   // mapped to the input module of the robot
  RobotOut : ARRAY[0..255] OF BYTE;   // mapped to the output module of the robot
END_VAR
```

## 3. Program

Declarations, configuration, the call of the command blocks and of the RobotTask and the first
motion are the same as in [TwinCAT](GettingStarted-TwinCAT#3-declare-the-robot). Only the
system time is read differently, e.g. with the library **SysTimeRtc**:

```iecst
VAR
  Result    : RTS_IEC_RESULT;
  CurrentDT : DT;
  SysTime   : SystemTime;
END_VAR

CurrentDT          := UDINT_TO_DT(SysTimeRtcGet(pResult := ADR(Result)));   // UTC
SysTime.SystemDate := DT_TO_DATE(CurrentDT);
SysTime.SystemTime := DT_TO_TOD(CurrentDT);
```

Tie `Enable` of the RobotTask to the state of the PROFINET device of the robot (instead of
`RobotDevState` in the TwinCAT example), so that the RobotTask only starts when the robot is
connected.

## 4. Online diagnosis

Log in, start the application and watch the same variables as in TwinCAT: `RobotTask`
(`Initialized`, `Synchronized`, `ErrorIdEnum`), `AxesGroup.State.RobotData`, `MessageLog` and
`SystemLog`. The [Error IDs](Reference-ErrorIDs#first-aid) list the typical problems at start-up.

An example project for CODESYS is in the
[SRCI repository](https://github.com/ThorstenBrach/SRCI_CLIENT_PLC/tree/main/Example) (`Example/Codesys`).

## Next steps

- [Function block behavior](Concepts-FunctionBlockBehavior)
- [Motion parameters](Concepts-MotionParameters)
- [Profiles](Concepts-Profiles)
