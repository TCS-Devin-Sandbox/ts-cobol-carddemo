# Knowledge base build report - CARDDEMO

Customer TCS / Portfolio CardDemo / App CARDDEMO  
Built 2026-12-03T16:04:04Z (kb 1.2.0)

## Reports

80/80 CSVs loaded.

| File | Status | Issues |
|---|---|---|
| BusinessR1_Job_business_context.csv | warn | 1 column(s) not in catalog |
| BusinessR2_Program_business_context.csv | warn | 1 column(s) not in catalog |
| SeedFilesR16_All_Dataset_Inventory.csv | warn | 1 column(s) not in catalog |
| SeedFilesR1_Potential_SeedFiles.csv | warn | 3 catalog column(s) missing |
| UtilitiesrR1_Job_program_utility.csv | warn | 1 catalog column(s) missing |

- Customer_Name: expected `TCS`, found ['TCS'] - ok
- Portfolio_Name: expected `CardDemo`, found ['CardDemo'] - ok
- App_Name: expected `CARDDEMO`, found ['CARDDEMO'] - ok

## BRDs

65 BRDs ({'JOB': 36, 'PROGRAM': 29}), 687 sections.


## Source index

245 files, 1062 references, roots ['app'], commit `15bc5ef2045e0fee24ee2f7778e20e26c60e9005`.

| Type | Files |
|---|---|
| ASM | 2 |
| BMS | 21 |
| BMS_COPYBOOK | 22 |
| COBOL | 46 |
| CONTROL | 8 |
| COPYBOOK | 41 |
| CSD | 5 |
| DATA | 24 |
| DBD | 4 |
| DCLGEN | 3 |
| DDL | 6 |
| DOC | 3 |
| JCL | 48 |
| MACRO | 2 |
| OTHER | 1 |
| PLI | 1 |
| PROC | 2 |
| PSB | 4 |
| SCHEDULER | 2 |

Dynamic CALL/LINK/XCTL sites: 33 ({'single_candidate': 13, 'multiple_candidates': 19, 'unresolved': 1}). Scheduler: 32 job definitions, 40 dependencies. JCL symbol assignments: 9.

Unresolved dynamic targets:
- CBTRNDYN app/app-transaction-type-db2/cbl/CBTRNDYN.cbl:62 WS-PGM-NAME: no literal VALUE/MOVE/table entry for this variable in the program or its copybooks (set at run time, e.g. from COMMAREA, PARM or a file)

## Cross-check

### Programs

In reports 29, in source 49, with BRD 29.

- reports without source (0): -
- reports without brd (0): -
- source not in reports (20): CBEXPORT, CBFEECAL, CBFEEDRV, CBIMPORT, CBPAUP0C, CBTRNDYN, COACCT01, COBDATFT, COBTUPDT, CODATE01, COPAUA0C, COPAUS0C, COPAUS1C, COPAUS2C, COTRTLIC, COTRTUPC, DBUNLDGS, MVSWAIT, PAUDBLOD, PAUDBUNL
- brd not in reports (0): -

### Jobs

In reports 36, in source 50, with BRD 36.

- reports without source (0): -
- reports without brd (0): -
- source not in reports (14): CBEXPORT, CBIMPORT, CBPAUP0J, CREADB2, CREADB21, DBPAUTP0, FEECALC, FTPJCL, LOADPADB, MNTTRDB2, MNTTRDYN, TRANEXTR, UNLDGSAM, UNLDPADB
- brd not in reports (0): -
