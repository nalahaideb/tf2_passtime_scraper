import urllib.request
import os
import re
from tools import *
#===========================================================================================
#File: get_all_logs.py
#Goal: request, process and normalize all logs fitting a certain criteria 
#===========================================================================================
'''
THINGS I NEED TO DO:
- tokenize info (into classes)                               [X]
- function to get all logs from available pool of logs       []
- function to aggregate game data (top 6) from logs          [X]
- save parsed LogFile instances                              []
- pass total list of game logs to game log requester         []
- write crash reports and savefile updates to file           []
- sentinel cond to ensure we dont enter the same game logs   []
- atomize processes (shrink scope of individual functions)   []
- optimize searches and storage                              []
- cleanup and add comments on hard to read stuff             []
'''

'''
wishlist:
- give option to reset database
- convert to real database (lol)
'''

#------------------------------------------------------------------
#base url data
#------------------------------------------------------------------
base_url   = "https://logs.tf/api/v1/log?"
url_map    = "map="
url_limit  = "limit="
url_offset = "offset="

#------------------------------------------------------------------
#indexing/url info
#------------------------------------------------------------------
offset = 0 #later get this from the savefile.txt
map_    = "pass_"
limit  = 1000

#------------------------------------------------------------------
#get prior load info from savefile
#------------------------------------------------------------------
if not (os.path.exists(os.getcwd() + "/savefile.txt")):
  print("ERROR: NO SAVEFILE FOUND, STARTING FROM BASE INDEX 0 (this means i have to rebuild the database")
  save_dir = os.getcwd()
  os.system("touch %s/savefile.txt " % save_dir)
  print("making savefile here: %s/savefile.txt, DO NOT DELETE!!!!" % save_dir)
else:
  #offset -> other things idk rn
  f = open("savefile.txt", "r")
  lines = f.readline()
  SAVE_re = re.compile("<[a-zA-Z0-9]+>")
  for line in lines:
    line = SAVE_re.search()
  #idk what line ill make it save the offset at but ill tag it like "index_offset:"

#------------------------------------------------------------------
#open current stored log ID list, read into dictionary
#------------------------------------------------------------------
saved_log_IDs = None
if os.path.exists("log_table.txt"):
  saved_log_IDs = open("log_table.txt", "r")
else:
  #i could also just organize this by key (id) and find the latest one
  print('ERROR: "log_table.txt" NOT FOUND, REBUILDING DATABASE\n')
  os.system("sudo touch %s " % "log_table.txt")
  saved_log_IDs = open(os.getcwd() + "/log_table.txt", "r")
  
#------------------------------------------------------------------
#convert log IDs file to indexable list
#------------------------------------------------------------------
saved_logs = saved_log_IDs.readlines()
saved_log_IDs.close()

#buffer of logs, both past and present
log_table = {}

for line in saved_logs:
  #get ID from first element in saved string list
  id_ = line[:line.find(',')]
  log_table[id_] = line.split(',')

#------------------------------------------------------------------
#should make a sentinel value that tells the program it has the most up-to-date files, probably something like if offset >= latest_ID
#get responses with the additional offset parameter (should start from latest saved)
#------------------------------------------------------------------
pass_time_url = base_url + (url_map + map_) + '&' + (url_limit + str(limit))

#------------------------------------------------------------------
#gets one batch of logs with an offset key
#when i include limit option, change this (give limit default value 1000)
#------------------------------------------------------------------
def fetch_logs(url, offset):
  print("fetching logs from %s" % url + offset)

  req = urllib.request.Request(
    url + offset,
    headers = {"User-Agent": "Mozilla/5.0"})
  
  with urllib.request.urlopen(req) as log_ID_response:
    chunks = []
    byte_size = 8192
    while True:
      chunk = log_ID_response.read(byte_size)
      if not chunk:
        break
      chunks.append(chunk)
    raw_logs = b"".join(chunks)
    raw_logs = raw_logs.decode('utf-8')
    #print(type(raw_logs))
    return raw_logs


#------------------------------------------------------------------
#given an UNCLEAN FILTHY string of log data, it splits along boundaries { or } or \n
#and tries to remove empty strings or strings with only spaces

