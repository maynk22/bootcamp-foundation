import pandas as pd
import numpy as np

claims = pd.read_csv('../../data/week2day4/claims.csv')
customers = pd.read_csv('../../data/week2day4/customers_raw.csv')
policies = pd.read_csv('../../data/week2day4/policies.csv')
cust_copy = customers.copy()
pol_copy = policies.copy()
claims_copy = claims.copy()

################ PART A ################
#I don't know how to create regex, apart from that I mostly understood what str function to use when. 
# But since all the questions require mostly regex and I'm using help to create regex I don't thinkn I should continue solving.

################ PART B ################
##1. Convert signup_date to real dates with an explicit format and errors="coerce". Count the NaTs. List the distinct raw values that failed (the rows where the new column is missing but the original text is not). What are the two kinds of failure?
cust_copy['cleaned_signup_date'] = pd.to_datetime(cust_copy['signup_date'], format="%Y-%m-%d", errors='coerce')
# print(cust_copy['cleaned_signup_date'].isna().sum())
missing_dates = cust_copy[cust_copy['signup_date'].notna() & cust_copy['cleaned_signup_date'].isna()]['signup_date'].value_counts()
# print(missing_dates)

#2. Parts. Add signup_year, signup_month, signup_month_name, signup_dow (day name). Show signups per year. Find the busiest year-month and its count. Why is signup_year a decimal like 2024.0, and how do you keep it a whole number?
cust_copy['signup_year'] = cust_copy['cleaned_signup_date'].dt.year.astype("Int64")
cust_copy['signup_month'] = cust_copy['cleaned_signup_date'].dt.month
cust_copy['signup_month_name'] = cust_copy['cleaned_signup_date'].dt.month_name()
cust_copy['signup_dow'] = cust_copy['cleaned_signup_date'].dt.day_name()
cust_copy['year_month'] = cust_copy['cleaned_signup_date'].dt.to_period('M')
signups_per_year = cust_copy.groupby('signup_year')['customer_id'].count()
busiest_month_year = cust_copy.groupby('year_month')['customer_id'].count().sort_values(ascending=False).head(1)
# print(signups_per_year)
# print(busiest_month_year)

#3. Tenure. With a fixed as-of date of 2026-11-28, add tenure_days. Report min, max and median. How many customers have under 500 days?
fixed_date = 2026-11-28
cust_copy['tenure'] = (pd.Timestamp("2026-11-28") - cust_copy['cleaned_signup_date']).dt.days.astype("Int64")
#print(cust_copy)
date_arth = cust_copy['tenure'].agg(['mean', 'min', 'max'])
#print(date_arth)
cust_tenure_under_500 = (cust_copy.tenure < 500).sum()
#print(cust_tenure_under_500)

#4. Weekends. What share of signups fell on a Saturday or Sunday? Two of seven days are weekend days. How close is your figure to that, and what would a big gap suggest?
signup_on_weekends = ((cust_copy.signup_dow == 'Saturday') | (cust_copy.signup_dow == 'Sunday')).sum()
# print(signup_on_weekends)
signup_valid_date = cust_copy.cleaned_signup_date.notna().sum()
# print(signup_valid_date)
share_of_weekend_signup = (signup_on_weekends/signup_valid_date).round(2)
# print(share_of_weekend_signup)

################ PART C ################
#1. Risk band. Rule: risk_score 70 or more is High, 40 to 69 is Medium, below 40 is Low. Do it twice: once with apply(f, axis=1) and once with np.select. Assert both give the same answer on the first 2,000 rows. Then time both and fill in the table below.
pol_copy['risk_band'] = np.select([pol_copy.risk_score >= 70, pol_copy.risk_score >= 40], ["High", "Medium"], "Low")
# print(pol_copy)

#2. Loaded premium. Rule: Active policies with risk 70 or more pay 15 percent extra; everyone else pays the base premium. Do it with apply and with np.where. Assert the same answer, time both, and report the total extra premium collected on the original 20,000 rows.
pol_copy['Loaded Premium'] = np.select([pol_copy.risk_score >= 70], [pol_copy.annual_premium * 1.15], pol_copy.annual_premium)
#print(pol_copy)

#3. Lookup. Commission rates: Home 10 percent, Auto 8 percent, Marine 12 percent. Add commission_rate with .map. How many policies come out missing, and which product do they all belong to? Fill them with 5 percent deliberately, and explain why .map showing the gap is helpful.
def comm_assign(x):
    if x == 'Home':
        return 10
    elif x == 'Auto':
        return 8
    elif x == 'Marine':
        return 12
    else:
        return 5

# pol_copy['commission_rate'] = pol_copy['product'].map(lambda x: comm_assign(x))
# print(pol_copy)

