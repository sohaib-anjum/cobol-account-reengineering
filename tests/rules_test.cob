       IDENTIFICATION DIVISION.
       PROGRAM-ID. RulesTest.
      *> Calls AccountRules and DataProgram directly, without a console.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  EXPECTED-BALANCE           COPY "money.cpy".
       01  EXPECTED-RESULT            PIC X(8).
       01  TEST-NAME                  PIC X(30).
       01  FAILURES                   PIC 9(3) VALUE 0.
       COPY "account.cpy".
       COPY "storage.cpy".

       PROCEDURE DIVISION.
       MAIN-LOGIC.
           MOVE "view opening balance" TO TEST-NAME
           SET OP-VIEW TO TRUE
           MOVE 1000.00 TO EXPECTED-BALANCE
           MOVE "ACCEPTED" TO EXPECTED-RESULT
           PERFORM RUN-RULE

           MOVE "credit 250.75" TO TEST-NAME
           SET OP-CREDIT TO TRUE
           MOVE 250.75 TO ACCOUNT-AMOUNT
           MOVE 1250.75 TO EXPECTED-BALANCE
           PERFORM RUN-RULE

           MOVE "debit more than balance" TO TEST-NAME
           SET OP-DEBIT TO TRUE
           MOVE 1250.76 TO ACCOUNT-AMOUNT
           MOVE "REFUSED" TO EXPECTED-RESULT
           PERFORM RUN-RULE

           MOVE "debit whole balance" TO TEST-NAME
           MOVE 1250.75 TO ACCOUNT-AMOUNT
           MOVE 0 TO EXPECTED-BALANCE
           MOVE "ACCEPTED" TO EXPECTED-RESULT
           PERFORM RUN-RULE

           MOVE "unknown operation reported" TO TEST-NAME
           MOVE "BOGUS" TO ACCOUNT-OPERATION
           MOVE "UNKNOWN" TO EXPECTED-RESULT
           PERFORM RUN-RULE

           MOVE "storage returns saved value" TO TEST-NAME
           SET STORAGE-WRITE TO TRUE
           MOVE 'CREDIT' TO STORAGE-TYPE
           MOVE 777.77 TO STORAGE-AMOUNT STORAGE-BALANCE
           CALL 'DataProgram' USING STORAGE-REQUEST
           MOVE 0 TO STORAGE-BALANCE
           SET STORAGE-READ TO TRUE
           CALL 'DataProgram' USING STORAGE-REQUEST
           MOVE STORAGE-BALANCE TO ACCOUNT-BALANCE
           MOVE 777.77 TO EXPECTED-BALANCE
           PERFORM CHECK-RESULT

           MOVE FAILURES TO RETURN-CODE
           STOP RUN.

       RUN-RULE.
           CALL 'AccountRules' USING ACCOUNT-REQUEST
           PERFORM CHECK-RESULT.

       CHECK-RESULT.
           IF ACCOUNT-BALANCE = EXPECTED-BALANCE
              AND ACCOUNT-RESULT = EXPECTED-RESULT
               DISPLAY "PASS  " TEST-NAME
           ELSE
               ADD 1 TO FAILURES
               DISPLAY "FAIL  " TEST-NAME " balance " ACCOUNT-BALANCE
                   " result " ACCOUNT-RESULT
           END-IF.
