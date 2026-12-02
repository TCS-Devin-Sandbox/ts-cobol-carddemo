Feature: CU00 List Users (COUSR00C / COUSR00) parity on the Spring Boot API
  Traces: FR-CU00-001..011, IR-CU00-001/003, ER-CU00-002, NFR-CU00-001/002, BR-CU00-001..027

  Background:
    Given the user store contains 21 test users "ZT0001" to "ZT0021"
    And I am signed on as administrator

  Scenario: Initial search returns the first page of 10 (BR-CU00-009/010/017, FR-CU00-002/003)
    When I list users starting at "ZT"
    Then I see 10 users from "ZT0001" to "ZT0010"
    And a next page is available

  Scenario: Search positions at the first key >= the entered id (BR-CU00-009, Q-CU00-04)
    When I list users starting at "ZT00155"
    Then the first user is "ZT0016"

  Scenario: PF8 forward skips the current last key (BR-CU00-015/016/018)
    When I list users starting at "ZT" after "ZT0010"
    Then I see 10 users from "ZT0011" to "ZT0020"
    And a next page is available

  Scenario: PF8 reaches the end of file (BR-CU00-019/025, FR-CU00-007)
    When I list users starting at "ZT" after "ZT0020"
    Then I see 1 users from "ZT0021" to "ZT0021"
    And no next page is available
    And the message is "You have reached the bottom of the page..."

  Scenario: PF7 backward returns the previous page in ascending order (BR-CU00-013/020)
    When I list users starting at "ZT" before "ZT0011"
    Then I see 10 users from "ZT0001" to "ZT0010"

  Scenario: Search beyond the last key (BR-CU00-024, ER-CU00-002)
    When I list users starting at "ZZZZZZZZ"
    Then I see 0 users
    And the message is "You are at the top of the page..."

  Scenario: Passwords are never returned (BR-CU00-023, BRQ-CU00-004)
    When I list users starting at "ZT"
    Then no row contains a password field

  Scenario: Only one browse cursor is accepted (IR-CU00-001)
    When I list users with both cursors
    Then the response status is 400

  Scenario: Unauthenticated access is rejected (BR-CU00-001, FR-CU00-001)
    When I list users without a token
    Then the response status is 401

  Scenario: Non-administrators are rejected (Q-CU00-07, NFR-CU00-001)
    When I list users as a regular user
    Then the response status is 403

  Scenario: Response time (NFR-CU00-002)
    When I page through the list 100 times
    Then the p95 response time is below 300 ms
