#  ScienceCalV4 - A simple scientific calculator with variable support and code execution mode.
#     Copyright (C) 2026  7676686(wangcang2025@outlook.com)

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
import os
import wlog
import pydb

# to do : Add Var
#Var can use replace srting in doDB.shell and doDB.loop s' start part


logger=wlog.logger   # load WLOG
logging=wlog.logging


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
        self.filename=filename
        self.rest=False
        self.dataobj=pydb.doDB()
        self.dataobj.CrateDataBase("CalHistory")
        return None


    def isNumber(self,data,maxl=1):
        try:
            float(str(data))
            return True
        except (TypeError, ValueError):
            return False

    def _get_value(self, token):
        if isinstance(token, str) and token.startswith('#') and token.endswith('#'):
            name = token[1:-1]
            if name not in self.var:
                raise ValueError("Undefined variable: " + name)
            return float(self.var[name])
        return float(token)

    def StringMake(self,inputM):
        tokens=[]
        i=0
        while i < len(inputM):
            ch=inputM[i]
            if ch.isspace():
                i += 1
                continue
            if ch in ('+','>','*','/','^','<','(',')','[',']'):
                tokens.append(ch)
                i += 1
                continue
            if ch == '-':
                j=i+1
                if j < len(inputM) and (inputM[j].isdigit() or inputM[j]=='.'):
                    num='-'
                    while j < len(inputM) and (inputM[j].isdigit() or inputM[j]=='.'):
                        num += inputM[j]
                        j += 1
                    tokens.append(num)
                    i = j
                    continue
                if j < len(inputM) and inputM[j] in '([':
                    tokens.extend(['-1', '*', inputM[j]])
                    i = j+1
                    continue
                raise ValueError(f"Invalid token '-' in expression: {inputM}")
            if ch.isdigit() or ch == '.':
                j=i
                num=''
                dot_count=0
                while j < len(inputM) and (inputM[j].isdigit() or inputM[j]=='.'):
                    if inputM[j]=='.':
                        dot_count += 1
                        if dot_count > 1:
                            raise ValueError("Invalid numeric literal: " + inputM[i:j+1])
                    num += inputM[j]
                    j += 1
                tokens.append(num)
                i = j
                continue
            if ch == '#':
                j=i+1
                while j < len(inputM) and inputM[j] != '#':
                    j += 1
                if j >= len(inputM):
                    raise ValueError("Unterminated variable reference")
                tokens.append(inputM[i:j+1])
                i = j+1
                continue
            raise ValueError("Unknown symbol '"+ch+"'")
        logger.debug(tokens)
        return tokens
    def contList(self,INT:list,E=False):
        if not isinstance(INT, list):
            raise ValueError("Expected token list")
        if len(INT) == 0:
            raise ValueError("Empty expression")
        for token in INT:
            if token in self.calComplete:
                continue
            if isinstance(token, str) and token.startswith('#') and token.endswith('#'):
                continue
            if not self.isNumber(token):
                logger.critical("SymbolError: Unknown symbol '" + str(token) + "'")
                raise ValueError("Unknown symbol")
        def apply_operator(tokens, op):
            i = 0
            while i < len(tokens):
                if tokens[i] == op:
                    left = self._get_value(tokens[i-1])
                    right = self._get_value(tokens[i+1])
                    if op == '+':
                        result = left + right
                    elif op == '>':
                        result = left - right
                    elif op == '*':
                        result = left * right
                    elif op == '/':
                        result = left / right
                    elif op == '^':
                        result = left ** right
                    elif op == '<':
                        result = right ** (1 / left)
                    tokens[i-1:i+2] = [str(result)]
                    i = max(i-1, 0)
                    continue
                i += 1
        for op in ('^', '<'):
            apply_operator(INT, op)
        for op in ('*', '/'):
            apply_operator(INT, op)
        for op in ('+', '>'):
            apply_operator(INT, op)
        if len(INT) == 1:
            return [self._get_value(INT[0])]
        return INT
    def conut(self,inputM):
        if inputM is None:
            raise ValueError("Empty expression")
        inp = inputM
        def replace_innermost(expr, open_sym, close_sym):
            last_open = None
            for index, ch in enumerate(expr):
                if ch == open_sym:
                    last_open = index
                elif ch == close_sym and last_open is not None:
                    inner = expr[last_open+1:index]
                    tokens = self.StringMake(inner)
                    r = self.contList(tokens, True)
                    if len(r) != 1:
                        raise ValueError("Unable to evaluate inner expression")
                    return replaceString(expr, str(r[0]), last_open, index+1)
            return None
        while True:
            updated = replace_innermost(inp, '(', ')')
            if updated is None:
                break
            inp = updated
        if '(' in inp or ')' in inp:
            raise ValueError("Mismatched parentheses")
        while True:
            updated = replace_innermost(inp, '[', ']')
            if updated is None:
                break
            inp = updated
        if '[' in inp or ']' in inp:
            raise ValueError("Mismatched brackets")
        wo = self.StringMake(inp)
        logger.debug(wo)
        o1 = self.contList(wo, True)
        while len(o1) > 1:
            o1 = self.contList(o1, True)
        return o1
    def stringF(self,string:str,keyword:str):
        parts = string.split(keyword, 1)
        if len(parts) != 2:
            raise ValueError("Expected '" + keyword + "' in string")
        result = [parts[0].strip(), parts[1].strip()]
        logger.debug(result)
        return result
    def symbolComplete(self,inp:str):
        if inp.startswith('$var'):
            g=self.stringF(inp[4:].lstrip(),'=')
            logger.debug(g)
            self.var[g[0]]=g[1]
        elif inp.startswith('$out'):
            key = inp[4:].strip()
            logger.info(self.var.get(key, ''))
        elif inp.startswith('$mov'):
            g=self.stringF(inp[4:].lstrip(),'=')
            o=self.conut(g[1])[0]
            self.var[g[0]]=o
        elif inp.startswith('$ext'):
            try:
                e=int(inp[4:].strip())
                logger.info("Exit code : "+str(e))
            except ValueError:
                logger.warning("Unknown exit code: "+inp[4:].strip())
                e=-1
            exit(e)
        elif inp.startswith('$lop'):
            try:
                self.cpuCount=int(inp[4:].strip())
            except ValueError as e:
                logger.critical("SyntaxError")
                logger.error(e)
        elif inp.startswith('$lpv'):
            name = inp[4:].strip()
            try:
                self.cpuCount=int(self.var[name])
            except (ValueError, KeyError) as e:
                logger.critical("ValueError: Var is not number")
                logger.error(e)
        elif inp.startswith('$toc'):
            self.filename=inp[4:].strip()
            self.rest=True
            lget_code=open(self.filename,'r+').readlines()
            self.get_code=[]
            for i in range(len(lget_code)-1):
                #"str".s
                self.get_code.append(lget_code[i].strip())
            logger.debug(self.get_code)
    def shell(self,inps:str):
        self.dataobj.ChangeIndex("CalHistory",str(len(os.listdir(self.dataobj.getPath()+"CalHistory"))),inps)
        if inps is None:
            raise ValueError("No input provided")
        inps = inps.strip()
        if inps == 'exit':
            logger.info("Will stop,goodbye")
            exit(0)
        elif inps == "help":
            logger.info('exit             -    exit this (P.S. exit code = 0)')
            logger.info('help             -    show this surface')
            logger.info('$moe <var> <mat> -    count <mat> -> <var>')
            logger.info('$var <var>       -    make <var>')
            logger.info('$out <var>       -    print <var> to screen')
            logger.info('$lpv <var>       -    change cpu count -> <var> (P.S it is like goto)')
            logger.info('$lop <number>    -    change cpu count -> <number> (P.S it is like goto)')
            logger.info('$toc <filename>  -    use code mode run <filename>(will save running var to end)')
            logger.info('$ext <number>    -    set exit code = <number> and exit')
            logger.info('#############Symbol##############')
            logger.info('+     ->(math) +')
            logger.info('>     ->(math) -')
            logger.info('*     ->(math) X')
            logger.info('/     ->(math) /')
            logger.info('^     ->(math) bow')
            logger.info('<     ->(math) sqrt')
            return "help"
        if inps.startswith('$'):
            self.symbolComplete(inps)
            self.codelist.append(inps)
            return "COMMAND"
        inp = inps
        while True:
            start = inp.find('#')
            if start == -1:
                break
            end = inp.find('#', start + 1)
            if end == -1:
                raise ValueError("Unterminated variable reference")
            name = inp[start+1:end]
            if name not in self.var:
                raise ValueError("Undefined variable: " + name)
            v1 = str(self.var[name])
            inp = replaceString(inp, v1, start, end + 1)
        try:
            result = self.conut(inp)[0]
        except Exception as e:
            logger.error("Expression error: " + str(e))
            self.errorCount += 1
            self.codelist.append(inp)
            return "ERROR"
        self.codelist.append(inp)
        return result
    def loop(self,Debugmode=False):
        logger.info(self.mode)
        if self.mode==code:
            self.get_code=[]
            lget_code=open(self.filename,"r+").readlines()
            for i in range(len(lget_code)-1):
                self.get_code.append(lget_code[i].lstrip())
            logger.debug(self.get_code)
        if Debugmode:
            wlog.ch.setLevel(logging.DEBUG)
        else:
            wlog.ch.setLevel(logging.INFO)
        if self.mode=='Action':
            #+3\n10>4\n2^3\n3<27\nexit\n
            logger.info("Work out:"+str(self.shell("1+3")))
            logger.info("Work out:"+str(self.shell("10>4")))
            logger.info("Work out:"+str(self.shell("2^3")))
            logger.info("Work out:"+str(self.shell("3<27")))
            logger.info("Work out:"+str(self.shell("3*27")))
            logger.info("Work out:"+str(self.shell("3*27>6/12+1+-9")))
            logger.info("Work out:"+str(self.shell("exit")))
            return 0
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
    while True:
        if VerDebug and DebugMode:
            obj.loop(DebugMode)
            return 0
        else:
            try:
                obj.loop(DebugMode)
            except Exception as e:
                logger.critical(e)
                continue


import sys
if len(sys.argv)>=2 and sys.argv[1]=="action":
    ca=cal(mode="Action")
else:
    ca=cal()
main(ca,DebugMode=False,VerDebug=False)
