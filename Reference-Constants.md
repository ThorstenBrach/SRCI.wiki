# Constants and library parameters

The library has three global variable lists. In Structured Text you use their names with the list
as prefix, e.g. `RobotLibraryParameter.TOOL_MAX`; in Python they are in `srci.types`
(`from srci.types import RobotLibraryParameter`).

## Library parameters

<a id="parameters"></a>

`RobotLibraryParameter` sets the size of the arrays of the library – how many tools, frames, loads
and work areas the PLC keeps, how long the message buffer is, how many entries the command
register has. The defaults fit most robots. Change them only if your robot has more objects than
the PLC can hold (the RobotTask then reports that the synchronization is not possible) or if you
need to save memory.

- **TwinCAT / CODESYS:** library parameters are set per project in the library manager
  (*Library Parameters* of the RobotLibrary). The PLC project has to be built again afterwards.
- **Python:** set them once at the start, before the first function block is created:

```python
import srci

srci.configure(TOOL_MAX=20, FRAME_MAX=20, LOAD_MAX=20)
```

`MESSAGE_TEXT_LEN` is a string length and cannot be changed in Python.

| Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Type<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Value<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|---|
| **TOOL_MAX** | [DINT](Reference-ElementaryDataTypes) | `20` | Maximal amount of tools SRCI_PLC_TEST: 20 like the SDK simulator (was the parameter of the library reference) |
| **FRAME_MAX** | [DINT](Reference-ElementaryDataTypes) | `20` | Maximal amount of frames SRCI_PLC_TEST: 20 like the SDK simulator (was the parameter of the library reference) |
| **LOAD_MAX** | [DINT](Reference-ElementaryDataTypes) | `20` | Maximal amount of loads SRCI_PLC_TEST: 20 like the SDK simulator (was the parameter of the library reference) |
| **WORK_AREAS_MAX** | [DINT](Reference-ElementaryDataTypes) | `16` | Maximal amount of work areas |
| **SYSTEM_LOG_MAX** | [DINT](Reference-ElementaryDataTypes) | `32` | Maximal amount of system logs |
| **MESSAGE_LOG_MAX** | [DINT](Reference-ElementaryDataTypes) | `100` | Maximal amount of message logs |
| **MESSAGE_TEXT_LEN** | [DINT](Reference-ElementaryDataTypes) | `255` | Maximum string length for message texts |
| **LIST_ENTRIES_MAX** | [DINT](Reference-ElementaryDataTypes) | `100` | Maximal amount of List entries |
| **PARAMETER_PAYLOAD_MAX** | [DINT](Reference-ElementaryDataTypes) | `255` | Maximal amount of bytes for the parameter payload |
| **RESPONSE_PAYLOAD_MAX** | [DINT](Reference-ElementaryDataTypes) | `255` | Maximal amount of bytes for the response payload |
| **SUB_PROGRAM_DATA_MAX** | [DINT](Reference-ElementaryDataTypes) | `189` | Maximal amount of bytes that can be exchanged with the sub program on the RC |
| **SPLINE_DATA_MAX** | [DINT](Reference-ElementaryDataTypes) | `64` | Maximal amount of spline data |
| **ACTIVE_CMD_REGISTER_ENTRIES_MAX** | [DINT](Reference-ElementaryDataTypes) | `50` | Maximal amount of entries in the Active Command Register |
| **MESSAGE_CODES_MAX** | [DINT](Reference-ElementaryDataTypes) | `15` | Maximal amount of message codes |
| **FRAGMENT_MAX** | [DINT](Reference-ElementaryDataTypes) | `31` | Maximal amount of fragments |
| **SWAP_BYTE_ORDER** | [BOOL](Reference-ElementaryDataTypes) | `TRUE` | Flag to indicate that the byte order must be changed |
| **INVALID_FRAMES_CHECK_TIMEOUT** | [TIME](Reference-ElementaryDataTypes) | `TIME#1m0s0ms` | Timeout for checking for invalid frames |
| **ACR_USAGE_WARNING_LIMIT** | [REAL](Reference-ElementaryDataTypes) | `80.0` | Warning limit for ACR registers running low |
| **LOG_LINE_LEN** | [DINT](Reference-ElementaryDataTypes) | `1023` |  |

## Constants

<a id="constants"></a>

`RobotLibraryConstants` holds fixed values: the SRCI version that the library implements, its own
version, the return values of the internal functions and a few limits. They cannot be changed.

| Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Type<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Value<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|---|
| **SRCIVersion** | [VersionStruct](Structures-VersionStruct) | `(MajorVersion := 1, MinorVersion := 5, PatchVersion := 0)` | Version of SRCI specification Bit 0-4 : Minor version = Features (0..31) Bit 5-7 : Major version = Breaking change (0..07) |
| **PLCLibraryVersion** | [VersionStruct](Structures-VersionStruct) | `(MajorVersion := 1, MinorVersion := 5, PatchVersion := 4)` | Version of the PLC library |
| **AXES_GROUP_ID_MIN** | [BYTE](Reference-ElementaryDataTypes) | `0` | Minimal axes group ID |
| **AXES_GROUP_ID_MAX** | [BYTE](Reference-ElementaryDataTypes) | `15` | Maximal axes groups ID |
| **OK** | [DINT](Reference-ElementaryDataTypes) | `0` | OK = 0 |
| **RUNNING** | [DINT](Reference-ElementaryDataTypes) | `1` | Running = 1 |
| **HAS_ERROR** | [DINT](Reference-ElementaryDataTypes) | `-1` | HasError = -1 |
| **XNULL** | [DWORD](Reference-ElementaryDataTypes) | `0` | Null pointer |
| **NULL_POINTER** | POINTER TO [BYTE](Reference-ElementaryDataTypes) | `0` | Null pointer |
| **REAL_CONVERSION_FACTOR** | [REAL](Reference-ElementaryDataTypes) | `100` | Real conversion factor ( REAL * 100 -&gt; TO_INT ) |
| **ACTIVE_CMD** | [UDINT](Reference-ElementaryDataTypes) | `1` | Active command |
| **BUFFER_CMD** | [UDINT](Reference-ElementaryDataTypes) | `2` | Buffered command |
| **MAX_ADD_TEXT_LENGTH** | [DINT](Reference-ElementaryDataTypes) | `40` | Maximal length of additional text |
| **SERVER_LOG_CONTENT_MAX** | [DINT](Reference-ElementaryDataTypes) | `179` | spec table 6-124: 187) |

## Defines

<a id="defines"></a>

| Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Type<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Value<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|---|
| **MaxTypeNameLength** | [INT](Reference-ElementaryDataTypes) |  | Maximal length of type name |
