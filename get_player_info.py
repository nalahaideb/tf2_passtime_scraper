#get_player_info.py, returns a list with the ID (key) value at the forefront of the list
'''
list return:

[UID]
[KILLS]
[ASSISTS]
[DEATHS]
[DAMAGE]

'''

'''
"[U:1:183944202]": {"team": "Red"
 "class_stats": [{"type": "soldier"
 "kills": 19
 "assists": 4
 "deaths": 28
 "dmg": 6535
'''
#UID marks the beginning, hits marks the ending of anything we care about for players

#regex to find any line with ID, use regex.search()
UID_re = re.compile('\"\[U\:[0-9]\:[0-9]{9}\]\"')
STAT_re = re.compile('\"[a-z]{1,}\": ')
STAT_value_re = re.compile('[0-9]{1,}')

#give it the starting point of the list, it will get the 5 fields, returning the list at that point
def get_player_info(list_):
  #convert ID into matched UID expression, then to tuple of begin/end nums, then into a substring
  ID = UID_re.search(list_[0])
  ID = ID.span()
  ID = list_[0][ID[0]:ID[1]]
  tally = ['\"kills\"', '\"assists\"', '\"deaths\"', '\"dmg\"']
  i = 0, k = 0
  ret_list = [ID]
  while i < len(tally) && k < len(list_):
    find = list_[k].find(tally[i])
    if (find >= 0):
      find = STAT_re.search(list_[k])
      ret_list.push_back(list_[k][find.end():])
      i += 1
    k += 1
  return ret_list

#this is doing some redundant checks (rechecking elements i already passed in "get_player_info()", but thats a fix for after the program works
def get_player_info_from_match(list_):
  k = 0
  player_stats = []
  for i in list_:
    find_UID = UID_re.match(i)
    if (find_UID != None):
      player_stats.append(get_player_info(list_[k:]))
  return player_stats
