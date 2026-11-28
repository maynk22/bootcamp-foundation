import pandas as pd
import numpy as np

claims = pd.read_csv('../../data/week2day4/claims.csv')
customers = pd.read_csv('../../data/week2day4/customers_raw.csv')
policies = pd.read_csv('../../data/week2day4/policies.csv')

################ PART A ################
#I don't know how to create regex, apart from that I mostly understood what str function to use when. 
# But since all the questions require mostly regex and I'm using help to create regex I don't thinkn I should continue solving.

################ PART B ################
cust_copy = customers.copy()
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
print(signup_on_weekends)
signup_valid_date = cust_copy.cleaned_signup_date.notna().sum()
print(signup_valid_date)
share_of_weekend_signup = (signup_on_weekends/signup_valid_date).round(2)
print(share_of_weekend_signup)