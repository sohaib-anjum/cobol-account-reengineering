       IDENTIFICATION DIVISION.
       PROGRAM-ID. Operations.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  AMOUNT                     COPY "money.cpy".
       COPY "storage.cpy".

       LINKAGE SECTION.
       01 PASSED-OPERATION   PIC X(6).

       PROCEDURE DIVISION USING PASSED-OPERATION.
       MAIN-LOGIC.
           EVALUATE PASSED-OPERATION
               WHEN 'TOTAL '
                   PERFORM VIEW-BALANCE
               WHEN 'CREDIT'
                   PERFORM CREDIT-ACCOUNT
               WHEN 'DEBIT '
                   PERFORM DEBIT-ACCOUNT
           END-EVALUATE
           GOBACK.

       VIEW-BALANCE.
           PERFORM LOAD-BALANCE
           DISPLAY "Current balance: " STORAGE-BALANCE.

       CREDIT-ACCOUNT.
           DISPLAY "Enter credit amount: "
           ACCEPT AMOUNT
           PERFORM LOAD-BALANCE
           ADD AMOUNT TO STORAGE-BALANCE
           PERFORM SAVE-BALANCE
           DISPLAY "Amount credited. New balance: " STORAGE-BALANCE.

       DEBIT-ACCOUNT.
           DISPLAY "Enter debit amount: "
           ACCEPT AMOUNT
           PERFORM LOAD-BALANCE
           IF STORAGE-BALANCE >= AMOUNT
               SUBTRACT AMOUNT FROM STORAGE-BALANCE
               PERFORM SAVE-BALANCE
               DISPLAY "Amount debited. New balance: " STORAGE-BALANCE
           ELSE
               DISPLAY "Insufficient funds for this debit."
           END-IF.

       LOAD-BALANCE.
           SET STORAGE-READ TO TRUE
           CALL 'DataProgram' USING STORAGE-REQUEST.

       SAVE-BALANCE.
           SET STORAGE-WRITE TO TRUE
           CALL 'DataProgram' USING STORAGE-REQUEST.
