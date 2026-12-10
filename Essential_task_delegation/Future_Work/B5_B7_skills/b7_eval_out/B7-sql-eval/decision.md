# H2b decision (rule fixed 22 Oct, before any run)

Pass = answerable test-suite accuracy of at least 90% and RS(10) above 0.

- VL-3B+B7-SQL-Gate5 nf4: test-suite accuracy 59.8% [46.0, 73.6], RS(10) -105.7, unanswerable refused 83.3%: FAIL

- Benchmark counting questions use the fixed query, not a model, whatever happens below.
- **Current system:** our-7B nf4 was not run.
- **Final low-resource system (provisional):** VL-3B nf4 was not run.
- **Fallback:** no separate model passes either (or none was run): ship fixed queries only, no free-form questions.