#4. Masks. With masks only, find the number of policies and the total premium for Lapsed or Cancelled policies with risk_score below 30. Then set a new column review_flag to True for them using .loc.
mask = pol_copy.status.isin(["Lapsed", "Cancelled"]) & (pol_copy.risk_score < 30)
pol_copy["review_flag"] = False
pol_copy.loc[mask, "review_flag"] = True

#5. Judgement. In two sentences: name one situation where you would still use apply, and what you would check first before accepting it.
# I'll use apply() method when I want to use complex function for data modification.
# I'll check if the conditions can be implemented without much complications, then I'll go with inline checks.

################ PART D ################
#1. Daily totals. Convert claim_date to dates. Build one row per day of 2024 with total (sum of amounts) and n (count of claims). Make sure all 366 days are present, with zero for days with no claims. How many zero days, and which date?
claims_copy['claim_date'] = pd.to_datetime(claims_copy['claim_date'], format='%Y-%m-%d', errors='coerce')
dates = pd.date_range(start='2024-01-01', end='2024-12-31', freq='D')
#print(dates)
df = pd.DataFrame({
    "dates": dates,
    "total": claims_copy.groupby('claim_date')['claim_amount'].sum().reindex(dates, fill_value=0),
    "n": claims_copy.groupby('claim_date')['claim_id'].count().reindex(dates, fill_value=0)
})
#print(df)
dates_with_no_value = df[(df['total']==0) & (df['n']==0)]
#print(dates_with_no_value)

#2. Running total and record. Add running_total (cumsum) and record_day (cummax of total). Assert the last running total equals the sum of all claims. On how many days was a new daily record set?
df['running_total'] = df['total'].cumsum()
df['record_day'] = df['total'].cummax()
#print(df)
new_record = df['total'] > df['record_day'].shift(1)
assert np.isclose(df["running_total"].iloc[-1], claims_copy["claim_amount"].sum())
#print(new_record.sum())

#3. Change from the previous day. Add chg_vs_prev with diff, and prev_day with shift(1). Assert that diff equals total - prev_day (ignore row one). Add pct_vs_prev with pct_change and look at the value on the zero day. Then run `pd.Series([5, 0, 5]).pct_change()` and say what a zero does to the next value. Add same_day_last_week with shift(7). On which date was the biggest jump up from the previous day?
df['chg_vs_prev'] = df['total'].diff()
df['prev_day'] = df['total'].shift(1)
df['pct_vs_prev'] = df['total'].pct_change()
df['same_day_last_week'] = df['total'].shift(7)
#print(pd.Series([5, 0, 5]).pct_change())
#print(df)
biggest_jump = df['chg_vs_prev'].idxmax()
#print(biggest_jump)

#4. Moving average. Add ma7 with rolling(7).mean(). On what date is the first value filled in, and how many rows are missing before it? Add ma7_early with min_periods=1 and compare the first 7 rows of both. Then do a hand check: on 2024-03-15 add the last 7 daily totals on a calculator and compare to ma7.
df['ma7'] = df['total'].rolling(7).mean()
df['ma7_early'] = df['total'].rolling(7, min_periods=1).mean()
#print(df.head(15))

#5. Per-policy running total. Sort claims by policy_id, claim_date, claim_id. Add policy_running_total with groupby().cumsum(), claim_no with groupby().cumcount() + 1, and days_since_prev_claim with groupby() and diff. Report: how many policies have claims, the largest number of claims on one policy, and how many policies have a running total that passes 5,000 at some point. For those, find the date each first passed 5,000. Then deliberately do it wrong: compute cumsum without groupby and show what goes wrong on the first claim of the second policy.
sorted_claims = claims_copy.sort_values(by=['policy_id', 'claim_date', 'claim_id'])
sorted_claims['policy_running_total'] = sorted_claims.groupby('policy_id')['claim_amount'].cumsum()
sorted_claims['claim_no'] = sorted_claims.groupby('policy_id').cumcount()+1
sorted_claims['days_since_prev_claim'] = sorted_claims.groupby('policy_id')['claim_amount'].diff().dt.days()
print(sorted_claims)
#all policies have claims
largest_claims_for_policy = sorted_claims['claim_no'].max()
print(largest_claims_for_policy)
policies_running_total_greater_5000 = sorted_claims[sorted_claims['policy_running_total'] > 5000]
first_date = policies_running_total_greater_5000.groupby('policy_id')["claim_date"].min()
print(first_date)

#6. Check one by hand. Pick a policy with at least 3 claims. Print its rows, add the amounts by hand or on a calculator, and assert your numbers equal policy_running_total. Write one sentence on what would have gone wrong if the rows were not sorted.
