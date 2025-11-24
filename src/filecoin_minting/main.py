import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path

# --- CONFIGURATION ---
FIL_BASE = 2_000_000_000
M_INF_S = 330_000_000       # Simple Minting Cap (30% of Mining Alloc)
M_INF_B = 770_000_000       # Baseline Minting Cap (70% of Mining Alloc)
SECONDS_IN_YEAR = 365.25 * 24 * 3600 
LAMBDA = np.log(2) / (6 * SECONDS_IN_YEAR) 


def analyze():
    base_dir = Path(__file__).resolve().parent.parent.parent
    csv_path = base_dir / "data" / "Network_Storage_Capacity.csv"

    # 1. Load Data
    df = pd.read_csv(csv_path)
    
    # 2. Preprocessing
    df['stateTime'] = pd.to_datetime(df['stateTime'])
    df = df.sort_values('stateTime').reset_index(drop=True)
    
    start_time = df['stateTime'].iloc[0]
    df['t_sec'] = (df['stateTime'] - start_time).dt.total_seconds()
    t_vec = df['t_sec'].values
    
    r_vec = df['Network RB Power'].values   # R(t)
    b_vec = df['Baseline Power'].values     # b(t)

    # 3. Calculate Capped Power
    r_bar = np.minimum(r_vec, b_vec)

    # 4. Integrate 
    dt_vec = np.diff(t_vec)
    
    r_bar_avg = 0.5 * (r_bar[:-1] + r_bar[1:])
    r_sigma = np.concatenate(([0], np.cumsum(r_bar_avg * dt_vec)))
    
    b_avg = 0.5 * (b_vec[:-1] + b_vec[1:])
    b_cum = np.concatenate(([0], np.cumsum(b_avg * dt_vec)))
    
    # 5. Solve for Theta (Effective Time)
    theta_vec = np.interp(r_sigma, b_cum, t_vec)

    # 6. Calculate Minting
    m_simple = M_INF_S * (1 - np.exp(-LAMBDA * t_vec))
    m_baseline = M_INF_B * (1 - np.exp(-LAMBDA * theta_vec))
    m_total = m_simple + m_baseline

    # 7. Calculate Daily Rates (Current)
    seconds_in_day = 86400
    if len(t_vec) > 1:
        dt_last = t_vec[-1] - t_vec[-2]
        rate_simple = (m_simple[-1] - m_simple[-2]) * (seconds_in_day / dt_last)
        rate_baseline = (m_baseline[-1] - m_baseline[-2]) * (seconds_in_day / dt_last)
    else:
        rate_simple = 0
        rate_baseline = 0

    # 8. Comparison Stats (Power in EiB)
    current_power_eib = r_vec[-1] 
    current_baseline_eib = b_vec[-1]
    
    # 9. Output
    print(f"--- FILECOIN MINTING ANALYSIS ---")
    print(f"Date: {df['stateTime'].iloc[-1].date()}")
    print("-" * 30)
    print(f"NETWORK CONTEXT")
    print(f"* Current Raw Power:   {current_power_eib:.2f} EiB")
    print(f"* Target Baseline:     {current_baseline_eib:.2f} EiB")
    print(f"* Progress vs Target:  {(current_power_eib / current_baseline_eib) * 100:.1f}%")
    print("-" * 30)
    print(f"TOTAL MINTED (Million FIL)")
    print(f"* Simple:   {m_simple[-1]/1e6:.2f} M")
    print(f"* Baseline: {m_baseline[-1]/1e6:.2f} M")
    print(f"* TOTAL:    {m_total[-1]/1e6:.2f} M")
    print("-" * 30)
    print(f"REMAINING SUPPLY (Million FIL)")
    print(f"* Simple:   {(M_INF_S - m_simple[-1])/1e6:.2f} M")
    print(f"* Baseline: {(M_INF_B - m_baseline[-1])/1e6:.2f} M")
    print("-" * 30)
    print(f"DAILY RATES")
    print(f"* Simple Rate:     {rate_simple:,.0f} FIL/day")
    print(f"* Baseline Rate:   {rate_baseline:,.0f} FIL/day")


if __name__ == "__main__":
    analyze()
