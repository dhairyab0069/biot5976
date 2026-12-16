from pathlib import Path
import cleaning, experiments
from main import show

DATA = Path(__file__).resolve().parent.parent / "data"


def main():		# contract deliverables added at the end: phenotype lookup table, matched-control design and the CDC check
    base = cleaning.build_base(cleaning.load_raw())
    show("Phenotype association lookup table (weighted, vs Neither)", experiments.phenotype_table(base), "ext_phenotype_table")
    s = experiments.week3(base)[0]
    show("Matched-control design (exact match on age, sex, parent education, poverty band)", experiments.matched_design(base, s), "ext_matched_design")
    show("Check against published CDC figures", experiments.cdc_check({"2022": DATA / "2022" / "nsch_2022e_topical.dta"}), "ext_cdc_check")


if __name__ == "__main__":
    main()
