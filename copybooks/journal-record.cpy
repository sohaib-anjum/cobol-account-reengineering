      *> One line per accepted transaction. The last line holds the
      *> current balance.
       FD  JOURNAL-FILE.
       01  JOURNAL-ENTRY.
           05  JOURNAL-TIME           PIC X(19).
           05  FILLER                 PIC X.
           05  JOURNAL-TYPE           PIC X(6).
               88  JOURNAL-CREDIT     VALUE 'CREDIT'.
               88  JOURNAL-DEBIT      VALUE 'DEBIT'.
           05  FILLER                 PIC X.
           05  JOURNAL-AMOUNT         COPY "money.cpy".
           05  FILLER                 PIC X.
           05  JOURNAL-BALANCE        COPY "money.cpy".
