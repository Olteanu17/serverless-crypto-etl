import pandas as pd
import requests
from datetime import datetime
from sqlalchemy import create_engine

DB_CONNECTION_STR = '--------'

COINS = (
    "bitcoin,ethereum,tether,binancecoin,solana,ripple,usd-coin,cardano,"
    "avalanche-2,dogecoin,polkadot,tron,chainlink,matic-network,shiba-inu,"
    "litecoin,bitcoin-cash,leo-token,uniswap,stellar"
)

URL = f"https://api.coingecko.com/api/v3/simple/price?ids={COINS}&vs_currencies=usd&include_last_updated_at=true"

def extract_data():
    print(f"Connecting to API")
    try:
        response = requests.get(URL, timeout=10)
        if response.status_code == 200:
            return response.json()
        print(f"API Error: {response.status_code}")
        return None
    except Exception as e:
        print(f"API Exception: {e}")
        return None

def transform_data(raw_data):
    if not raw_data: return None
    
    data_list = []
    for coin_name, coin_info in raw_data.items():
        if 'usd' not in coin_info:
            print(f"Missing price for {coin_name}")
            continue
            
        entry = {
            'coin': coin_name,
            'price_usd': coin_info['usd'],
            'updated_at': datetime.fromtimestamp(coin_info.get('last_updated_at', datetime.now().timestamp()))
        }
        data_list.append(entry)
    
    if not data_list: return None
    
    df = pd.DataFrame(data_list)
    return df

def load_data(df):
    try:
        print("Connecting to AWS RDS...")
        engine = create_engine(DB_CONNECTION_STR)
        
        with engine.connect() as conn:
            df.to_sql('crypto_prices', conn, if_exists='append', index=False)
            
        print("Success! Data sent to Cloud DB.")
        return "Success"
    except Exception as e:
        print(f"DB Error: {e}")
        return f"Error: {e}"


def lambda_handler(event, context):
    print("STARTING LAMBDA PIPELINE")
    raw_data = extract_data()
    
    if raw_data:
        df = transform_data(raw_data)
        if df is not None:
            result = load_data(df)
            return {
                'statusCode': 200,
                'body': f"Pipeline executed: {result}"
            }
    
    return {
        'statusCode': 500,
        'body': "Pipeline Failed"
    }