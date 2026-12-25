       IDENTIFICATION DIVISION.
       PROGRAM-ID. DataProgram.
      *> Owns the account balance. The only place where it is stored.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  OPENING-BALANCE            CONSTANT AS 1000.00.
       01  SAVED-BALANCE              VALUE OPENING-BALANCE
           COPY "money.cpy".

       LINKAGE SECTION.
       COPY "storage.cpy".

       PROCEDURE DIVISION USING STORAGE-REQUEST.
       MAIN-LOGIC.
           EVALUATE TRUE
               WHEN STORAGE-READ
                   MOVE SAVED-BALANCE TO STORAGE-BALANCE
               WHEN STORAGE-WRITE
                   MOVE STORAGE-BALANCE TO SAVED-BALANCE
           END-EVALUATE
           GOBACK.
