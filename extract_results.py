"""
Extract key results from the analysis notebooks by running them
"""
import pandas as pd
import numpy as np
from scipy.stats import chi2_contingency, fisher_exact, mannwhitneyu
import json

# Load data
df = pd.read_csv('hospital_data.csv')

# ========== AMBULANCE SURVIVAL ANALYSIS ==========
print("="*70)
print("AMBULANCE SURVIVAL ANALYSIS")
print("="*70)

# Filter for adults and RTI
df_adults = df[df['age'] >= 18].copy()
df_rti = df_adults[df_adults['moi'] == 'Road traffic injury (unspecified)'].copy()

# Convert dates
for col in ['doi', 'doar', 'doa', 'dodd']:
    if col in df_rti.columns:
        df_rti[col] = pd.to_datetime(df_rti[col], errors='coerce')

df_rti['arrival_datetime'] = pd.to_datetime(
    df_rti['doar'].astype(str) + ' ' + df_rti['toar'].astype(str),
    errors='coerce'
)

df_rti['death_datetime'] = pd.to_datetime(
    df_rti['dodd'].astype(str) + ' ' + df_rti['todd'].astype(str),
    errors='coerce'
)

df_rti['time_to_death_hours'] = (
    df_rti['death_datetime'] - df_rti['arrival_datetime']
).dt.total_seconds() / 3600

# Define cases and controls
df_rti['case_control_status'] = 'Excluded'
cases_mask = (df_rti['died'] == 'Yes') & (df_rti['time_to_death_hours'] <= 24)
df_rti.loc[cases_mask, 'case_control_status'] = 'Case'

controls_mask = (df_rti['died'] == 'No') | (df_rti['time_to_death_hours'] > 24)
df_rti.loc[controls_mask, 'case_control_status'] = 'Control'

df_study = df_rti[df_rti['case_control_status'].isin(['Case', 'Control'])].copy()

# Categorize transport
df_study['transport_category'] = df_study['mot'].apply(
    lambda x: 'Ambulance' if x == 'Ambulance' else 'Non-Ambulance'
)

# Key stats
total_pop = len(df_study)
cases = (df_study['case_control_status'] == 'Case').sum()
controls = (df_study['case_control_status'] == 'Control').sum()
ambulance = (df_study['transport_category'] == 'Ambulance').sum()
non_ambulance = (df_study['transport_category'] == 'Non-Ambulance').sum()

# Contingency table
contingency = pd.crosstab(
    df_study['case_control_status'],
    df_study['transport_category']
)

# Calculate Crude OR
a = contingency.loc['Case', 'Non-Ambulance']
b = contingency.loc['Control', 'Non-Ambulance']
c = contingency.loc['Case', 'Ambulance']
d = contingency.loc['Control', 'Ambulance']

odds_ratio = (a * d) / (b * c)
log_or = np.log(odds_ratio)
se_log_or = np.sqrt(1/a + 1/b + 1/c + 1/d)
ci_lower = np.exp(log_or - 1.96 * se_log_or)
ci_upper = np.exp(log_or + 1.96 * se_log_or)

chi2, p_value, _, _ = chi2_contingency(contingency)

print(f"\nTotal Population: {total_pop}")
print(f"Cases: {cases}")
print(f"Controls: {controls}")
print(f"Ambulance: {ambulance} ({ambulance/total_pop*100:.1f}%)")
print(f"Non-Ambulance: {non_ambulance} ({non_ambulance/total_pop*100:.1f}%)")
print(f"\nCrude OR: {odds_ratio:.3f}")
print(f"95% CI: [{ci_lower:.3f}, {ci_upper:.3f}]")
print(f"P-value: {p_value:.4f}")

ambulance_results = {
    'total_population': int(total_pop),
    'cases': int(cases),
    'controls': int(controls),
    'ambulance_count': int(ambulance),
    'non_ambulance_count': int(non_ambulance),
    'crude_or': float(odds_ratio),
    'ci_lower': float(ci_lower),
    'ci_upper': float(ci_upper),
    'p_value': float(p_value),
    'significant': bool(p_value < 0.05)
}

# ========== EMS NIGHT ANALYSIS ==========
print("\n" + "="*70)
print("EMS NIGHT ANALYSIS")
print("="*70)

# Filter for ambulance only
df_ambulance = df[df['mot'] == 'Ambulance'].copy()

# Extract hour
def extract_hour(time_str):
    if pd.isna(time_str):
        return None
    try:
        parts = str(time_str).strip().split(':')
        return int(parts[0])
    except:
        return None

df_ambulance['arrival_hour'] = df_ambulance['toa'].apply(extract_hour)

def classify_period(hour):
    if pd.isna(hour):
        return None
    if hour >= 20 or hour < 6:
        return 'Night'
    else:
        return 'Day'

df_ambulance['period'] = df_ambulance['arrival_hour'].apply(classify_period)

