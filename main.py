#  <one line to give the program's name and a brief idea of what it does.>
#     Copyright (C) <year>  <name of author>

#     This program is free software: you can redistribute it and/or modify
#     it under the terms of the GNU General Public License as published by
#     the Free Software Foundation, either version 3 of the License, or
#     (at your option) any later version.

#     This program is distributed in the hope that it will be useful,
#     but WITHOUT ANY WARRANTY; without even the implied warranty of
#     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#     GNU General Public License for more details.

#     You should have received a copy of the GNU General Public License
#     along with this program.  If not, see <https://gnu.ac.cn/licenses/>.


import math
import ptype
import time
import os

# to do : Add Var
#Var can use replace srting in doDB.shell and doDB.loop s' start part


import logging
try:
    os.mkdir("log")
except FileExistsError:
    pass
_format=logging.Formatter("[%(asctime)s][%(levelname)s]%(filename)s{%(lineno)d}(%(funcName)s):%(message)s")
logger=logging.getLogger("PyDB")
logger.setLevel(logging.DEBUG)
ch=logging.StreamHandler()
fh=logging.FileHandler(filename="log/"+str(time.strftime("%Y-%m-%d_%H_%M_%S", time.localtime()))+".log",mode="w+")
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
                 mode=shell,
                 filename='input.scal'
                 ):
        self.mode=mode
        self.number=0
        self.calComplete=['+','>','*','/','^','<','(',')','[',']','#']  #> is -
        self.var={}     #{name:value}
        self.cpuCount=0
        self.errorCount=0
        self.codelist=[]
        self.filename='input.scal'
        self.rest=False
        return None

        
    def isNumber(self,data,maxl=1):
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
            if self.isNumber(keyword[i]) or keyword[i]=='.' or keyword[i]=='-':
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
            INT[i-1]=str(INT[i-1])
            try:
                INT[i+1]=str(INT[i+1])
            except IndexError:
                self.errorCount=self.errorCount+1
            logger.debug(len(INT)-1)
            logger.debug(i)
            if INT[i]=='^':
                if INT[i-1][0]!='#':
                    a1=float(INT[i-1])
                else:
                    a1=float(self.var[INT[i-1][1:len(INT[i-1])-1]])
                if INT[i+1][0]!='#':
                    a2=float(INT[i+1])
                else:
                    a2=float(self.var[INT[i+1][1:len(INT[i-1])-1]])
                o1=a1**a2
                INT[i]=o1
                INT.pop(i-1)
                INT.pop(i)
            elif INT[i]=='<':
                if INT[i-1][0]!='#':
                    a1=float(INT[i-1])
                else:
                    a1=float(self.var[INT[i-1][1:len(INT[i-1])-1]])
                if INT[i+1][0]!='#':
                    a2=float(INT[i+1])
                else:
                    a2=float(self.var[INT[i+1][1:len(INT[i-1])-1]])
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
            INT[i-1]=str(INT[i-1])
            try:
                INT[i+1]=str(INT[i+1])
            except IndexError:
                self.errorCount=self.errorCount+1
            if INT[i]=='*':
                logger.debug(i)
                if INT[i-1][0]!='#':
                    a1=float(INT[i-1])
                else:
                    a1=float(self.var[INT[i-1][1:len(INT[i-1])-1]])
                if INT[i+1][0]!='#':
                    a2=float(INT[i+1])
                else:
                    a2=float(self.var[INT[i+1][1:len(INT[i-1])-1]])
                o1=a1*a2
                logger.debug(INT)
                INT[i]=o1
                logger.debug(INT)
                INT.pop(i-1)
                logger.debug(INT)
                INT.pop(i)
                logger.debug(INT)
            elif INT[i]=='/':
                if INT[i-1][0]!='#':
                    a1=float(INT[i-1])
                else:
                    a1=float(self.var[INT[i-1][1:len(INT[i-1])-1]])
                if INT[i+1][0]!='#':
                    a2=float(INT[i+1])
                else:
                    a2=float(self.var[INT[i+1][1:len(INT[i-1])-1]])
                o1=a1/a2
                INT[i]=o1
                INT.pop(i-1)
                INT.pop(i)
            i=i+1
        i=0
        while True:
            logger.debug(i)
            logger.debug(len(INT)-1)
            logger.debug(INT)
            if E!=True:
                for i in range(3):
                    try:
                        INT[i-1]=str(INT[i-1])
                        try:
                            INT[i+1]=str(INT[i+1])
                        except IndexError:
                            self.errorCount=self.errorCount+1
                        if INT[i]=='+':
                            if INT[i-1][0]!='#':
                                a1=float(INT[i-1])
                            else:
                                a1=float(self.var[INT[i-1][1:len(INT[i-1])-1]])
                            if INT[i+1][0]!='#':
                                a2=float(INT[i+1])
                            else:
                                a2=float(self.var[INT[i-1][1:len(INT[i-1])-1]])
                            o1=a1+a2
                            INT[i]=o1
                            INT.pop(i-1)
                            INT.pop(i)
                        elif INT[i]=='>':
                            if INT[i-1][0]!='#':
                                a1=float(INT[i-1])
                            else:
                                a1=float(self.var[INT[i-1][1:len(INT[i-1])-1]])
                            if INT[i+1][0]!='#':
                                a2=float(INT[i+1])
                            else:
                                a2=float(self.var[INT[i-1][1:len(INT[i-1])-1]])
                            o1=a1-a2
                            logger.debug(INT)
                            INT[i]=o1
                            INT.pop(i-1)
                            INT.pop(i)
                        if INT[0]=='(' and INT[2]==')':
                            return [INT[1]]
                        elif INT[0]=='[' and INT[2]==']':
                            return [INT[1]]
                    except ValueError:
                        return INT
            else:
                for i in range(3):
                    INT[i-1]=str(INT[i-1])
                    try:
                        INT[i+1]=str(INT[i+1])
                    except IndexError:
                        self.errorCount=self.errorCount+1
                    if INT[i]=='+':
                        a1=float(INT[i-1])
                        a2=float(INT[i+1])
                        o1=a1+a2
                        INT[i]=o1
                        INT.pop(i-1)
                        INT.pop(i)
                    elif INT[i]=='>':
                        a1=float(INT[i-1])
                        a2=float(INT[i+1])
                        o1=a1-a2
                        logger.debug(INT)
                        INT[i]=o1
                        INT.pop(i-1)
                        INT.pop(i)
                    elif INT[i]=='*':
                        logger.debug(i)
                        if INT[i-1][0]!='#':
                            a1=float(INT[i-1])
                        else:
                            a1=float(self.var[INT[i-1][1:len(INT[i-1])-1]])
                        if INT[i+1][0]!='#':
                            a2=float(INT[i+1])
                        else:
                            a2=float(self.var[INT[i+1][1:len(INT[i-1])-1]])
                        o1=a1*a2
                        logger.debug(INT)
                        INT[i]=o1
                        logger.debug(INT)
                        INT.pop(i-1)
                        logger.debug(INT)
                        INT.pop(i)
                        logger.debug(INT)
                    elif INT[i]=='/':
                        if INT[i-1][0]!='#':
                            a1=float(INT[i-1])
                        else:
                            a1=float(self.var[INT[i-1][1:len(INT[i-1])-1]])
                        if INT[i+1][0]!='#':
                            a2=float(INT[i+1])
                        else:
                            a2=float(self.var[INT[i+1][1:len(INT[i-1])-1]])
                        o1=a1/a2
                        INT[i]=o1
                        INT.pop(i-1)
                        INT.pop(i)
                    elif INT[i]=='^':
                        if INT[i-1][0]!='#':
                            a1=float(INT[i-1])
                        else:
                            a1=float(self.var[INT[i-1][1:len(INT[i-1])-1]])
                        if INT[i+1][0]!='#':
                            a2=float(INT[i+1])
                        else:
                            a2=float(self.var[INT[i+1][1:len(INT[i-1])-1]])
                        o1=a1**a2
                        INT[i]=o1
                        INT.pop(i-1)
                        INT.pop(i)
                    elif INT[i]=='<':
                        if INT[i-1][0]!='#':
                            a1=float(INT[i-1])
                        else:
                            a1=float(self.var[INT[i-1][1:len(INT[i-1])-1]])
                        if INT[i+1][0]!='#':
                            a2=float(INT[i+1])
                        else:
                            a2=float(self.var[INT[i+1][1:len(INT[i-1])-1]])
                        o1=a2**(1/a1)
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
    def stringF(self,string:str,keyword:str):
        ptr=[]
        for i in range(len(string)-1):
            if string[i]==keyword:
                ptr.append(i)
        o=[]
        o.append(string[:ptr[0]])
        o.append(string[ptr[0]+1:])
        logger.debug(o)
        return o
    def symbolComplete(self,inp:str):
        if inp[:4]=='$var':
            g=self.stringF(inp[5:],'=')
            logger.debug(g)
            self.var[g[0]]=g[1]
        elif inp[:4]=='$out':
            logger.info(self.var[inp[5:]])
        elif inp[:4]=='$mov':
            g=self.stringF(inp[5:],'=')
            o=self.conut(g[1])[0]
            self.var[g[0]]=o
        elif inp[:4]=='$ext':
            try:
                e=int(inp[5:])
                logger.info("Exit code : "+str(e))
            except ValueError:
                logger.warning("Unknow exit code: "+inp[5:])
                e=-1
            exit(e)
        elif inp[:4]=='$lop':
            try:
                self.cpuCount=int(inp[5:])
            except ValueError as e:
                logger.critical("SyntaxError")
                logger.error(e)
        elif inp[:4]=='$lpv':
            try:
                self.cpuCount=int(self.var[inp[5:]])
            except ValueError as e:
                logger.critical("ValueError: Var is not number")
                logger.error(e)
        elif inp[:4]=='$toc':
            self.filename=inp[5:]
            self.rest=True
            lget_code=open(self.filename,'r+').readlines()
            self.get_code=[]
            for i in range(len(lget_code)-1):
                #"str".s
                self.get_code.append(lget_code[i].strip())
            logger.debug(self.get_code)
    def shell(self,inps:str):
        if inps=='exit':
            logger.info("Will stop,goodbye")
            exit(0)
        elif inps=="help":
            logger.info('exit             -    exit this (P.S. exit code = 0)')
            logger.info('help             -    show this surface')
            logger.info('$moe <var> <mat> -    count <mat> -> <var>')
            logger.info('$var <var>       -    make <var>')
            logger.info('$out <var>       -    print <var> to screen')
            logger.info('$lpv <var>       -    change cpu count -> <var> (P.S it is like goto)')
            logger.info('$lop <number>    -    change cpu count -> <number> (P.S it is like goto)')
            logger.info('$toc <filename>  -    use code mode run <filename>(will save runing var to end)')
            logger.info('$ext <number>    -    set exit code = <number> and exit')
            logger.info('#############Symbol##############')
            logger.info('+     ->(math) +')
            logger.info('>     ->(math) -')
            logger.info('*     ->(math) X')
            logger.info('/     ->(math) /')
            logger.info('^     ->(math) bow')
            logger.info('<     ->(math) sqrt')
            return "help"
        v=""
        n=0
        ec=0
        tmpbl=[]
        tmpel=[]
        tmpv=0
        logger.debug(len(inps))
        for i in range(len(inps)):
            logger.debug(inps[i])
            logger.debug(tmpv)
            if inps[i]=='#' and tmpv==0:
                logger.debug("SHELL.REPLACE->BEGIN")
                tmpbl.append(i)
                tmpv=1
            elif inps[i]=='#' and tmpv!=0:
                logger.debug("SHELL.REPLACE->END")
                tmpel.append(i)
                tmpv=0
        inp=inps
        logger.debug(len(tmpbl))
        logger.debug("SHELL.REPLACE->REPLACE")
        logger.debug(tmpbl)
        logger.debug(tmpel)
        if len(tmpbl)==1 and False:
            logger.debug('SHELL.REPLACE>REPLACE->1')
            v1=self.var[inps[tmpbl[0]+1:tmpel[0]]]
            logger.debug('SHELL.REPLACE>REPLACE->2')
            inp=replaceString(inp,v1,tmpbl[0],tmpel[0]+1)
        for i in range(len(tmpbl)):
            logger.debug(i)
            logger.debug(inps)
            logger.debug(tmpbl[i])
            logger.debug(tmpel[i])
            v1=self.var[inps[tmpbl[i]+1:tmpel[i]]]
            logger.debug('SHELL.REPLACE>REPLACE->1')
            inp=replaceString(inp,v1,tmpbl[i],tmpel[i]+1)
            logger.debug('SHELL.REPLACE>REPLACE->2')
        if inp[0]!='$':
            shark=0
            for i in range(len(inp)):
                s=0
                if True:
                        try:
                            if inp[i]!='.' and inp[i]!='-':
                                int(inp[i])
                                n=n+1
                            v=v+" "
                        except ValueError:
                            logger.debug(i)
                            for j in range(len(self.calComplete)):
                                logger.debug(j)
                                logger.debug(self.calComplete)
                                logger.debug(inp[i])
                                logger.debug(self.calComplete[j])
                                if inp[i]==self.calComplete[j] or inp[i]=='-':
                                    s=s+1
                                if inp[i]=='#' and shark==0:
                                    s=s+1
                                    shark=1
                                elif inp[i]=='#' and shark==1:
                                    s=s+1
                                    shark=0
                                elif shark==1:
                                    s=s+1
                                    shark
                            if s==0:
                                ec=ec+1
                                v=v+"^"
                            else:
                                v=v+" "
            if n!=len(inp)-1 and ec>0:
                logger.error("[At error as "+inp+"]")
                logger.error("[            "+v+"]")
                o="ERROR"
                self.errorCount=self.errorCount+1
            else:
                o=self.conut(inp)[0]
        else:
            self.symbolComplete(inp)
            o="COMMAND"
        self.codelist.append(inp)
        return o
    def loop(self,Debugmode=False):
        if self.mode==code:
            self.get_code=[]
            lget_code=open(self.filename,"r+").readlines()
            for i in range(len(lget_code)-1):
                self.get_code.append(lget_code[i].lstrip())
            logger.debug(self.get_code)
        if Debugmode:
            ch.setLevel(logging.DEBUG)
        else:
            ch.setLevel(logging.INFO)
        while True:
            logger.debug("Mode : "+str(self.mode))
            logger.debug("CPU Count: "+str(self.cpuCount))
            logger.debug("Error Count: "+str(self.errorCount))
            try:
                if self.rest:
                        self.cpuCount=0
                        self.mode=code
                        self.rest=False
                if self.mode==shell:
                    try:
                        logger.info("Work out:"+str(self.shell(input("Count:>"))))
                    except ValueError as e:
                        logger.debug(e)
                        logger.error("ValueError: Input syntax has problem")
                        self.errorCount=self.errorCount+1
                    except IndexError as e:
                        logger.debug(e)
                        logger.error("ValueError: Input syntax has problem")
                        self.errorCount=self.errorCount+1
                elif self.mode==code:      #to do
                    if self.cpuCount<len(self.get_code):
                        logger.info("Work out:"+str(self.shell(self.get_code[self.cpuCount])))
                    else:
                        self.mode=shell
                elif self.mode==complete:
                    pass
                self.cpuCount=self.cpuCount+1
            except KeyboardInterrupt:
                logger.info("Will stop,goodbye")
                exit()
            logger.debug(self.cpuCount)
def main(obj,DebugMode=False,VerDebug=False):
    if VerDebug and DebugMode:
        obj.loop(DebugMode)
    else:
        try:
            obj.loop(DebugMode)
        except Exception as e:
            logger.critical(e)
        return main(obj)

ca=cal()

main(ca,DebugMode=False,VerDebug=False)
