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

      *> Legacy rule kept: a total above 999,999.99 wraps around.
       CREDIT-ACCOUNT.
           PERFORM LOAD-BALANCE
           ADD ACCOUNT-AMOUNT TO ACCOUNT-BALANCE
           PERFORM SAVE-BALANCE.

       DEBIT-ACCOUNT.
           PERFORM LOAD-BALANCE
           IF ACCOUNT-BALANCE >= ACCOUNT-AMOUNT
               SUBTRACT ACCOUNT-AMOUNT FROM ACCOUNT-BALANCE
               PERFORM SAVE-BALANCE
           ELSE
               SET RESULT-REFUSED TO TRUE
           END-IF.

       LOAD-BALANCE.
           SET STORAGE-READ TO TRUE
           CALL 'DataProgram' USING STORAGE-REQUEST
           MOVE STORAGE-BALANCE TO ACCOUNT-BALANCE.

       SAVE-BALANCE.
           SET STORAGE-WRITE TO TRUE
           MOVE ACCOUNT-BALANCE TO STORAGE-BALANCE
           CALL 'DataProgram' USING STORAGE-REQUEST.
