# MC_AvoidSingularityFB

image::FunctionBlocks/Additional/MC_AvoidSingularityFB/images/FunctionBlockDiagram.png[FunctionBlockDiagram]

Classification: Optional functions

***

Quick Links :

-  <<Description>> 
-  <<Inputs>> 
-  <<Outputs>> 
-  <<TimingDiagram>> 
-  <<Examples>> 
-  <<AdditionalInformation>> 

***

== :memo: Description: [[Description]]

Work in progress – more content coming soon.

Thanks for visiting - I really appreciate your interest in my SRCI project!


== :gear: Inputs: [[Inputs]]

.Common 
[%collapsible]
====
[cols="1,1,1,3,1", options="header"]
|===
| Parameter     | Data Type           | Default Value    | Description                                              | Required

| InternalLogger| IMessageLogger      | -                | For internal usage only                                  | -
| ExternalLogger| IMessageLogger      | -                | For internal usage only                                  | -
| LogLevel      | LogLevelEnum        | -                | For internal usage only                                  | -
| Name          | STRING[20]          | '<cmd_name>'     | User defined command name                                | O
| ExecMode      | ExecutionMode       | SEQUENCE_PRIMARY | Execution mode of the command                            | M
| Priority      | PriorityMode        | NORMAL           | Priority of the command                                  | M
| AxesGroup     | AxesGroup           | -                | Robot group assigned to the function                     | M
| Enable        | BOOL                | FALSE            | Enable / Disable the command at rising / falling edge    | M
| ParCmd        | ParCmd              | FALSE            | Command specific parameter                               | M
|===
====


.Command Parameter (ParCmd)
[%collapsible]
====
[cols="1,1,1,3,1", options="header"]
|===
| Parameter     | Data Type           | Default Value    | Description                                              | Required

| ToDo          | Specific            | -                | Work in progress – more content coming soon              | M/O
| ToDo          | Specific            | -                | Work in progress – more content coming soon              | M/O
|===
====


== :gear: Outputs: [[Outputs]]

.Common
[%collapsible]
====
[cols="1,1,1,3,1", options="header"]
|===
| Parameter        | Data Type                   | Default Value | Description                                                       | Required

| CommandData      | RobotLibraryCommandDataFB   | -             | For internal usage only                                           | -
| ResponseData     | RobotLibraryResponseDataFB  | -             | For internal usage only                                           | -
| Error            | BOOL                        | FALSE         | Error occurred during execution. See ErrorID for details          | M
| ErrorID          | WORD                        | 0             | Error ID as raw value for error diagnosis                         | M
| ErrorIDEnum      | RobotLibraryErrorIdEnum     | NONE          | Error ID as enumeration for error diagnosis                       | M
| ErrorAddTxt      | STRING(MAX_ADD_TEXT_LENGTH) | -             | Additional error text information                                 | M
| WarningID        | WORD                        | 0             | Warning ID as raw value for identifying warnings                  | M
| WarningIDEnum    | RobotLibraryWarningIdEnum   | 0             | Warning ID as enumeration for identifying warning                 | M
| InfoID           | WORD                        | 0             | Info ID for as raw value for identifying additional information   | M
| InfoIDEnum       | RobotLibraryInfoIdEnum      | 0             | Info ID for as enumeration for identifying additional information | M
| Enabled          | BOOL                        | FALSE         | Command enabled successfully                                      | M
| Busy             | BOOL                        | FALSE         | Function block is being processed                                 | M
| CommmandBuffered | BOOL                        | FALSE         | Command was transferred to the robot-controller and confirmed     | M
| OutCmd           | OutCmd                      | -             | Command specific outputs                                          | M
|===
====

.Command Outputs (OutCmd)
[%collapsible]
====
[cols="1,1,1,3,1", options="header"]
|===
| Parameter     | Data Type           | Default Value    | Description                                              | Required

| ToDo          | Specific            | -                | Work in progress – more content coming soon              | M/O
| ToDo          | Specific            | -                | Work in progress – more content coming soon              | M/O
|===
====


== :hourglass_flowing_sand: Timing Diagram: [[TimingDiagram]]
Work in progress – more content coming soon.

== :clipboard: Examples: [[Examples]]
Work in progress – more content coming soon.

== :bulb: Additional Information: [[AdditionalInformation]]
Work in progress – more content coming soon.