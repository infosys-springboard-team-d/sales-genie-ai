# BAC-02 — Performance and Load Testing

**Intern Name:** Parveen Shaik
**Role:** Backend Developer
**Project:** SalesGenie AI
**Task ID:** BAC-02

## 1. Objective

Review the existing backend performance and load-testing evidence, focusing on API response times, system reliability and database-related performance.

## 2. Evidence Reviewed

- QA-02 Load Test Report: ../../docs/QA-02_LOAD_TEST_REPORT.md
- Locust Load Test Script: ../../tests/load/locustfile.py
- Integration and Performance Tests: ../../tests/integration/test_workflows_and_perf.py

## 3. Existing Project-Level Load Test Results

The available Locust report records the following results:

| Metric | Recorded Result |
|---|---:|
| Total Requests | 15,042 |
| Failed Requests | 0 |
| Baseline p95 | 54 ms |
| Staging Health API p95 | 80.68 ms |
| Staging Leads API p95 | 369.08 ms |
| Staging Analytics API p95 | 470.66 ms |

These are existing project-level test results, not a new test run performed independently for this report.

## 4. Performance Observations

- The recorded load test reported zero failed requests.
- Analytics API response time was higher than the Health API response time.
- Lead and analytics endpoints should continue to be monitored under increased workloads.
- The available request count does not independently confirm that 5,000+ lead records were used in the test dataset.

## 5. Pending Validation

- Verify performance with a dataset containing 5,000+ leads.
- Record API response-time percentiles under the specified workload.
- Review database query performance under concurrent requests.
- Investigate slower endpoints if response times increase.

## 6. Conclusion

Existing load-testing evidence was reviewed and performance observations were documented. Additional validation with 5,000+ lead records is recommended before marking the full task as completed.

**Prepared by:** Parveen Shaik
**Role:** Backend Developer