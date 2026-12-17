# Implementation plan
Inspection found an empty directory without Git metadata and a bundled Python 3.12 interpreter.
1. Build a deterministic synthetic adjusted-price panel and validate imported calendars and quotes.
2. Implement shared estimators, convex allocation programs, tail models and walk-forward accounting.
3. Verify analytical identities, feasibility, timing and costs against independent fixtures.
4. Expose the library via FastAPI and Streamlit. Persist reproducible experiment summaries in SQLite.
5. Run the study, capture measured results, document math, architecture, limitations and deployment. Smoke test both interfaces and check Docker availability.

## Second review and extension
1. Inspect all tracked candidates and test mathematical identities, execution timing, pathological inputs and solver feasibility independently.
2. Check redistribution terms for Indian assets. If unsuitable use attributed ECB INR cross rates, 2016–2025 (ten complete years) and document domestic CSV ingestion separately.
3. Freeze a common start after 252 training returns and one delay. Report chronological 50/25/25 evaluation segments, all six comparators and one-change sensitivities. No tuning on final metrics.
4. Write a mathematical learning guide tied to code.
5. Create and execute ten sequential notebooks.
6. Write interview cases, solutions and competency gates.
7. Rerun tests and summarize audit evidence, reproducibility, authorship and limitations.
