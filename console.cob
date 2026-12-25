       IDENTIFICATION DIVISION.
       PROGRAM-ID. ReadConsole.
      *> Reads one typed line and reports when the input has ended.

       DATA DIVISION.
       LINKAGE SECTION.
       COPY "console.cpy".

       PROCEDURE DIVISION USING CONSOLE-REQUEST.
       MAIN-LOGIC.
           SET CONSOLE-LINE-READ TO TRUE
           SET LAST EXCEPTION TO OFF
           ACCEPT CONSOLE-TEXT
      *> A last line without a line break also raises the exception,
      *> so the input has ended only if the text is empty as well.
           IF FUNCTION EXCEPTION-STATUS = "EC-IMP-ACCEPT"
              AND CONSOLE-TEXT = SPACES
               SET CONSOLE-ENDED TO TRUE
           END-IF
           GOBACK.
