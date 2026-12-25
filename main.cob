       IDENTIFICATION DIVISION.
       PROGRAM-ID. MainProgram.
      *> Menu loop: show the menu, read a choice, start the operation.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  USER-CHOICE                PIC X(80).
           88  CHOICE-VIEW            VALUE '1'.
           88  CHOICE-CREDIT          VALUE '2'.
           88  CHOICE-DEBIT           VALUE '3'.
           88  CHOICE-EXIT            VALUE '4'.
       01  SESSION-STATE              PIC X(6) VALUE 'ACTIVE'.
           88  SESSION-ENDED          VALUE 'ENDED'.
       COPY "account.cpy".
       COPY "console.cpy".

       PROCEDURE DIVISION.
       MAIN-LOGIC.
           PERFORM UNTIL SESSION-ENDED
               PERFORM SHOW-MENU
               PERFORM READ-CHOICE
           END-PERFORM
           DISPLAY "Exiting the program. Goodbye!"
           STOP RUN.

       SHOW-MENU.
           DISPLAY "--------------------------------"
           DISPLAY "Account Management System"
           DISPLAY "1. View Balance"
           DISPLAY "2. Credit Account"
           DISPLAY "3. Debit Account"
           DISPLAY "4. Exit"
           DISPLAY "--------------------------------"
           DISPLAY "Enter your choice (1-4): ".

       READ-CHOICE.
           CALL 'ReadConsole' USING CONSOLE-REQUEST
           IF CONSOLE-ENDED
               DISPLAY "Input ended."
               SET SESSION-ENDED TO TRUE
           ELSE
               MOVE CONSOLE-TEXT TO USER-CHOICE
               PERFORM HANDLE-CHOICE
           END-IF.

       HANDLE-CHOICE.
           EVALUATE TRUE
               WHEN CHOICE-VIEW
                   SET OP-VIEW TO TRUE
                   PERFORM RUN-OPERATION
               WHEN CHOICE-CREDIT
                   SET OP-CREDIT TO TRUE
                   PERFORM RUN-OPERATION
               WHEN CHOICE-DEBIT
                   SET OP-DEBIT TO TRUE
                   PERFORM RUN-OPERATION
               WHEN CHOICE-EXIT
                   SET SESSION-ENDED TO TRUE
               WHEN OTHER
                   DISPLAY "Invalid choice, please select 1-4."
           END-EVALUATE.

       RUN-OPERATION.
           CALL 'Operations' USING ACCOUNT-REQUEST.
