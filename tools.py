import re
import datetime
#===========================================================================================
#File: tools.py
#Goal: cleanup and standardization
#===========================================================================================
'''
wishlist:

- generalize opening files with base_url and required object stuff (offset, particular match time, specific map, etc)

- standardize how JSON response objects are parsed and formatted

- player/[criterion] stat incrementer, i.e. player X got an additional 20 kills and 10 deaths, pass list to this function with UID and it will find/increment/decrement player stats. [criterion] is just a placeholder for anything you could really want, "how many kills on x map, on y day, with z weapon?"
'''

#===========================================================================================
#cleanup and standardization
#===========================================================================================

#giving this function a list should result in it matching all the
  #strings in the list and attribuing them to itself
def clean_map_data(list_):
  ret_list = []
    #get attributes from given list, order is as mentioned above in default __init__ creation of class
    #clean this up, put into lists later, also move this somewhere so its not making new re EVERY TIME it makes one, maybe just a global scope set of re for a new LogFile obj to access?
  GETID_re      = re.compile("[0-9]{1,}")
  GETTITLE_re   = re.compile("\"title\": ")
  GETMAP_re     = re.compile("\"map\": ")
  GETDATE_re    = re.compile("[0-9]{1,}")
  GETVIEWS_re   = re.compile("[0-9]{1,}")
  GETPLAYERS_re = re.compile("[0-9]{1,}")
  re_list = [GETID_re, GETTITLE_re, GETMAP_re, GETDATE_re, GETVIEWS_re, GETPLAYERS_re]
  try:
    #default if no full match, fix later
    if (len(re_list) != len(list_)):
      raise BaseException.add_note("mismatch of size") 
    #ID
    re_obj = GETID_re.search(list_[0])
    ret_list.append(list_[0][re_obj.start():])
    #title
    ret_list.append(list_[1][list_[1].find(": ") + 2:])
    #map
    ret_list.append(list_[2][list_[2].find(": ") + 2:])
    #date
    re_obj = GETDATE_re.search(list_[3])
    ret_list.append(list_[3][re_obj.start():])
    #views
    re_obj = GETVIEWS_re.search(list_[4])
    ret_list.append(list_[4][re_obj.start():])
    #players
    re_obj = GETPLAYERS_re.search(list_[5])
    ret_list.append(list_[5][re_obj.start():])
    
    return ret_list
    
  except Exception as e:
    print("\nERROR: clean_map_data(list_) -> ret_list INSTANCE FAILED, list_: [%s], EXCEPTION: %s\n" % (list_, e))
    #just try to save ID if possible
    if list_[0]:
      return [list_[0], None, None,
              None, None, None]
    return None


#all data is stored as strings, use methods to request numerical data
class LogFile:
  #create object from list
  def __init__(self, list_):
    ls = clean_map_data(list_)
    try:
      if not ls or len(ls) != 6:
        raise BaseException.add_note("clean_map_data() returned NULL or is mismatched in size, size = %s" % ls.size())
      self.id_       = ls[0]
      self.title_    = ls[1] 
      self.map_      = ls[2]
      self.date_     = ls[3]
      self.views_    = ls[4]
      self.players_  = ls[5]

    except Exception as e:
      print("ERROR: __init__(self,list_) -> LogFile INSTANCE FAILED TO CREATE FROM: [%s], ERROR MSG: \"%s\", LogFile INFO: <%s>" % (ls, e, self))
      self = None

  #convert date from UTC to a normal time, accurate within 1sec
  def convert_date(self):
    if not (self.date_):
      return None
    else:
      dt = datetime.datetime.fromtimestamp(int(self.date_), datetime.UTC)
      return dt
      
  def id(self):
    return self.id_
    
  def title(self):
    return self.title_

  def map(self):
    return self.map_

  def date(self):
    return self.convert_date()

  def views(self):
    return self.views_

  def players(self):
    return self.players_

  def int_id(self):
    return int(self.id_)

  def date_UTC(self):
    return self.date_

  def date_UTC_int(self):
    return int(self.date_)

  def as_list(self):
    return [self.id_, self.title_, self.map_, self.date_, self.views_, self.players_]
  
  def __str__(self):
    return (
      """LOGFILE:
      \tID = {%s}
      \tTITLE   = %s
      \tMAP     = %s 
      \tDATE    = %s
      \tVIEWS   = %s
      \tPLAYERS = %s
      """ % (self.id_, self.title_, self.map_, self.date_, self.views_, self.players_)
    )

#simple test for class
# ls = ['"id": 42069', '"title": THIS IS A TEST!!! LOLOLOL!', '"map": testmap_newb', '"date": 1773848276', '"views": -40', '"players": 8']

# test = LogFile(ls)
# print(test)
# print(test.id())
# print(test.title())
# print(test.map())
# print(test.date())
# print(test.views())
# print(test.players())

#expects a list with certain criterion matching player stats
def clean_player_data(ls):
  UID_re = re.compile('\"\[U\:[0-9]\:[0-9]{9}\]\"')
  STAT_re = re.compile('\"[a-z]{1,}\": ')
  STAT_value_re = re.compile('[0-9]{1,}')
  

class Player:
  def __init__(self, ls):
    ls = clean_player_data(ls)
    try:
      if not ls:
        raise BaseException.add_note("clean_player_data() returned NULL")
      
    except Exception as e:
      print("ERROR: __init__(self,list_) -> Player INSTANCE FAILED TO CREATE FROM: [%s], ERROR MSG: \"%s\", Player INFO: <%s>" % (ls, e, self))
      self = None
  
