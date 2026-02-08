#########################
#                       #
#                       #
#                       #
#########################


import math
import ptype
import logging
import time
import os

try:
    os.mkdir("log")
except FileExistsError:
    pass
_format=logging.Formatter("[%(asctime)s][%(levelname)s]%(filename)s{%(lineno)d}(%(funcName)s):%(message)s")
logger=logging.getLogger("PyDB")
logger.setLevel(logging.DEBUG)
ch=logging.StreamHandler()
fh=logging.FileHandler(filename="log/"+str(time.strftime("%Y-%m-%d[%H:%M:%S]", time.localtime()))+".log",mode="w+")
ch.setLevel(logging.DEBUG)
fh.setLevel(logging.DEBUG)
ch.setFormatter(_format)
fh.setFormatter(_format)
logger.addHandler(ch)
logger.addHandler(fh)


def replaceString(string:str,replace:str,start:int,end:int):
    kpb=string[:start]
    kpe=string[end:]
    logger.debug(kpb)
    logger.debug(replace)
    logger.debug(kpe)
    return kpb+replace+kpe
shell="shell"
code="code"
complete="complete"
class cal:
    def __init__(self,
                 mode=shell
                 ):
        self.mode=mode
        self.number=0
        self.calComplete=['+','-','*','/','^','<']
        return None
    def isNumber(self,data,maxl=1):
        if len(data)>=maxl and maxl!=-1:
                #raise AttributeError("Max len is 1")
                pass
        if type(data)==ptype.String:
            try:
                if data=="0":
                    return True
                elif int(data)!=0:
                    return True
                else:
                    return False
            except ValueError:
                return False
        if type(data)==ptype.Int:
            return True

    def StringMake(self,inputM):
        AP=False
        INT={}
        INTC=-1
        keyword=[]
        for i in range(len(inputM)):
            keyword.append(inputM[i])
        for i in range(len(keyword)):
            if self.isNumber(keyword[i]) or keyword[i]=='.':
                logger.debug(str(INT))
                logger.debug(str(INTC))
                if AP==False:
                    AP=True
                    INT[INTC+1]=keyword[i]
                    INTC=INTC+1
                else:
                    INT[INTC]=INT[INTC]+keyword[i]
                    logger.debug(keyword)
            else:
                AP=False
                INT[INTC+1]=keyword[i]
                INTC=INTC+1
        tmpi=[]                 # change INT(dict) to INT(list)
        for i in range(len(INT)):
            tmpi.append(INT[i])
        INT=tmpi
        logger.debug(INT)
        return INT
    def contList(self,INT:list,E=False):
        for i in range(len(INT)):
            s=0
            if len(INT[i])==1:
                try:
                    int(INT[i])
                    float(INT[i])
                except ValueError:
                    for j in range(len(self.calComplete)):
                        if INT[i]==self.calComplete[j]:
                            s=s+1
                    if s==0:
                        logger.critical("SymbolError: Unkonw symbol '"+str(INT[i])+"'")
                        raise ValueError
        i=0
        while True:
            if i>len(INT)-1:
                break
            logger.debug(len(INT)-1)
            logger.debug(i)
            if INT[i]=='^':
                a1=float(INT[i-1])
                a2=float(INT[i+1])
                o1=a1**a2
                INT[i]=o1
                INT.pop(i-1)
                INT.pop(i)
            elif INT[i]=='<':
                a1=float(INT[i-1])
                a2=float(INT[i+1])
                o1=a2**(1/a1)
                INT[i]=o1
                INT.pop(i-1)
                INT.pop(i)
            i=i+1
        i=0
        while True:
            logger.debug(INT)
            if i>len(INT)-1:
                break
            if INT[i]=='*':
                logger.debug(i)
                a1=float(INT[i-1])
                a2=float(INT[i+1])
                o1=a1*a2
                logger.debug(INT)
                INT[i]=o1
                logger.debug(INT)
                INT.pop(i-1)
                logger.debug(INT)
                INT.pop(i)
                logger.debug(INT)
            elif INT[i]=='/':
                a1=float(INT[i-1])
                a2=float(INT[i+1])
                o1=a1/a2
                INT[i]=o1
                INT.pop(i-1)
                INT.pop(i+2)
            i=i+1
        i=0
        while True:
            logger.debug(i)
            logger.debug(len(INT)-1)
            logger.debug(INT)
            if E!=True:
                for i in range(3):
                    try:
                        if INT[i]=='+':
                            a1=float(INT[i-1])
                            a2=float(INT[i+1])
                            o1=a1+a2
                            INT[i]=o1
                            INT.pop(i-1)
                            INT.pop(i)
                        elif INT[i]=='-':
                            a1=float(INT[i-1])
                            a2=float(INT[i+1])
                            o1=a1-a2
                            logger.debug(INT)
                            INT[i]=o1
                            INT.pop(i-1)
                            INT.pop(i)
                        if INT[0]=='(' and INT[2]==')':
                            return INT
                        elif INT[0]=='[' and INT[2]==']':
                            return INT
                    except ValueError:
                        return INT
            else:
                for i in range(3):
                    if INT[i]=='+':
                        a1=float(INT[i-1])
                        a2=float(INT[i+1])
                        o1=a1+a2
                        INT[i]=o1
                        INT.pop(i-1)
                        INT.pop(i)
                    elif INT[i]=='-':
                        a1=float(INT[i-1])
                        a2=float(INT[i+1])
                        o1=a1-a2
                        logger.debug(INT)
                        INT[i]=o1
                        INT.pop(i-1)
                        INT.pop(i)
                    if len(INT)==1:
                        return INT
                logger.debug(INT)
        logger.debug("Work out")
        logger.debug(INT)
        return INT
    def conut(self,inputM):
        keyword=[]
        AP=False
        INT={}
        INTC=-1
        NUMP={}
        STRP={}
        for i in range(len(inputM)):
            keyword.append(inputM[i])
        for i in range(len(keyword)):
            if self.isNumber(keyword[i]) or keyword[i]=='.':
                logger.debug(str(INT))
                logger.debug(str(INTC))
                if AP==False:
                    AP=True
                    INT[INTC+1]=keyword[i]
                    INTC=INTC+1
                else:
                    INT[INTC]=INT[INTC]+keyword[i]
            else:
                AP=False
                INT[INTC+1]=keyword[i]
                STRP[INTC+1]=keyword[i]
                INTC=INTC+1
        tmpi=[]                 # change INT(dict) to INT(list)
        for i in range(len(INT)):
            tmpi.append(INT[i])
        INT=tmpi
        #count
        tmpl=[]     #(
        tmpr=[]     #)
        logger.debug(INT)
        sINT=""
        for i in range(len(INT)):
            sINT=sINT+INT[i]
        for i in range(len(sINT)):
            logger.debug(sINT[i])
            if sINT[i]=='(':
                logger.debug("Add (")
                tmpl.append(i)
            elif sINT[i]==')':
                logger.debug("Add )")
                tmpr.append(i)
        logger.debug("FUCK0")
        logger.debug(tmpl)
        logger.debug(tmpr)
        inp=inputM
        logger.debug(inp)
        for i in range(len(tmpl)):
            kl=inp[tmpl[i]:tmpr[i]+1]
            logger.debug(kl)
            outt=self.StringMake(kl)
            logger.debug(outt)
            r=self.contList(outt)
            sr=""
            for j in range(len(r)):
                sr=sr+str(r[j])
                logger.debug(r[j])
                logger.debug(sr)
            inp=replaceString(inp,sr,int(tmpl[i]),int(tmpr[i])+1)
            logger.debug(inp)
        tmpl=[]     #[
        tmpr=[]     #]
        for i in range(len(sINT)):
            if sINT[i]=='[':
                tmpl.append(i)
            elif sINT[i]==']':
                tmpr.append(i)
        for i in range(len(tmpl)):
            kl=inp[tmpl[i]:tmpr[i]+1]
            outt=self.StringMake(kl)
            r=self.contList(outt)
            logger.debug(r)
            sr=""
            for j in range(len(r)):
                if r[j]==')' or r[j]=='(' or r[j]=='[' or r[j]==']':
                    pass
                else:
                    sr=sr+str(r[j])
                logger.debug(r[j])
                logger.debug(sr)
            inp=replaceString(inp,sr,int(tmpl[i]),int(tmpr[i])+1)
            logger.debug(inp)
        wo=self.StringMake(inp)
        logger.debug(wo)
        o1=self.contList(wo,True)
        while True:
            if len(o1)>1:
                o1=self.contList(o1,True)
            else:
                return o1
    def shell(self,tipWord="Count:"):
        inp=input(tipWord)
        if inp=='exit':
            logger.info("Will stop,goodbye")
            exit(0)
        elif inp=="help":
            logger.info('exit - exit this')
            logger.info('help - show this surface')
            return "help"
        v=""
        n=0
        for i in range(len(inp)):
            s=0
            if len(inp[i])==1:
                    try:
                        if inp[i]!='.':
                            int(inp[i])
                            n=n+1
                    except ValueError:
                        for j in range(len(self.calComplete)):
                            if inp[i]==self.calComplete[j]:
                                s=s+1
                        if s==0:
                            logger.error("SymbolError: Unkonw symbol '"+str(inp[i])+"'")
                            v=v+"^"
                        else:
                            v=v+" "
        if n!=len(inp)-1:
            logger.error("At error as "+inp)
            logger.error("            "+v)
        o=self.conut(inp)[0]
        return o
    def loop(self,Debugmode=False):
        if Debugmode:
            ch.setLevel(logging.DEBUG)
        else:
            ch.setLevel(logging.INFO)
        while True:
            try:
                if self.mode==shell:
                    try:
                        logger.info("Work out:"+str(self.shell()))
                    except ValueError:
                        logger.error("ValueError: Input syntax has problem")
                    except IndexError:
                        logger.error("ValueError: Input syntax has problem")
                elif self.mode==self.code:      #to do
                    pass
                elif self.mode==self.complete:
                    pass
                self.number=self.number+1
            except KeyboardInterrupt:
                logger.info("Will stop,goodbye")
                exit()

ca=cal()
ca.loop()
