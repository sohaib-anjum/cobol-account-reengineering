      *> Request passed to DataProgram.
       01  STORAGE-REQUEST.
           05  STORAGE-OPERATION      PIC X(6).
               88  STORAGE-READ       VALUE 'READ'.
               88  STORAGE-WRITE      VALUE 'WRITE'.
           05  STORAGE-BALANCE        COPY "money.cpy".
