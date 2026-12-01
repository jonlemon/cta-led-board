from settings import config
from datetime import datetime
import requests
import logging
import sys


class CtaApiException(Exception):
    pass

class CtaApi:

    def fetch_train_times() -> [dict]:
        return CtaApi._fetch_train_times(retry_attempt=0)

    def _fetch_train_times(retry_attempt: int) -> [dict]:  
        try:
            API_URL = config["cta"]["api_url"]
            API_KEY = config["cta"]["api_key"]
            #STP_ID = config["cta"]["stp_id"]
            #MAP_ID = config["cta"]["map_id"]
            ID_TYPE = config["cta"]["id_type"]
           
            if ID_TYPE == "stpid":
                 ID = config["cta"]["stp_id"]
                 
            else:
                 ID = config["cta"]["map_id"]
 
            params={
                      "key": API_KEY,
                      ID_TYPE: ID,
                      "max": 3,
                      "outputType": "JSON",
            }
         
            response = requests.get(API_URL, params=params, timeout=10)
            response.raise_for_status()
            train_data = response.json()
        
#            print('Received Response from CTA API...') 
          
            trains = train_data.get("ctatt", {}).get("eta", [])
 
            normalized_results = list(map(CtaApi._normalize_train_times, trains)) 

            return normalized_results
            #return train_data
 
        except RuntimeError:
            if retry_attempt < config['cta_api_retries']:
                logging.error('Failed to connect to CTA API. Reattempting...')
                # Recursion for retry logic because I don't care about your stack
                return CTAApi._fetch_train_times(station_code, retry_attempt + 1)
            else:
                raise CtaApiException()           

    def _normalize_train_times(train: dict) -> dict:
         route = train["rt"]  # Line code (e.g., Red, Blue, Brn, G, Org, P, Pink, Y)
         destination = train["destNm"]
         # Timestamps are returned in Chicago local time (YYYY-MM-DDTHH:MM:SS in JSON)
         arrival_dt = datetime.fromisoformat(train["arrT"])
         pred_dt = datetime.fromisoformat(train["prdt"])

         mins_away = round((arrival_dt - pred_dt).total_seconds() / 60)
         status = "Due" if train["isApp"] == "1" or mins_away <= 1 else f"{mins_away} min" 

         return {
             'route': route,
             'destination': destination,
             'status': status
         }

    def _get_line_color(line: str) -> int:
        if line == 'Red':
            return 0xFF0000
        elif line == 'Blue':
            return 0x0000FF
        elif line == 'Brn':
            return 0x895129
        elif line == 'G':
            return 0x00FF00
        elif line == 'Org':
            return 0xFF5500
        elif line == 'P':
            return 0x800080
        elif line == 'Pink':
            return 0xFFC0CB
        elif line == 'Y':
            return 0xFFFF00
        else:
            return 0xAAAAAA