# Convert dates
for col in ['doar', 'dodd']:
    if col in df_ambulance.columns:
        df_ambulance[col] = pd.to_datetime(df_ambulance[col], errors='coerce')

df_ambulance['arrival_datetime'] = pd.to_datetime(
    df_ambulance['doar'].astype(str) + ' ' + df_ambulance['toar'].astype(str),
    errors='coerce'
)

df_ambulance['death_datetime'] = pd.to_datetime(
    df_ambulance['dodd'].astype(str) + ' ' + df_ambulance['todd'].astype(str),
    errors='coerce'
)

df_ambulance['time_to_death_hours'] = (
    df_ambulance['death_datetime'] - df_ambulance['arrival_datetime']
).dt.total_seconds() / 3600

# Define cases and controls
df_ambulance['is_case'] = (df_ambulance['died'] == 'Yes') & (df_ambulance['time_to_death_hours'] <= 24)
df_ambulance['is_control'] = (df_ambulance['died'] == 'No') | (df_ambulance['time_to_death_hours'] > 48)

df_case_control = df_ambulance[
    (df_ambulance['is_case'] | df_ambulance['is_control']) & 
    (df_ambulance['period'].notna())
].copy()

total_ambulance = len(df_case_control)
ems_cases = df_case_control['is_case'].sum()
ems_controls = df_case_control['is_control'].sum()
night_arrivals = (df_case_control['period'] == 'Night').sum()
day_arrivals = (df_case_control['period'] == 'Day').sum()

# Contingency table
contingency_ems = pd.crosstab(df_case_control['period'], df_case_control['is_case'])

# Calculate OR
a_ems = contingency_ems.loc['Night', True] if True in contingency_ems.columns else 0
b_ems = contingency_ems.loc['Night', False] if False in contingency_ems.columns else 0
c_ems = contingency_ems.loc['Day', True] if True in contingency_ems.columns else 0
d_ems = contingency_ems.loc['Day', False] if False in contingency_ems.columns else 0

odds_ratio_ems = (a_ems * d_ems) / (b_ems * c_ems) if b_ems > 0 and c_ems > 0 else 0
log_or_ems = np.log(odds_ratio_ems) if odds_ratio_ems > 0 else 0
se_log_or_ems = np.sqrt(1/a_ems + 1/b_ems + 1/c_ems + 1/d_ems) if all([a_ems, b_ems, c_ems, d_ems]) else 0
ci_lower_ems = np.exp(log_or_ems - 1.96 * se_log_or_ems) if se_log_or_ems > 0 else 0
ci_upper_ems = np.exp(log_or_ems + 1.96 * se_log_or_ems) if se_log_or_ems > 0 else 0

# Fisher's exact test
_, p_value_ems = fisher_exact([[a_ems, b_ems], [c_ems, d_ems]])

# NISS comparison
night_niss = df_case_control[df_case_control['period'] == 'Night']['niss'].dropna()
day_niss = df_case_control[df_case_control['period'] == 'Day']['niss'].dropna()
_, p_value_niss = mannwhitneyu(night_niss, day_niss, alternative='two-sided')

print(f"\nTotal Ambulance Arrivals: {total_ambulance}")
print(f"Cases: {ems_cases}")
print(f"Controls: {ems_controls}")
print(f"Night Arrivals: {night_arrivals} ({night_arrivals/total_ambulance*100:.1f}%)")
print(f"Day Arrivals: {day_arrivals} ({day_arrivals/total_ambulance*100:.1f}%)")
print(f"\nOdds Ratio: {odds_ratio_ems:.3f}")
print(f"95% CI: [{ci_lower_ems:.3f}, {ci_upper_ems:.3f}]")
print(f"Fisher's Exact P-value: {p_value_ems:.4f}")
print(f"\nMean NISS (Night): {night_niss.mean():.2f}")
print(f"Mean NISS (Day): {day_niss.mean():.2f}")
print(f"Mann-Whitney P-value: {p_value_niss:.4f}")

ems_results = {
    'total_ambulance': int(total_ambulance),
    'cases': int(ems_cases),
    'controls': int(ems_controls),
    'night_arrivals': int(night_arrivals),
    'day_arrivals': int(day_arrivals),
    'odds_ratio': float(odds_ratio_ems),
    'ci_lower': float(ci_lower_ems),
    'ci_upper': float(ci_upper_ems),
    'p_value': float(p_value_ems),
    'mean_niss_night': float(night_niss.mean()),
    'mean_niss_day': float(day_niss.mean()),
    'p_value_niss': float(p_value_niss),
    'significant': bool(p_value_ems < 0.05)
}

# Save results
results = {
    'ambulance_study': ambulance_results,
    'ems_night_study': ems_results
}

with open('dashboard_results.json', 'w') as f:
    json.dump(results, f, indent=2)

print("\n" + "="*70)
print("Results saved to dashboard_results.json")
print("="*70)
