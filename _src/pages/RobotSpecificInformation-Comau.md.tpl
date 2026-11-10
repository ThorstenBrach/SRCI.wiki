# Comau

Release state of SRCI (see [Robot vendors](Introduction-RobotVendors)): **Not released anymore**.

## Experience with this library

No information yet.

## PROFINET configuration

The GSDML offers the telegram as **four modules of 64 bytes** in each direction. Link each module
to its own array and copy them into the 256-byte arrays of the RobotTask in the order of the
modules – the inputs before the RobotTask, the outputs after it:

```iecst
// before the RobotTask
SysDepMemCpy(ADR(RobotIn[0]),   ADR(ComauIn1), 64);
SysDepMemCpy(ADR(RobotIn[64]),  ADR(ComauIn2), 64);
SysDepMemCpy(ADR(RobotIn[128]), ADR(ComauIn3), 64);
SysDepMemCpy(ADR(RobotIn[192]), ADR(ComauIn4), 64);

// ... command blocks, RobotTask ...

// after the RobotTask
SysDepMemCpy(ADR(ComauOut1), ADR(RobotOut[0]),   64);
SysDepMemCpy(ADR(ComauOut2), ADR(RobotOut[64]),  64);
SysDepMemCpy(ADR(ComauOut3), ADR(RobotOut[128]), 64);
SysDepMemCpy(ADR(ComauOut4), ADR(RobotOut[192]), 64);
```

## Settings that matter

No information yet.

## Behavior to know

No information yet.

## Tested firmware versions

Results per firmware version of the robot controller: what works, what is refused and with
which error code.

No information yet.

## Your results

Have you used SRCI with a robot of this vendor? Please share what worked and what did not – the
firmware version, the profile the robot reports, the telegram length, refused parameter values
and their error codes – as an [issue in the SRCI repository](https://github.com/ThorstenBrach/SRCI_CLIENT_PLC/issues).
The [JAKA page](RobotSpecificInformation-Jaka) shows what is useful to know.