#RETURNS: list of partially cleaned fields, handled by clean_map_data() in tools.py when making LogFile class
#------------------------------------------------------------------
def clean_map_logs(ls):
  ret_ls = []
  work_list = re.split('{|}|\n', ls)
  pass_list = []
  SPACES_re = re.compile(" {1,}\Z")
  INT_re = re.compile("\"total\": [0-9]{1,}")
  total = INT_re.search(ls)
  #print("total =", total)
  total = ls[:total.end()]
  #print("total =", total)
  total = total[total.rfind(" ") + 1:]
  #print("total =", total)
  
  for entry in work_list:

    #get rid of leading spaces
    leading_spaces = SPACES_re.match(entry)
    if leading_spaces:
      entry = entry[leading_spaces.end():]
      
    #get rid of all commas to setup proper storage later
    entry = entry.replace(',', '')
    if entry:
      pass_list.append(entry)
    
  i = 0
  while i < len(pass_list):
    if pass_list[i].find('\"id\":') >= 0:
      try:
        #id -> players fields guaranteed to be sequential, gets all or none
        attributes = pass_list[i : i + 6]
        # attributes = []
        # for k in range(i, i + 5):
        #   attributes.append(pass_list[k])
        # print("attributes length = ", len(attributes), "attributes = ", attributes)
        ret_ls.append(LogFile(attributes))
      except Exception as e:
        print("\nERROR: clean_map_logs(list) -> list, EXCEPTION IN CREATING ATTRIBUTE LIST, EXCEPTION: %s\n" % e)
      i += 6
    else:
      i += 1
  return ret_ls, int(total)

#------------------------------------------------------------------
#write all existing logfiles into the savefile buffer (if it isnt already there)
#accepts lists of LogFile objects
#------------------------------------------------------------------
def save_LogFile_buffer(ls):
  if ls or len(ls) <= 0:
    for entry in ls:
      if entry.id() not in log_table:
        #print("entry aslist = ", entry.as_list())
        log_table[entry.id()] = entry.as_list()
        # print("log[%s] = %s\n" %(entry.id(), log_table[entry.id()]))
  else:
    print("WARNING: save_LogFile_Buffer(list) -> NULL, list = NULL or empty\n")
    
#------------------------------------------------------------------
#compare all existing logs in buffer and in file, if in buffer and NOT in file, add to save list, if in file and NOT in buffer, panic :^)
#------------------------------------------------------------------
def write_LogFile_buffer_to_file(log_table):
  write_logs = open(os.getcwd() + "/log_table.txt", "r+")
  save_log_as_lines = write_logs.readlines()
  write_logs.close()
  unsaved_logs = log_table
  
  #check against existing saved logs, save whatever is left. this can definitely be made better, but it first must be made
  for line in save_log_as_lines:
    saved_log_id = line[:line.find(',')]
    if saved_log_id in unsaved_logs:
      del unsaved_logs[saved_log_id]
      
  #combine dictionary remnants
  log_table |= unsaved_logs
  with open(os.getcwd() + "/log_table.txt", "a+") as logwrite:
    f = ''
  
    for entry in log_table:
      try:
        x = ','.join(log_table[entry]) + '\n'
        f += x
      except Exception as e:
        print("ERROR: write_LogFile_buffer_to_file(dict) -> NULL, FAILED TO EXTRACT LOG, EXCEPTION: %s" % e)
        continue
      # print("len logs = ", len(log_table))
    # print(f, "F!!!")
    logwrite.write(f)
    
#------------------------------------------------------------------
#testbed
#------------------------------------------------------------------
total = offset + 1
while offset < total:
  print("COUNTER:  [offset =", offset, "total =", total, ']')
  logs = fetch_logs(pass_time_url, '&' + url_offset + str(offset))
  print("CLEANING: [cleaning %s logs...]" % len(logs))
  logs, total = clean_map_logs(logs)
  print("SAVING:   [saving %s logs to buffer...]" % len(logs)) 
  save_LogFile_buffer(logs)
  write_LogFile_buffer_to_file(log_table)
  offset += limit
  print('\n\n\n')
