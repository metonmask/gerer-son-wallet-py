import pandas_ods_reader
import os
import requests as rq
from datetime import  datetime
from win10toast import ToastNotifier


HEADERS = {"accept": "application/json", "x-cg-demo-api-key": os.getenv("API_KEY_GECKO")}
LISTE_TOKEN_COINGECKO = [coin["id"] for coin in rq.get("https://api.coingecko.com/api/v3/coins/list").json()]
API_TLG = os.getenv("API_TLG_ALERT")
CHAT_ID_TLG_ALERT = os.getenv("CHAT_ID_TLG_ALERT")


    ## FONCTIONS ##

def getPricedata_vsUSD(liste_token):
    dict_PriceData = {}
    for token in liste_token:
        if token.lower() in LISTE_TOKEN_COINGECKO:
            params = {"ids" : token.lower(),"vs_currencies" : "usd","include_last_update_at":True}
            PriceData = rq.get("https://api.coingecko.com/api/v3/simple/price", headers=HEADERS, params=params).json()
            dict_PriceData[token.lower()] = PriceData[token.lower()]['usd']
        else:
            raise NameError("Le token n'est pas supporté par Coingecko ou n'existe pas")
    return dict_PriceData

def createAlert(coin):
    message  =f"""YOU HAVE REACH YOUR TP ON {coin} AT {datetime.now().strftime("%H:%M:%S")}. YOU HAVE TO SEND MOTHERF***ER !!!"""
    Alert_TLG(message)
    Alert_PC(message)
    
def Alert_TLG(message):
    data = {"chat_id": CHAT_ID_TLG_ALERT , "text": message}
    rq.post(f"https://api.telegram.org/bot{API_TLG}/sendMessage", data=data)

def Alert_PC(message):
    notifier = ToastNotifier()
    notifier.show_toast(title="SEND IT !!! ", msg=message, duration= 500)


    ## SCRIPT ##
if __name__ == "__main__":

    ## Read the file  

    file  =  pandas_ods_reader.read_ods("mes trucs.ods")

    ## Obtain the list of Token Names

    liste_token = list(file["Coin"])

    ## Recup the actual price of each tokens

    dict_PriceData_USD = getPricedata_vsUSD(liste_token) #{coin_id1 : Price_vs_USD, coin_id2 : Price_vs_USD, etc.}
    
    ## Compare with TP and create Alert

    for tp, coin in zip(file[file.columns[-1]], dict_PriceData_USD):
        if tp <= dict_PriceData_USD[coin]:
           createAlert(coin)