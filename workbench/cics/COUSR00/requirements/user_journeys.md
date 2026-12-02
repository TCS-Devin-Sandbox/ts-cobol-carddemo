# User Journeys — CU00 List Users

Derived from approved discovery (`../discovery/`).

| Journey | Main flow | Alternate / exception |
|---|---|---|
| UJ-01 Browse users | Admin menu -> User List -> page 1 | Empty store -> empty table + top message |
| UJ-02 Search | Type id + Enter -> list from first id >= value | No match beyond last id -> empty + 'You are at the top of the page...' |
| UJ-03 Page | Next/Previous | Boundaries -> 'already at the top/bottom' messages |
| UJ-04 Update | U beside row + Enter -> Update screen (CU02) -> Back -> list | Invalid code -> message |
| UJ-05 Delete | D beside row + Enter -> Delete screen (CU03) -> Back -> list | Invalid code -> message |
| UJ-06 Exit | F3 -> Admin menu | No session -> sign-on |
