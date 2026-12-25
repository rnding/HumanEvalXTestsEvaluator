## Generate a JaCoCo coverage report

```powershell
mvn verify
```

Open the report:

```text
target/site/jacoco/index.html
```

JaCoCo shows which solution lines and branches the tests executed. It does not measure whether the tests detect incorrect changes.

## Run PIT mutation testing

```powershell
mvn test-compile org.pitest:pitest-maven:mutationCoverage
```

Open the newest HTML report in the timestamped folder under:

```text
target/pit-reports/
```

PIT makes temporary changes to the compiled solution and reruns the tests. A killed mutation means a test detected the change; a survived mutation means the tests still passed.

## About `clean`

`clean` deletes Maven's generated `target` folder before rebuilding. This removes compiled files and **both** JaCoCo and PIT reports stored there. To rebuild and generate a fresh JaCoCo report, use:

```powershell
mvn clean verify
```

Avoid `clean` when you still need a report in `target`. Running either report command without `clean` leaves existing reports in place, though new runs may replace or add report output.

## Run both tools for a JSONL problem

In `analyze_java_problem.py`, set `PROBLEM_NUMBER` to the desired Java task number. From the repository root, run:

```powershell
python analyze_java_problem.py
```

The script copies the root `pom.xml` into `java_{problem_number}_analysis`, extracts the solution and full test harness, runs `mvn clean`, `mvn verify`, and PIT mutation coverage, then copies the reports to `summary/jacoco` and `summary/pit`. It stops on a failed command and does not overwrite an existing analysis directory.
