# Filecoin Minting Analysis

A quantitative analysis tool designed to compute Filecoin's current minting status, specifically decoupling **Simple Minting** and **Baseline Minting** issuance.

## Overview
This project processes daily historical network power data (sourced from Starboard/Spacescope) to reconstruct the "Effective Network Time" ($\theta$) and calculate token emissions according to the official [Filecoin Token Specification](https://spec.filecoin.io/#section-systems.filecoin_token.minting_model).

## Key Metrics
- **Total Minted Supply**: Breakdown of tokens minted via simple vs. baseline mechanisms.
- **Daily Emission Rates**: Current FIL/day issuance for both components.
- **Remaining Supply**: Calculation of deferred baseline tokens and remaining simple allocation.
- **Network Progress**: Comparison of current Raw Byte Power against the protocol's Baseline Target.

## Usage
1. Ensure `data/Network_Storage_Capacity.csv` is present.
2. Install dependencies and run:
   ```bash
   poetry install
   poetry run analyze
   ```
