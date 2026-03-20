import urllib.request
import os
import re
from get_player_info.py import *

#if os.exists("crash_log.txt"):
  #do sumn!!!

#setup
url = "https://logs.tf/api/v1/log/"
f = open("passtime_log_ids.txt", "r")
data = f.readlines()
player_list = {}

#get ids from data in .txt file
def get_data(list_):
  id_list = []
  for i in list_:
    if i.find("\"id\":") >= 0:
      id_list.append(i[i.find("\"id\":"):i.find(',')])
  return id_list

id_list = get_data(data)

#remove this after we fix things and ensure we can continually write without crashing and losing too much data
temp_stop = 0

for log in id_list:
  if temp_stop >= 1000:
    break
  temp_stop += 1
  try:
    #get the match data out of the log DB
    with urllib.request.urlopen(url + log) as response:
      match_data = response.read().decode('utf-8')
      match_data = match_data.readlines()
      match_data = get_player_info_from_match(match_data)
      for player in match_data:
        normalized_UID = player[0][player[0].find('"'):player[0].rfind('"')]
        #player_list.update(normalized_UID : player[1:])
        try:
          
          player_list[normalized_UID] = player[1:]
          
        except Exception as f:
          opn = None
          print("EXCEPTION: %s" % f)
          while opn != 'y' or opn != 'N':
            x = input("TERMINAL FAILURE: %s not matched, continue? (y/N)" % normalized_UID)
          if (opn == 'y'):
            continue
          else:
            print("shutting down, writing to file %s" % "tempfile REPLACE ME LATER!!!!!\n")
  except Exception as e:
    print("Meesa not know wat make go very boom boom in program!!!!\n Here debug print: ", e)
