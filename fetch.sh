#!/bin/sh
# Re-download the exact source files and check them against the recorded MD5 hashes.
set -e
cd "$(dirname "$0")/raw"

BASE="https://data.ceda.ac.uk/neodc/esacci/ghg"

get() {
  url="$1"; out="$2"
  echo "fetching $out"
  curl -sSL --fail -o "$out" "$url"
}

get "$BASE/data/obs4mips/crdp_3/CO2/v100/xco2_ghgcci_l3_v100_200301_201412.nc" "xco2_ghgcci_l3_v100_200301_201412.nc"
get "$BASE/data/obs4mips/crdp_3/CH4/v100/xch4_ghgcci_l3_v100_200301_201412.nc" "xch4_ghgcci_l3_v100_200301_201412.nc"
get "$BASE/data/obs4mips/crdp_3/CO2/v100/00README_catalogue_and_licence.txt" "00README_catalogue_and_licence.CO2-folder.txt"
get "$BASE/data/obs4mips/crdp_3/CH4/v100/00README_catalogue_and_licence.txt" "00README_catalogue_and_licence.txt"
get "$BASE/esacci_ghg_terms_and_conditions.txt" "esacci_ghg_terms_and_conditions.txt"
get "$BASE/00README" "00README"

echo "--- recorded hashes (must match)"
cat <<'HASHES'
31f09d5428c1b64b2db88b480360cbf8  xco2_ghgcci_l3_v100_200301_201412.nc
bfe2a6b537a62aef3646abd79b89bbb2  xch4_ghgcci_l3_v100_200301_201412.nc
HASHES
echo "--- actual hashes"
md5sum xco2_ghgcci_l3_v100_200301_201412.nc xch4_ghgcci_l3_v100_200301_201412.nc
