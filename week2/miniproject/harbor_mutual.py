import pandas as pd

customers_path = '../../data/raw/customers.csv'
claims_path = '../../data/raw/claims.csv'
policies_path = '../../data/raw/policies.csv'

customer_df = pd.read_csv(customers_path)
claims_df = pd.read_csv(claims_path)
policies_df = pd.read_csv(policies_path)

cust_copy = customer_df.copy()
claims_copy = claims_df.copy()
pol_copy = policies_df.copy()

# print(f"Customer Count:{cust_copy.count()}, Distinct Customer:{cust_copy.nunique()}")
# print(f"Claims Count:{claims_copy.count()}, Distinct Claims:{claims_copy.nunique()}")
# print(f"Policies Count:{pol_copy.count()}, Distinct Policies:{pol_copy.nunique()}")

def clean_customer(customer_df):
    customer_df['state'] = customer_df['state'].str.strip().str.upper()
    customer_df['full_name'] = customer_df['full_name'].str.title()
    customer_df['email'] = customer_df['email'].str.strip().str.lower()
    customer_df['date_of_birth'] = pd.to_datetime(customer_df['date_of_birth'], format="%Y-%m-%d", errors='coerce')
    customer_df = customer_df.drop_duplicates(subset=['customer_id'], keep='first')
    return customer_df

def clean_policies(policies_df):
    policies_df['state'] = policies_df['state'].str.strip().str.upper()
    policies_df['start_date'] = pd.to_datetime(policies_df['start_date'], format='%Y-%m-%d', errors='coerce')
    policies_df = policies_df.dropna(subset=['policy_id'])
    policies_df = policies_df.drop_duplicates(subset=['policy_id'], keep='first')
    return policies_df

def clean_claims(claims_df):
    claims_df['loss_date'] = pd.to_datetime(claims_df['loss_date'], format='%Y-%m-%d', errors='coerce')
    claims_df = claims_df.drop_duplicates(subset=['claim_id'])
    

customer_clean = clean_customer(cust_copy)
policies_clean = clean_policies(pol_copy)
print(customer_clean)
print(policies_clean)