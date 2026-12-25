       IDENTIFICATION DIVISION.
       PROGRAM-ID. AccountExport.
      *> Prints the balance and transactions as JSON or CSV.

       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
       COPY "journal-select.cpy".

       DATA DIVISION.
       FILE SECTION.
       COPY "journal-record.cpy".
       WORKING-STORAGE SECTION.
       COPY "journal-state.cpy".
       COPY "storage.cpy".
       01  EXPORT-FORMAT              PIC X(20).
           88  FORMAT-JSON            VALUE 'json'.
           88  FORMAT-CSV             VALUE 'csv'.
       01  AMOUNT-SHOWN               PIC Z(5)9.99.
       01  BALANCE-SHOWN              PIC Z(5)9.99.
       01  ROW-START                  PIC X(5) VALUE "    {".

       PROCEDURE DIVISION.
       MAIN-LOGIC.
           ACCEPT EXPORT-FORMAT FROM COMMAND-LINE
           IF FORMAT-JSON OR FORMAT-CSV
               PERFORM EXPORT-ACCOUNT
           ELSE
               DISPLAY "Usage: accountexport json|csv" UPON SYSERR
               MOVE 2 TO RETURN-CODE
           END-IF
           STOP RUN.

      *> DataProgram checks the whole journal before anything is shown.
       EXPORT-ACCOUNT.
           SET STORAGE-READ TO TRUE
           CALL 'DataProgram' USING STORAGE-REQUEST
           IF STORAGE-OK
               PERFORM FIND-JOURNAL
               OPEN INPUT JOURNAL-FILE
               PERFORM SHOW-HEADER
               PERFORM READ-ENTRY
               PERFORM UNTIL NOT JOURNAL-OK
                   PERFORM SHOW-ENTRY
                   PERFORM READ-ENTRY
               END-PERFORM
               PERFORM SHOW-FOOTER
               CLOSE JOURNAL-FILE
               MOVE 0 TO RETURN-CODE
           ELSE
               DISPLAY "Account file cannot be read." UPON SYSERR
               MOVE 1 TO RETURN-CODE
           END-IF.

       COPY "journal-path.cpy".

       READ-ENTRY.
           READ JOURNAL-FILE
           END-READ.

       SHOW-HEADER.
           IF FORMAT-JSON
               MOVE STORAGE-BALANCE TO BALANCE-SHOWN
               DISPLAY "{"
               DISPLAY '  "balance": ' FUNCTION TRIM(BALANCE-SHOWN) ","
               DISPLAY '  "transactions": ['
           ELSE
               DISPLAY "time,type,amount,balance"
           END-IF.

       SHOW-ENTRY.
           MOVE JOURNAL-AMOUNT TO AMOUNT-SHOWN
           MOVE JOURNAL-BALANCE TO BALANCE-SHOWN
           IF FORMAT-JSON
               DISPLAY ROW-START
                   '"time": "' JOURNAL-TIME '", '
                   '"type": "' FUNCTION TRIM(JOURNAL-TYPE) '", '
                   '"amount": ' FUNCTION TRIM(AMOUNT-SHOWN) ', '
                   '"balance": ' FUNCTION TRIM(BALANCE-SHOWN) '}'
               MOVE "   ,{" TO ROW-START
           ELSE
               DISPLAY JOURNAL-TIME "," FUNCTION TRIM(JOURNAL-TYPE) ","
                   FUNCTION TRIM(AMOUNT-SHOWN) ","
                   FUNCTION TRIM(BALANCE-SHOWN)
           END-IF.

       SHOW-FOOTER.
           IF FORMAT-JSON
               DISPLAY "  ]"
               DISPLAY "}"
           END-IF.
