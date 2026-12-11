#!/usr/bin/env bash
# Download PlantVillage colour images into data/color (ImageFolder layout).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p data
if [[ ! -d data/PlantVillage-Dataset/.git ]]; then
  git clone --depth 1 --filter=blob:none --sparse \
    https://github.com/spMohanty/PlantVillage-Dataset data/PlantVillage-Dataset
fi
git -C data/PlantVillage-Dataset sparse-checkout set raw/color
ln -sfn PlantVillage-Dataset/raw/color data/color
echo "Ready: data/color -> $(readlink data/color)"
