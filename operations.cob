       IDENTIFICATION DIVISION.
       PROGRAM-ID. Operations.
      *> Screens for each transaction: ask, call the rules, show result.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       COPY "amount.cpy".
       COPY "console.cpy".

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
               WHEN OTHER
                   SET RESULT-UNKNOWN TO TRUE
                   PERFORM SHOW-PROBLEM
           END-EVALUATE
           GOBACK.

       VIEW-SCREEN.
           CALL 'AccountRules' USING ACCOUNT-REQUEST
           IF RESULT-ACCEPTED
               DISPLAY "Current balance: " ACCOUNT-BALANCE
           ELSE
               PERFORM SHOW-PROBLEM
           END-IF.

       CREDIT-SCREEN.
           DISPLAY "Enter credit amount: "
           PERFORM REQUEST-WITH-AMOUNT
           IF RESULT-ACCEPTED
               DISPLAY "Amount credited. New balance: " ACCOUNT-BALANCE
           ELSE
               PERFORM SHOW-PROBLEM
           END-IF.

       DEBIT-SCREEN.
           DISPLAY "Enter debit amount: "
           PERFORM REQUEST-WITH-AMOUNT
           IF RESULT-ACCEPTED
               DISPLAY "Amount debited. New balance: " ACCOUNT-BALANCE
           ELSE
               PERFORM SHOW-PROBLEM
           END-IF.

       REQUEST-WITH-AMOUNT.
           CALL 'ReadConsole' USING CONSOLE-REQUEST
           MOVE CONSOLE-TEXT TO AMOUNT-TEXT
           CALL 'ParseAmount' USING AMOUNT-REQUEST
           IF AMOUNT-VALID
               MOVE AMOUNT-VALUE TO ACCOUNT-AMOUNT
               CALL 'AccountRules' USING ACCOUNT-REQUEST
           ELSE
               SET RESULT-BAD-AMOUNT TO TRUE
           END-IF.

       SHOW-PROBLEM.
           EVALUATE TRUE
               WHEN RESULT-BAD-AMOUNT
                   DISPLAY "Invalid amount. Enter 0 to 999999.99 with "
                       "up to 2 decimals, digits only."
               WHEN RESULT-REFUSED
                   DISPLAY "Insufficient funds for this debit."
               WHEN RESULT-LIMIT
                   DISPLAY "Balance limit of 999999.99 exceeded. "
                       "Nothing was changed."
               WHEN RESULT-NO-FILE
                   DISPLAY "Account file cannot be read or saved. "
                       "Nothing was changed."
               WHEN OTHER
                   DISPLAY "Operation not supported."
           END-EVALUATE.
