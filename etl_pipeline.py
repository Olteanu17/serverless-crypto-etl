import requests
import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine

DB_CONNECTION_STR = '----'

COINS = (
    "bitcoin,ethereum,tether,binancecoin,solana,ripple,usd-coin,cardano,"
    "avalanche-2,dogecoin,polkadot,tron,chainlink,matic-network,shiba-inu,"
    "litecoin,bitcoin-cash,leo-token,uniswap,stellar"
)

URL = f"https://api.coingecko.com/api/v3/simple/price?ids={COINS}&vs_currencies=usd&include_last_updated_at=true"

def extract_data():
    try:
        print(f"📡 Connecting to API for {len(COINS.split(','))} coins...")
        response = requests.get(URL)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error extracting data: {response.status_code}")
            return None
    except Exception as e:
        print(f"Exception during extraction: {e}")
        return None

def transform_data(raw_data):
    if not raw_data:
        return None
    
    data_list = []
    
    for coin_name, coin_info in raw_data.items():

        if 'usd' not in coin_info:
            print(f"Missing price data for '{coin_name}'.")
            continue
            
        entry = {
            'coin': coin_name,
            'price_usd': coin_info['usd'],
            'updated_at': datetime.fromtimestamp(coin_info.get('last_updated_at', datetime.now().timestamp()))
        }
        data_list.append(entry)
    
    if not data_list:
        print("No valid data found to transform.")
        return None

    df = pd.DataFrame(data_list)
    df = df.sort_values(by='coin')
    
    print(f"Data transformed successfully! ({len(df)} rows)")
    return df

def load_data(df):
    if df is None:
        print("No data to load.")
        return

    try:
        print("Connecting to Database...")
        engine = create_engine(DB_CONNECTION_STR)
        
        df.to_sql('crypto_prices', engine, if_exists='append', index=False)
        
        print("Data successfully loaded into PostgreSQL!")
        
    except Exception as e:
        print(f"Error loading data to DB: {e}")

if __name__ == "__main__":
    print("STARTING PIPELINE")
    
    raw_data = extract_data()

    if raw_data:
        df = transform_data(raw_data)
        if df is not None:
            load_data(df)
        
    print("PIPELINE FINISHED")