      *> Request passed to DataProgram.
       01  STORAGE-REQUEST.
           05  STORAGE-OPERATION      PIC X(6).
               88  STORAGE-READ       VALUE 'READ'.
               88  STORAGE-WRITE      VALUE 'WRITE'.
           05  STORAGE-RESULT         PIC X(6).
               88  STORAGE-OK         VALUE 'OK'.
               88  STORAGE-FAILED     VALUE 'FAILED'.
           05  STORAGE-TYPE           PIC X(6).
           05  STORAGE-AMOUNT         COPY "money.cpy".
           05  STORAGE-BALANCE        COPY "money.cpy".
