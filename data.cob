       IDENTIFICATION DIVISION.
       PROGRAM-ID. DataProgram.
      *> Owns the account balance, kept in a journal file.

       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
       COPY "journal-select.cpy".

       DATA DIVISION.
       FILE SECTION.
       COPY "journal-record.cpy".
       WORKING-STORAGE SECTION.
       01  OPENING-BALANCE            CONSTANT AS 1000.00.
       COPY "journal-state.cpy".
       01  TIME-NOW                   PIC X(21).

       LINKAGE SECTION.
       COPY "storage.cpy".

       PROCEDURE DIVISION USING STORAGE-REQUEST.
       MAIN-LOGIC.
           SET STORAGE-OK TO TRUE
           PERFORM FIND-JOURNAL
           EVALUATE TRUE
               WHEN STORAGE-READ
                   PERFORM LOAD-BALANCE
               WHEN STORAGE-WRITE
                   PERFORM APPEND-ENTRY
               WHEN OTHER
                   SET STORAGE-FAILED TO TRUE
           END-EVALUATE
           GOBACK.

       COPY "journal-path.cpy".

      *> Replay the journal. A missing file means a new account.
       LOAD-BALANCE.
           MOVE OPENING-BALANCE TO STORAGE-BALANCE
           OPEN INPUT JOURNAL-FILE
           IF JOURNAL-OPENED
               PERFORM READ-ENTRY
               PERFORM UNTIL NOT JOURNAL-OK
                   PERFORM CHECK-ENTRY
                   PERFORM READ-ENTRY
               END-PERFORM
               IF NOT JOURNAL-AT-END
                   SET STORAGE-FAILED TO TRUE
               END-IF
               CLOSE JOURNAL-FILE
           ELSE
               SET STORAGE-FAILED TO TRUE
           END-IF.

       READ-ENTRY.
           READ JOURNAL-FILE
           END-READ.

      *> Every entry must follow from the balance before it.
       CHECK-ENTRY.
           IF JOURNAL-AMOUNT IS NUMERIC AND JOURNAL-BALANCE IS NUMERIC
               PERFORM APPLY-ENTRY
           ELSE
               SET STORAGE-FAILED TO TRUE
           END-IF
           IF STORAGE-BALANCE NOT = JOURNAL-BALANCE
               SET STORAGE-FAILED TO TRUE
           END-IF.

       APPLY-ENTRY.
           EVALUATE TRUE
               WHEN JOURNAL-CREDIT
                   ADD JOURNAL-AMOUNT TO STORAGE-BALANCE
                       ON SIZE ERROR
                           SET STORAGE-FAILED TO TRUE
                   END-ADD
               WHEN JOURNAL-DEBIT AND JOURNAL-AMOUNT <= STORAGE-BALANCE
                   SUBTRACT JOURNAL-AMOUNT FROM STORAGE-BALANCE
               WHEN OTHER
                   SET STORAGE-FAILED TO TRUE
           END-EVALUATE.

       APPEND-ENTRY.
           OPEN EXTEND JOURNAL-FILE
           IF JOURNAL-OPENED
               PERFORM BUILD-ENTRY
               WRITE JOURNAL-ENTRY
               IF NOT JOURNAL-OK
                   SET STORAGE-FAILED TO TRUE
               END-IF
               CLOSE JOURNAL-FILE
               IF NOT JOURNAL-OK
                   SET STORAGE-FAILED TO TRUE
               END-IF
           ELSE
               SET STORAGE-FAILED TO TRUE
           END-IF.

       BUILD-ENTRY.
           MOVE FUNCTION CURRENT-DATE TO TIME-NOW
           MOVE SPACES TO JOURNAL-ENTRY
           STRING TIME-NOW(1:4) "-" TIME-NOW(5:2) "-" TIME-NOW(7:2)
               "T" TIME-NOW(9:2) ":" TIME-NOW(11:2) ":" TIME-NOW(13:2)
               DELIMITED BY SIZE INTO JOURNAL-TIME
           MOVE STORAGE-TYPE TO JOURNAL-TYPE
           MOVE STORAGE-AMOUNT TO JOURNAL-AMOUNT
           MOVE STORAGE-BALANCE TO JOURNAL-BALANCE.
