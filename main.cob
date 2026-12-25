       IDENTIFICATION DIVISION.
       PROGRAM-ID. MainProgram.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  USER-CHOICE       PIC 9 VALUE 0.
       01  CONTINUE-FLAG     PIC X(3) VALUE 'YES'.
       COPY "account.cpy".

       PROCEDURE DIVISION.
       MAIN-LOGIC.
           PERFORM UNTIL CONTINUE-FLAG = 'NO'
               DISPLAY "--------------------------------"
               DISPLAY "Account Management System"
               DISPLAY "1. View Balance"
               DISPLAY "2. Credit Account"
               DISPLAY "3. Debit Account"
               DISPLAY "4. Exit"
               DISPLAY "--------------------------------"
               DISPLAY "Enter your choice (1-4): "
               ACCEPT USER-CHOICE

               EVALUATE USER-CHOICE
                   WHEN 1
                       SET OP-VIEW TO TRUE
                       CALL 'Operations' USING ACCOUNT-REQUEST
                   WHEN 2
                       SET OP-CREDIT TO TRUE
                       CALL 'Operations' USING ACCOUNT-REQUEST
                   WHEN 3
                       SET OP-DEBIT TO TRUE
                       CALL 'Operations' USING ACCOUNT-REQUEST
                   WHEN 4
                       MOVE 'NO' TO CONTINUE-FLAG
                   WHEN OTHER
                       DISPLAY "Invalid choice, please select 1-4."
               END-EVALUATE
           END-PERFORM
           DISPLAY "Exiting the program. Goodbye!"
           STOP RUN.
