      *> Request passed to ParseAmount.
       01  AMOUNT-REQUEST.
           05  AMOUNT-TEXT            PIC X(80).
           05  AMOUNT-STATUS          PIC X(7).
               88  AMOUNT-VALID       VALUE 'VALID'.
               88  AMOUNT-INVALID     VALUE 'INVALID'.
           05  AMOUNT-VALUE           COPY "money.cpy".
