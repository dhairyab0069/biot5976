#!/usr/bin/env bash
# Downloads the public input files. They may not be re-posted, so they are fetched here instead of kept in git.
set -euo pipefail
cd "$(dirname "$0")"
NSCH=https://www2.census.gov/programs-surveys/nsch/datasets
mkdir -p nsch/data/2022 nsch/data/2023 shared_loci/data
(cd nsch/data && curl -sSLO $NSCH/2024/nsch_2024_topical_Stata.zip && unzip -oq nsch_2024_topical_Stata.zip)
(cd nsch/data/2022 && curl -sSLO $NSCH/2022/nsch_2022_topical_Stata.zip && unzip -oq nsch_2022_topical_Stata.zip)
(cd nsch/data/2023 && curl -sSLO $NSCH/2023/nsch_2023e_topical_Stata.zip && unzip -oq nsch_2023e_topical_Stata.zip)
cd shared_loci/data
curl -sSL -o adhd2022.meta.gz https://ndownloader.figshare.com/files/40036684        # Demontis 2023, doi 10.6084/m9.figshare.22564390
curl -sSL -o asd2019.gz https://ndownloader.figshare.com/files/28169292              # Grove 2019, doi 10.6084/m9.figshare.14671989
curl -sSL -o eur_w_ld_chr.tar.gz https://zenodo.org/api/records/8182036/files/eur_w_ld_chr.tar.gz/content && tar xzf eur_w_ld_chr.tar.gz
curl -sSL -o w_hm3.snplist.gz https://zenodo.org/api/records/7773502/files/w_hm3.snplist.gz/content
