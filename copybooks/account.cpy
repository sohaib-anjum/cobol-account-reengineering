      *> Request passed from the menu to Operations and AccountRules.
       01  ACCOUNT-REQUEST.
           05  ACCOUNT-OPERATION      PIC X(6).
               88  OP-VIEW            VALUE 'TOTAL'.
               88  OP-CREDIT          VALUE 'CREDIT'.
               88  OP-DEBIT           VALUE 'DEBIT'.
           05  ACCOUNT-RESULT         PIC X(8).
               88  RESULT-ACCEPTED    VALUE 'ACCEPTED'.
               88  RESULT-REFUSED     VALUE 'REFUSED'.
               88  RESULT-BAD-AMOUNT  VALUE 'BADAMT'.
               88  RESULT-LIMIT       VALUE 'LIMIT'.
               88  RESULT-UNKNOWN     VALUE 'UNKNOWN'.
               88  RESULT-NO-FILE     VALUE 'NOFILE'.
           05  ACCOUNT-AMOUNT         COPY "money.cpy".
           05  ACCOUNT-BALANCE        COPY "money.cpy".
