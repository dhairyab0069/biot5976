from pathlib import Path
import cleaning, experiments
from main import show

DATA = Path(__file__).resolve().parent.parent / "data"


def main():		# its own entry point instead of growing main.py, so week 4 reruns without the slow week 2 test
    base = cleaning.build_base(cleaning.load_raw())
    show("Week 4: Model A, adjusted odds ratio for ADHD", experiments.model_a(base), "week4_model_a")
    show("Week 4: Model B, autism severity by ADHD", experiments.model_b(base), "week4_model_b")
    show("Week 4: replication across survey years", experiments.replication({
        "2022": DATA / "2022" / "nsch_2022e_topical.dta", "2023": DATA / "2023" / "nsch_2023e_topical.dta",
        "2024": DATA / "nsch_2024e_topical.dta"}), "week4_replication")
    show("Week 4: odds ratio by sex", experiments.by_sex(base), "week4_by_sex")


if __name__ == "__main__":
    main()
