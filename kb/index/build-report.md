# Knowledge base build report - Card_Demo

Customer TCS / Portfolio Retail Banking / App Card_Demo  
Built 2026-12-22T17:02:15Z (kb 1.6.2)

## Reports

84/84 CSVs loaded.

| File | Status | Issues |
|---|---|---|
| BusinessR1_Job_business_context.csv | warn | 1 column(s) not in catalog |
| BusinessR2_Program_business_context.csv | warn | 1 column(s) not in catalog |
| SeedFilesR16_All_Dataset_Inventory.csv | warn | 1 column(s) not in catalog |
| SeedFilesR1_Potential_SeedFiles.csv | warn | 3 catalog column(s) missing |
| UtilitiesrR1_Job_program_utility.csv | warn | 1 catalog column(s) missing |

Missing catalog reports: ProgramR1_program_summary.csv, report_counts.csv

- Customer_Name: expected `TCS`, found ['TCS'] - ok
- Portfolio_Name: expected `Retail Banking`, found ['Retail Banking'] - ok
- App_Name: expected `Card_Demo`, found ['Card_Demo'] - ok

## BRDs

65 BRDs ({'JOB': 36, 'PROGRAM': 29}), 1047 sections.


## Source index

136 files, 695 references, roots ['kb/source'], commit `6c0656640e25e920dfcff83139ef366e46e38cce`.

| Type | Files |
|---|---|
| ASM | 2 |
| BMS | 17 |
| BMS_COPYBOOK | 17 |
| COBOL | 29 |
| CONTROL | 1 |
| COPYBOOK | 29 |
| CSD | 1 |
| JCL | 36 |
| MACRO | 2 |
| PROC | 2 |

Dynamic CALL/LINK/XCTL sites: 24 ({'single_candidate': 8, 'multiple_candidates': 16, 'unresolved': 0}). Scheduler: 0 job definitions, 0 dependencies. JCL symbol assignments: 5.

## Cross-check

### Programs

In reports 0, in source 31, with BRD 29.

- reports without source (0): -
- reports without brd (0): -
- source not in reports (31): CBACT01C, CBACT02C, CBACT03C, CBACT04C, CBCUS01C, CBSTM03A, CBSTM03B, CBTRN01C, CBTRN02C, CBTRN03C, COACTUPC, COACTVWC, COADM01C, COBDATFT, COBIL00C, COBSWAIT, COCRDLIC, COCRDSLC, COCRDUPC, COMEN01C, CORPT00C, COSGN00C, COTRN00C, COTRN01C, COTRN02C, COUSR00C, COUSR01C, COUSR02C, COUSR03C, CSUTLDTC, MVSWAIT
- brd not in reports (29): CBACT01C, CBACT02C, CBACT03C, CBACT04C, CBCUS01C, CBSTM03A, CBSTM03B, CBTRN01C, CBTRN02C, CBTRN03C, COACTUPC, COACTVWC, COADM01C, COBIL00C, COBSWAIT, COCRDLIC, COCRDSLC, COCRDUPC, COMEN01C, CORPT00C, COSGN00C, COTRN00C, COTRN01C, COTRN02C, COUSR00C, COUSR01C, COUSR02C, COUSR03C, CSUTLDTC

### Jobs

In reports 36, in source 37, with BRD 36.

- reports without source (0): -
- reports without brd (0): -
- source not in reports (1): FTPJCL
- brd not in reports (0): -
