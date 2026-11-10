# Getting started: TwinCAT

This chapter takes you from an empty TwinCAT 3 project to the first motion of the robot. It
assumes a robot controller with SRCI on PROFINET; for other fieldbuses only step 2 differs.

> [!WARNING]
> The robot moves. Make sure that the working area is clear and that the safety functions of the
> robot (emergency stop, protective stop, reduced speed) work before you start a motion. SRCI is
> not a safety interface.

## What you need

| | |
|---|---|
| PLC | TwinCAT 3.1 (XAE and a runtime, e.g. the PC itself or an embedded PC) |
| PROFINET controller | an **EL6631** EtherCAT terminal, or **TF6271** (PROFINET controller on an Ethernet port of the PC) |
| Robot | robot controller with the SRCI option of the vendor and its **GSDML** file |
| Library | `RobotLibrary.library` and `RobotLibrarySysDep_Tc.library` from the [SRCI repository](https://github.com/ThorstenBrach/SRCI_CLIENT_PLC) (root folder or the latest release) |

## 1. Install the library

1. In TwinCAT XAE open **PLC → Library Repository**, choose **Install** and install
   `RobotLibrary.library` and `RobotLibrarySysDep_Tc.library`.
2. In your PLC project open the **References** (Library Manager), **Add library** and choose
   **Robotics → SRCI → RobotLibrary**.

`RobotLibrary` uses the placeholder `RobotLibrarySysDep` for the few functions that depend on the
platform (copying memory, checking REAL values). The TwinCAT variant `RobotLibrarySysDep_Tc`
resolves it; install only this one, not the CODESYS variant `RobotLibrarySysDep_3S`. If the
placeholder is shown as unresolved, set it in the Library Manager under *Placeholders*.

The [library parameters](Reference-Constants#parameters) (number of tools, frames, loads, ...)
can be changed in the Library Manager as well; the defaults fit most robots.

## 2. Configure PROFINET

1. Add the PROFINET controller: the EL6631 under the EtherCAT master, or a TF6271 device on the
   Ethernet port that is connected to the robot.
2. Make the GSDML of the robot controller known to TwinCAT (copy it into
   `TwinCAT\3.1\Config\Io\Profinet`, then restart XAE) and add the robot as a device of the
   controller. Set the station name
   and IP address exactly as configured on the robot controller.
3. Add the SRCI modules of the robot: one input and one output module for the telegram, usually
   256 bytes each. Some vendors offer the telegram as several smaller modules (e.g. 4 × 64 bytes).
4. Choose the PROFINET cycle (e.g. 4 or 8 ms) and a PLC task with the same or a shorter cycle.

The telegram length you choose here must be the same in the RobotTask configuration
(`ParCfg.Com.TelegramLengthPlcToRob` / `TelegramLengthRobToPlc`) and on the robot.

## 3. Declare the robot

A global variable list with the I/O areas, the `AxesGroup`, the data the RobotTask keeps for the
robot and the function blocks. Link `RobotIn` / `RobotOut` to the input and output module of the
robot (or link each module separately and copy them into the arrays in the order of the
telegram).

```iecst
VAR_GLOBAL
  // fieldbus: the SRCI modules of the robot
  RobotIn           AT %I* : ARRAY[0..255] OF BYTE;
  RobotOut          AT %Q* : ARRAY[0..255] OF BYTE;
  RobotDevState     AT %I* : WORD;   // device state of the robot (PnIoBoxState), 0 = OK

  // one AxesGroup per robot, shared by the RobotTask and all blocks of this robot
  AxesGroup         : AxesGroup;

  // data the RobotTask keeps in step with the robot
  UserData          : UserData;
  ToolData          : ARRAY[0..RobotLibraryParameter.TOOL_MAX - 1      ] OF Tool;
  FrameData         : ARRAY[0..RobotLibraryParameter.FRAME_MAX - 1     ] OF Frame;
  LoadData          : ARRAY[0..RobotLibraryParameter.LOAD_MAX - 1      ] OF Load;
  WorkAreas         : ARRAY[0..RobotLibraryParameter.WORK_AREAS_MAX - 1] OF RobotWorkArea;
  SWLimits          : SWLimits;
  DefaultDynamics   : DefaultDynamics;
  ReferenceDynamics : ReferenceDynamics;
  SystemLog         : ARRAY[0..RobotLibraryParameter.SYSTEM_LOG_MAX ] OF STRING(RobotLibraryParameter.MESSAGE_TEXT_LEN);
  MessageLog        : ARRAY[0..RobotLibraryParameter.MESSAGE_LOG_MAX] OF AlarmMessage;

  // the RobotTask and the command blocks
  RobotTask         : MC_RobotTaskFB;
  GroupReset        : MC_GroupResetFB;
  EnableRobot       : MC_EnableRobotFB;
  MoveAxes          : MC_MoveAxesAbsoluteFB;
END_VAR
```

## 4. Call the blocks

All blocks of the robot are called at **one place, in every cycle**: first the command blocks,
then the RobotTask (see [RobotTask and initialization](Concepts-RobotTask#rules-for-the-plc-program)).
The rest of your program only sets their inputs.

```iecst
PROGRAM Robot
VAR
  First        : BOOL := TRUE;
  LocalTime    : FB_LocalSystemTime;      // Tc2_Utilities
  CurrentDT    : DT;
  SysTime      : SystemTime;
END_VAR

// current date and time for the time stamps of the library
LocalTime(sNetID := '', bEnable := TRUE, dwCycle := 1, dwOpt := 1, tTimeout := T#2S);
CurrentDT          := SYSTEMTIME_TO_DT(LocalTime.systemTime);
SysTime.SystemDate := DT_TO_DATE(CurrentDT);
SysTime.SystemTime := DT_TO_TOD(CurrentDT);

// configuration, read at the rising edge of Enable of the RobotTask
IF ( First )
THEN
  RobotTask.ParCfg.Com.TelegramLengthPlcToRob := 256;
  RobotTask.ParCfg.Com.TelegramLengthRobToPlc := 256;
  RobotTask.ParCfg.Com.LifeSignTimeOut        := T#500MS;
  RobotTask.ParCfg.Plc.CycleTime              := T#4MS;     // = cycle time of this task
  RobotTask.ParCfg.Rob.Parameter.MessageLevel := MessageLevel.WARNING;
  First := FALSE;
END_IF

// 1. the command blocks
GroupReset (AxesGroup := AxesGroup);
EnableRobot(AxesGroup := AxesGroup);
MoveAxes   (AxesGroup := AxesGroup);

// 2. the RobotTask, last
RobotTask(Enable            := ( RobotDevState = 0 ) AND LocalTime.bValid,
          RobotName         := 'Robot1',
          SystemTime        := SysTime,
          RobotInData       := RobotIn,
          RobotOutData      := RobotOut,
          UserData          := UserData,
          ToolData          := ToolData,
          FrameData         := FrameData,
          LoadData          := LoadData,
          WorkAreas         := WorkAreas,
          SWLimits          := SWLimits,
          DefaultDynamics   := DefaultDynamics,
          ReferenceDynamics := ReferenceDynamics,
          SystemLog         := SystemLog,
          MessageLog        := MessageLog,
          AxesGroup         := AxesGroup);
```

`Enable` waits until the robot is present on PROFINET and the PLC knows the time. Download,
start the PLC and watch `RobotTask`: `Busy` → `Initialized` → `Synchronized`. If it stays in
`Error`, `ErrorIdEnum` and `ErrorAddTxt` tell why – see [Error IDs](Reference-ErrorIDs#first-aid).

## 5. The first motion

A step chain in your program: acknowledge pending errors, switch the drives on, move joint 1.
Each step only sets inputs and waits for the result (see
[Function block behavior](Concepts-FunctionBlockBehavior)).

```iecst
CASE Step OF
  0: // wait for the connection
     IF ( RobotTask.Initialized )
     THEN
       GroupReset.Execute := TRUE;
       Step := 10;
     END_IF

  10: // errors acknowledged
     IF ( GroupReset.Done OR GroupReset.Error )
     THEN
       GroupReset.Execute := FALSE;
       EnableRobot.Enable := TRUE;
       Step := 20;
     END_IF

  20: // drives on
     IF ( EnableRobot.Enabled )
     THEN
       MoveAxes.ParCmd.JointPosition.J1 := 10.0;     // [°], the other joints stay at 0
       MoveAxes.ParCmd.VelocityRate     := 10.0;     // [%] of the reference velocity
       MoveAxes.Execute := TRUE;
       Step := 30;
     ELSIF ( EnableRobot.Error )
     THEN
       Step := 900;
     END_IF

  30: // wait until the robot is there
     IF ( MoveAxes.Done )
     THEN
       MoveAxes.Execute := FALSE;
       Step := 40;
     ELSIF ( MoveAxes.Error OR MoveAxes.CommandAborted )
     THEN
       MoveAxes.Execute := FALSE;
       Step := 900;                                  // see MoveAxes.ErrorID
     END_IF
END_CASE
```

> [!CAUTION]
> `JointPosition` is an absolute target for **all** joints. Read the current position first
> ([MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB)) and only change the joint you want to move, or choose a target
> that you know is safe for your robot.

## 6. Online diagnosis

| Where | What you see |
|---|---|
| `RobotTask.Initialized` / `Synchronized` / `ErrorIdEnum` | state of the connection |
| `AxesGroup.State.RobotData` | vendor, firmware, axes and supported functions of the robot |
| `AxesGroup.State.StatusRobotArm` | status word of the robot: drives, operation mode, errors |
| `MessageLog` | the messages of the robot and of the library, newest first |
| `SystemLog` | the log of the library (commands, responses, errors) |

The [example project](https://github.com/ThorstenBrach/SRCI_CLIENT_PLC/tree/main/Example) in the repository
contains a complete TwinCAT program with an example for every block of the Core and Extended
profile and a logger that writes the log into a file.

## Next steps

- [Function block behavior](Concepts-FunctionBlockBehavior) – Execute, Enable, buffering, errors
- [Motion parameters](Concepts-MotionParameters) – dynamics, blending, configuration
- [Profiles](Concepts-Profiles) – which blocks your robot supports
- [Robot vendors](Introduction-RobotVendors) – known limitations of individual robots
