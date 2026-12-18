import pandas as pd
import requests,os
from pprint import pprint
from datetime import datetime
import his_api_credentials
import time

output_logs_filepath = r'API_Health_monitoring.csv'
facility_master_mapping_file = r"HIS Servers - All IP Port details\Prod APIs URL list.xlsx"
facility_master_df = pd.read_excel(facility_master_mapping_file)

facility_list = list(facility_master_df['Unit'].unique())

def auth_token(base_url):
    credentials = {
    "userName": his_api_credentials.username,
    "password": his_api_credentials.password
    }

    api_url = '{}/api/Token/GetToken'.format(base_url)

    try:
        r = requests.post(api_url,data=credentials,timeout=(3, 10))
        return r.json()

    except requests.exceptions.ConnectTimeout:
        return {'error':True, 'Message':"Connection timeout - couldn't establish connection"}
    except requests.exceptions.ReadTimeout:
        return {'error':True, 'Message':"Read timeout - server didn't respond in time"}
    except requests.exceptions.Timeout:
        return {'error':True, 'Message':"Request timed out"}
    except requests.exceptions.ConnectionError:
        return {'error':True, 'Message':"Connection error"}
    except Exception as e:
        return {'error':True, 'Message': f"Unexpected error occurred: {e}"}

write_type = 'write'

if os.path.exists(output_logs_filepath):
    data_df = pd.read_csv(output_logs_filepath)
    print(len(data_df))
    if len(data_df)>0:
        write_type='append'

print(write_type)

timestamp = datetime.now()
time = timestamp.strftime("%I:%M:%S %p")
date = datetime.now().strftime("%d-%b-%Y")

df = pd.DataFrame()

for facility_name in facility_list:
    timestamp_1 = datetime.now()
    base_url = facility_master_df[facility_master_df['Unit']==facility_name]['Domain DNS Mapping'].values[0]
    auth_response = auth_token(base_url)
    
    if auth_response.get('access_token'):
        success = 'Yes'
        error_message = 'No error'
        
    elif auth_response.get('error'):
        success = 'No'
        error_message = auth_response['Message']
    
    elif auth_response.get('Message').lower().contains('error'):
        success = 'No'
        error_message = 'API configuration error'
    
    else:
        success = 'No'
        error_message = 'Others'
    
    timestamp_2 = datetime.now()
    
    iteration_time = (timestamp_2-timestamp_1).total_seconds()

    temp_df = pd.DataFrame({'Unit':[facility_name],'Date':[date], 'Time':[time], 'Iteration Time':[iteration_time], 'Success':[success], 'Error message':[error_message] })
    
    df = pd.concat([df,temp_df])
    
    print('{} facility check completed'.format(facility_name))
    
print(df)
    
if write_type == 'write':
    print('Inside write')
    df.to_csv(output_logs_filepath,index=False)

else:
    print('Inside append')
    df.to_csv(output_logs_filepath,index=False,mode='a',header=False)