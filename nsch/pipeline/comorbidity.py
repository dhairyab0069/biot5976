import cleaning, experiments
from main import show


def main():		# comorbidity reported as effect sizes with intervals, plus checks that the result does not need a huge sample
    raw = cleaning.load_raw()
    base = cleaning.build_base(raw)
    show("Comorbidity effect sizes (95% stratified bootstrap intervals, 2,000 resamples)", experiments.comorbidity_table(base), "comorbidity_measures")
    show("Same test in small random samples", experiments.subsample_check(base), "comorbidity_subsamples")
    show("Worst cases for missing answers", experiments.missing_bounds(raw), "comorbidity_missing_bounds")


if __name__ == "__main__":
    main()
