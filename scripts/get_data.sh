#!/usr/bin/env bash
# Downloads the public input files into data/. They may not be re-posted, so they are fetched here instead of kept in git.
set -euo pipefail
cd "$(dirname "$0")/.."
get() { [ -s "$2" ] && echo "have $2" || { echo "downloading $2"; curl -fsSL -o "$2.part" "$1" && mv "$2.part" "$2"; }; }		# skip files already downloaded, so a rerun does not fetch 600 MB again
NSCH=https://www2.census.gov/programs-surveys/nsch/datasets
mkdir -p data/nsch/2022 data/nsch/2023 data/gwas
(cd data/nsch && get $NSCH/2024/nsch_2024_topical_Stata.zip nsch_2024_topical_Stata.zip && unzip -oq nsch_2024_topical_Stata.zip)
(cd data/nsch/2022 && get $NSCH/2022/nsch_2022_topical_Stata.zip nsch_2022_topical_Stata.zip && unzip -oq nsch_2022_topical_Stata.zip)
(cd data/nsch/2023 && get $NSCH/2023/nsch_2023e_topical_Stata.zip nsch_2023e_topical_Stata.zip && unzip -oq nsch_2023e_topical_Stata.zip)
cd data/gwas
get https://ndownloader.figshare.com/files/40036684 adhd2022.meta.gz       # Demontis 2023, doi 10.6084/m9.figshare.22564390
get https://ndownloader.figshare.com/files/28169292 asd2019.gz             # Grove 2019, doi 10.6084/m9.figshare.14671989
get https://zenodo.org/api/records/8182036/files/eur_w_ld_chr.tar.gz/content eur_w_ld_chr.tar.gz && tar xzf eur_w_ld_chr.tar.gz
get https://zenodo.org/api/records/7773502/files/w_hm3.snplist.gz/content w_hm3.snplist.gz
