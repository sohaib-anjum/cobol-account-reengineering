       IDENTIFICATION DIVISION.
       PROGRAM-ID. AccountRules.
      *> Business rules for one account. Contains no console I/O.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       COPY "storage.cpy".

       LINKAGE SECTION.
       COPY "account.cpy".

       PROCEDURE DIVISION USING ACCOUNT-REQUEST.
       MAIN-LOGIC.
           SET RESULT-ACCEPTED TO TRUE
           EVALUATE TRUE
               WHEN OP-VIEW
                   PERFORM LOAD-BALANCE
               WHEN OP-CREDIT
                   PERFORM CREDIT-ACCOUNT
               WHEN OP-DEBIT
                   PERFORM DEBIT-ACCOUNT
               WHEN OTHER
                   SET RESULT-UNKNOWN TO TRUE
           END-EVALUATE
           GOBACK.

      *> A credit that would exceed the largest balance is refused.
       CREDIT-ACCOUNT.
           PERFORM LOAD-BALANCE
           IF RESULT-ACCEPTED
               ADD ACCOUNT-AMOUNT TO ACCOUNT-BALANCE
                   ON SIZE ERROR
                       SET RESULT-LIMIT TO TRUE
                   NOT ON SIZE ERROR
                       PERFORM SAVE-BALANCE
               END-ADD
           END-IF.

       DEBIT-ACCOUNT.
           PERFORM LOAD-BALANCE
           IF RESULT-ACCEPTED
               IF ACCOUNT-BALANCE >= ACCOUNT-AMOUNT
                   SUBTRACT ACCOUNT-AMOUNT FROM ACCOUNT-BALANCE
                   PERFORM SAVE-BALANCE
               ELSE
                   SET RESULT-REFUSED TO TRUE
               END-IF
           END-IF.

       LOAD-BALANCE.
           SET STORAGE-READ TO TRUE
           PERFORM CALL-STORAGE
           MOVE STORAGE-BALANCE TO ACCOUNT-BALANCE.

       SAVE-BALANCE.
           SET STORAGE-WRITE TO TRUE
           MOVE ACCOUNT-OPERATION TO STORAGE-TYPE
           MOVE ACCOUNT-AMOUNT TO STORAGE-AMOUNT
           MOVE ACCOUNT-BALANCE TO STORAGE-BALANCE
           PERFORM CALL-STORAGE.

       CALL-STORAGE.
           CALL 'DataProgram' USING STORAGE-REQUEST
           IF STORAGE-FAILED
               SET RESULT-NO-FILE TO TRUE
           END-IF.
