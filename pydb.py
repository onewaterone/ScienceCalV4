####################
#                  #
#                  #
#                  #
####################

import os
import json
import time
import wlog
import socket
from http.server import SimpleHTTPRequestHandler
from http.server import CGIHTTPRequestHandler
from http.server import ThreadingHTTPServer
from functools import partial
import contextlib
import sys

logging=wlog.logging


logger=wlog.logger

# Init fsboot
def fsboot():
    logger.debug("Init fsboot...")
    try:
        os.mkdir(".local/"+wlog.config["project"]+"/database")
    except FileExistsError:
        pass

Action=False
if len(sys.argv)>=1:
    if sys.argv[1]=="action":
        Action=True
        logger.info("fsboot done")
        exit(0)

def getUser():
    if not Action:
        return os.getlogin()
    else:
        return "Action"



class doDB:
    def __init__(self,
                 DMS=-1,
                 AMC=-1,
                 ):
        #Const
        logger.debug("Init Database")
        fsboot()
        defaultDataBaseName=wlog.config["project"]
        CF=".config/"+wlog.config["project"]+"/"+wlog.config["project"]+".json"
        self.__CF__=CF
        #config file
        path=".local/"+wlog.config["project"]+"/database/"
        DefaultJSONConfig={
            "Global":{
                "ConstDataBase":{
                    "ODBC":AMC,
                    "DMS":DMS,
                    "DDBN":defaultDataBaseName,
                    "RPATH":path
                    },
                "Count":{
                    "DataBase":[defaultDataBaseName],
                    "DBC":1
                    }
                },
                "disableWarning":False
            }
        self.DNL={       #dataBaseNewIndexDefaultData
                "Var":0,
                "T":time.time(),
                "U":getUser()
                }
        self.commit_lock=False
        self.commitThingD={}    #Code & Arg
        self.commitThingA=[]    #SOrt
        self.RaiseError=[]
        self.uuidWorkOut={}
        try:
            open(self.__CF__,"r").close()
            self.JSONC=json.load(open(self.__CF__,"r"))
            self.__PATH__=self.JSONC['Global']['ConstDataBase']["RPATH"]
            self.__DDBN__=self.JSONC['Global']['ConstDataBase']["DDBN"]    #This is default database
            self.__DB_MAX_SIZE__=self.JSONC['Global']['ConstDataBase']["DMS"] #Set DataBase s' max count.-1 is not max
            self.__ADB_MAX_C=self.JSONC['Global']['ConstDataBase']["ODBC"]     #once DataBase s' max cont -1 is not max
            #Var
            self.__DBNL__=[self.__DDBN__]
            self.__EDBC__={self.__DDBN__:self.__ADB_MAX_C}

        except FileNotFoundError:
            try:
                os.mkdir(".config")
            except FileExistsError as e:
                self.RaiseError.append(str(e))
            try:
                os.mkdir(".config/"+wlog.config["project"])
            except FileExistsError:
                pass

            self.JSONC=DefaultJSONConfig
            logger.info("Not Found DataBase")
            logger.info("Make DataBase and Init...")
            self.__PATH__=path
            self.__DDBN__=wlog.config["project"]     #This is default database
            self.__DB_MAX_SIZE__=DMS #Set DataBase s' max count.-1 is not max
            self.__ADB_MAX_C=AMC     #once DataBase s' max cont -1 is not max
            self.__CF__=CF           #config file
            #Var
            self.DNL={       #dataBaseNewIndexDefaultData
                "Var":0,
                "T":str(time.strftime("%Y/%m/%d %H:%M:%S", time.gmtime())),
                "U":getUser()
                }
            self.__DBNL__=[self.__DDBN__]
            self.__EDBC__={self.__DDBN__:self.__ADB_MAX_C}
            self.RaiseError.append(FileNotFoundError)
            json.dump(DefaultJSONConfig,open(self.__CF__,"w+"))
        self.disableWarning=self.JSONC["disableWarning"]
        if self.disableWarning:
            logger.warning("Disable all warning")
        return None
    def initDNL(self):

        self.DNL={       #dataBaseNewIndexDefaultData
                "Var":0,
                "T":str(time.strftime("%Y/%m/%d %H:%M:%S", time.gmtime())),
                "U":getUser()
                }
        return 0
    def enableTask(self):
        self.commit_lock=True
        return 0

    def disableAutoCommit():    # If you know you do what,else don't get this function
        pass
    def updateDNL(self):
        return self.initDNL()

    def updateConfigFile(self):
        cf=open(self.__CF__,"w")
        json.dump(self.JSONC,cf)
        cf.close()
        return 0

    def getPath(self):
        return self.__PATH__

    def getDefaultDataBaseName(self):
        return self.__DDBN__

    def getDMS(self):
        return self.__DB_MAX_SIZE__

    def getAMC(self):#?,What the fuck? get AMC return CF?
        return self.__ADB_MAX_C
        #return self.__CF__

    def getCF(self):   #FIX ^
        return self.__CF__

    def CrateDataBase(self,Name):
        #init
        #add data to ram
        try:
            os.mkdir(".local/"+wlog.config["project"]+"/database")
        except FileExistsError:
            pass
        if self.commit_lock:    #to do
            lent=len(self.commitThingA) + 1
            self.commitThingD["CD"+str(lent)]={0:Name}
            self.commitThingA.append("CD"+str(lent))
        else:
            #tmpP=self.getPath()
            #tmpD=self.getDMS()
            try:
                os.mkdir(self.getPath()+"/"+Name)
                self.JSONC['Global']['Count']['DataBase'].append(Name)
                self.JSONC['Global']['Count']['DBC']=self.JSONC['Global']['Count']['DBC']+1
                self.updateConfigFile()
            except FileExistsError:
                if self.disableWarning!=True:
                    logger.warning("Areadly have '"+Name+"' DataBase")
        return 0

    def ChangeIndex(self,DBName,INname,msg=0):
        if self.commit_lock:
            lent=len(self.commitThingA) + 1
            self.commitThingD["CI"+str(lent)]={0:DBName,1:INname,2:msg}
            self.commitThingA.append("CI"+str(lent))
        else:
            try:
                with open(self.getPath()+"/"+DBName+"/"+INname,"w+") as f:
                    self.initDNL()
                    getDNL=self.DNL
                    getDNL["Var"]=msg
                    json.dump(getDNL,f)
                    f.close()
                    return 0
            except FileNotFoundError:
                logger.error("Not found index : "+INname)
                self.RaiseError.append(FileNotFoundError)
                return -1

    def AddIndex(self,DBName,INname):
        if self.commit_lock:
            lent=len(self.commitThingA) + 1
            self.commitThingD["CI"+str(lent)]={0:DBName,1:INname,2:0}
            self.commitThingA.append("CI"+str(lent))
        else:
            return self.ChangeIndex(DBName,INname,0)

    def ReadIndex(self,DBN,INN):
        if self.commit_lock:
            uuid=len(self.commitThingA) + 1
            self.commitThingD["RI"+str(uuid)]={0:DBN,1:INN}
            self.commitThingA.append("RI"+str(uuid))
            return uuid
        else:
            try:
                with open(self.getPath()+"/"+DBN+"/"+INN,"r") as f:
                    o=json.load(f)
                    f.close()
                return o
            except FileNotFoundError:
                logger.error("Not found index : "+INN)
                self.RaiseError.append(FileNotFoundError)
                self.initDNL()
                p=self.DNL
                p["Var"]="ERROR"
                return p

    def RemoveIndex(self,DBName,INname):
        if self.commit_lock:
            lent=len(self.commitThingA) + 1
            self.commitThingD["DI"+str(lent)]={0:DBName,1:INname}
            self.commitThingA.append("DI"+str(lent))
        else:
            logger.info("Remove index : [ "+DBName+":"+INname+' ] ')
            os.remove(self.getPath()+"/"+DBName+"/"+INname)
        return 0

    def RemoveDataBase(self,DBName):
        if self.commit_lock:
            lent=len(self.commitThingA) + 1
            self.commitThingD["RD"+str(lent)]={0:DBName}
            self.commitThingA.append("RD"+str(lent))
        else:
            if self.disableWarning!=True:
                logger.warning("Remove database : [ "+DBName+" ]")
            ls=os.listdir(self.getPath()+"/"+DBName)
            for i in range(len(ls)):
                logging.info("Remove : "+ls[i])
                os.remove(self.getPath()+"/"+DBName+"/"+ls[i])
            logger.info("Remove dir : "+self.getPath()+"/"+DBName)
            os.removedirs(self.getPath()+"/"+DBName)
            logger.info("Clear config data...")
            self.JSONC['Global']['Count']['DataBase'].remove(DBName)
            self.JSONC['Global']['Count']['DBC']=self.JSONC['Global']['Count']['DBC']-1
            self.updateDNL()
            try:
                os.mkdir(".local/"+wlog.config["project"]+"/database")
            except FileExistsError:
                return 0
        return 0
    def commit(self):
        self.commit_lock=False
        for i in range(len(self.commitThingA)):
            name=self.commitThingA[i]
            getVul=self.commitThingD[name]
            if name[0:2]=='RD':
                DBN=getVul[0]
                self.RemoveDataBase(DBN)
            elif name[0:2]=='DI':
                DBN=getVul[0]
                INN=getVul[1]
                self.RemoveIndex(DBN,INN)
            elif name[0:2]=='RI':
                logger.info(name[2:])
                uuid=int(name[2:])
                DBN=getVul[0]
                INN=getVul[1]
                self.uuidWorkOut[uuid]=self.ReadIndex(DBN,INN)
            elif name[0:2]=='CI':
                DBN=getVul[0]
                INN=getVul[1]
                msg=getVul[2]
                self.ChangeIndex(DBN,INN,msg)
            elif name[0:2]=='CD':
                DBN=getVul[0]
                self.CrateDataBase(DBN)
        logger.info("All commit are end")
        self.commit_lock=True


def exmple():
    db=doDB()
    db.enableTask()
    db.CrateDataBase("DB")
    db.AddIndex("DB","1")
    db.ChangeIndex("DB","1","124")
    uuid=db.ReadIndex("DB","1")
    #db.RemoveIndex("DB","1")
    #db.RemoveDataBase("DB")
    db.commit()
    gt=db.uuidWorkOut[uuid]
    logger.info("Get Data '1': "+gt["Var"])
    logger.info("Get Time '1': "+gt["T"])
    logger.info("Get User '1': "+gt["U"])



