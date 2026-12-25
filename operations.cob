       IDENTIFICATION DIVISION.
       PROGRAM-ID. Operations.
      *> Screens for each transaction: ask, call the rules, show result.

       DATA DIVISION.
       LINKAGE SECTION.
       COPY "account.cpy".

       PROCEDURE DIVISION USING ACCOUNT-REQUEST.
       MAIN-LOGIC.
           EVALUATE TRUE
               WHEN OP-VIEW
                   PERFORM VIEW-SCREEN
               WHEN OP-CREDIT
                   PERFORM CREDIT-SCREEN
               WHEN OP-DEBIT
                   PERFORM DEBIT-SCREEN
           END-EVALUATE
           GOBACK.

       VIEW-SCREEN.
           CALL 'AccountRules' USING ACCOUNT-REQUEST
           DISPLAY "Current balance: " ACCOUNT-BALANCE.

       CREDIT-SCREEN.
           DISPLAY "Enter credit amount: "
           ACCEPT ACCOUNT-AMOUNT
           CALL 'AccountRules' USING ACCOUNT-REQUEST
           DISPLAY "Amount credited. New balance: " ACCOUNT-BALANCE.

       DEBIT-SCREEN.
           DISPLAY "Enter debit amount: "
           ACCEPT ACCOUNT-AMOUNT
           CALL 'AccountRules' USING ACCOUNT-REQUEST
           IF RESULT-ACCEPTED
               DISPLAY "Amount debited. New balance: " ACCOUNT-BALANCE
           ELSE
               DISPLAY "Insufficient funds for this debit."
           END-IF.
