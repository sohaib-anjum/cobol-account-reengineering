       IDENTIFICATION DIVISION.
       PROGRAM-ID. ParseAmount.
      *> Turns typed text into an amount, or rejects it. Never changes
      *> the value: only digits, one point and up to 2 decimals.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  LONGEST-TEXT               CONSTANT AS 20.
       01  CLEAN-TEXT                 PIC X(80).
       01  OTHER-CHARACTERS           PIC X(80).
       01  EXACT-VALUE                PIC 9(20)V9(18).

       LINKAGE SECTION.
       COPY "amount.cpy".

       PROCEDURE DIVISION USING AMOUNT-REQUEST.
       MAIN-LOGIC.
           SET AMOUNT-INVALID TO TRUE
           MOVE 0 TO AMOUNT-VALUE
           MOVE FUNCTION TRIM(AMOUNT-TEXT) TO CLEAN-TEXT
           MOVE CLEAN-TEXT TO OTHER-CHARACTERS
           INSPECT OTHER-CHARACTERS CONVERTING "0123456789."
               TO SPACES
           IF OTHER-CHARACTERS = SPACES
              AND FUNCTION LENGTH(FUNCTION TRIM(CLEAN-TEXT))
                  <= LONGEST-TEXT
              AND FUNCTION TEST-NUMVAL(FUNCTION TRIM(CLEAN-TEXT)) = 0
               PERFORM STORE-VALUE
           END-IF
           GOBACK.

       STORE-VALUE.
           MOVE FUNCTION NUMVAL(CLEAN-TEXT) TO EXACT-VALUE
           COMPUTE AMOUNT-VALUE = EXACT-VALUE
               ON SIZE ERROR
                   MOVE 0 TO AMOUNT-VALUE
               NOT ON SIZE ERROR
                   PERFORM CHECK-DECIMALS
           END-COMPUTE.

       CHECK-DECIMALS.
           IF AMOUNT-VALUE = EXACT-VALUE
               SET AMOUNT-VALID TO TRUE
           ELSE
               MOVE 0 TO AMOUNT-VALUE
           END-IF.
