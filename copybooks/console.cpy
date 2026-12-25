      *> Request passed to ReadConsole.
       01  CONSOLE-REQUEST.
           05  CONSOLE-TEXT           PIC X(80).
           05  CONSOLE-STATUS         PIC X(5).
               88  CONSOLE-LINE-READ  VALUE 'LINE'.
               88  CONSOLE-ENDED      VALUE 'ENDED'.
