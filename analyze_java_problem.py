import json
import os
import shutil
import subprocess
from pathlib import Path

PROBLEM_NUMBER = 0
ROOT = Path(__file__).resolve().parent
JSONL_PATH = ROOT / "humaneval_java_problems.jsonl"


def load_problem(number: int) -> dict[str, str]:
    task_id = f"Java/{number}"
    with JSONL_PATH.open(encoding="utf-8") as jsonl_file:
        for line in jsonl_file:
            record = json.loads(line)
            if record.get("task_id") == task_id:
                return record
    raise ValueError(f"Could not find {task_id} in {JSONL_PATH}")


def create_project(record: dict[str, str], number: int, project_dir: Path):
    java_dir = project_dir / "src" / "main" / "java"
    test_dir = project_dir / "src" / "test" / "java"
    java_dir.mkdir(parents=True)
    test_dir.mkdir(parents=True)

    (java_dir / "Solution.java").write_text(
        record["declaration"] + record["canonical_solution"], encoding="utf-8"
    )
    (java_dir / "Main.java").write_text(
        "import java.util.*;\n\n" + record["test"], encoding="utf-8"
    )
    test_class = f"Problem{number}Test"
    (test_dir / f"{test_class}.java").write_text(
        "import org.junit.Test;\n\n"
        f"public class {test_class} {{\n"
        "    @Test\n"
        "    public void runsHumanEvalTests() {\n"
        "        Main.main(new String[0]);\n"
        "    }\n"
        "}\n",
        encoding="utf-8",
    )
    shutil.copy2(ROOT / "pom.xml", project_dir / "pom.xml")


def run_maven(project_dir: Path, *arguments: str):
    command = ["mvn", *arguments]
    if os.name == "nt":
        command = ["cmd.exe", "/c", *command]
    subprocess.run(command, cwd=project_dir, check=True)


def copy_reports(project_dir: Path):
    target_dir = project_dir / "target"
    jacoco_report = target_dir / "site" / "jacoco"
    pit_report_root = target_dir / "pit-reports"
    if not jacoco_report.is_dir():
        raise FileNotFoundError(f"JaCoCo report not found: {jacoco_report}")

    if (pit_report_root / "index.html").is_file():
        pit_report = pit_report_root
    else:
        pit_reports = list(pit_report_root.glob("*/index.html"))
        if not pit_reports:
            raise FileNotFoundError(
                f"PIT HTML report not found under: {pit_report_root}"
            )
        pit_report = max(pit_reports, key=lambda report: report.stat().st_mtime).parent

    summary_dir = project_dir / "summary"
    summary_dir.mkdir()
    shutil.copytree(jacoco_report, summary_dir / "jacoco")
    shutil.copytree(pit_report, summary_dir / "pit")


def main():
    number = PROBLEM_NUMBER
    project_dir = ROOT / f"java_{number}_analysis"
    if project_dir.exists():
        raise FileExistsError(
            f"{project_dir} already exists. Move it or remove it before running this script."
        )

    record = load_problem(number)
    project_dir.mkdir()
    create_project(record, number, project_dir)

    run_maven(project_dir, "clean")
    run_maven(project_dir, "verify")
    run_maven(
        project_dir,
        "test-compile",
        "org.pitest:pitest-maven:mutationCoverage",
    )
    copy_reports(project_dir)
    print(f"Reports copied to {project_dir / 'summary'}")


if __name__ == "__main__":
    main()
