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

"""科学计算器主模块。

提供交互式 shell、脚本代码模式以及变量、表达式求值等功能。
"""

import os
import wlog
import pydb

# 模块级日志对象及其日志级别常量由 wlog 模块统一初始化。
logger=wlog.logger
logging=wlog.logging


def replaceString(string:str,replace:str,start:int,end:int):
    """替换字符串中指定区间的内容，并记录替换过程。

    Args:
        string: 待替换的原始字符串。
        replace: 插入到区间中的新文本。
        start: 左闭区间起始下标。
        end: 右开区间结束下标。

    Returns:
        保留区间外文本、替换区间内文本后的完整字符串。
    """
    left=string[:start]  # start 下标之前的原始文本
    right=string[end:]   # end 下标及其之后的原始文本
    logger.debug(left)
    logger.debug(replace)
    logger.debug(right)
    return left+replace+right


# 可用的主运行模式。
shell="shell"       # 交互式输入模式
code="code"         # 从文本脚本逐行执行模式
complete="complete" # 保留的完成态模式占位符
class cal:
    """科学计算器核心类。

    该类负责词法解析、运算优先级求值、变量保存、内置命令、交互循环、
    脚本加载以及计算历史写入。实例之间的数据互不共享。
    """

    def __init__(self,
                 mode="shell",
                 filename='input.scal'
                 ):
        """初始化计算器状态、数据库和运行参数。

        Args:
            mode: 初始运行模式，可为 shell、code 或 complete。
            filename: code 模式使用的脚本文件名。
        """
        self.mode=mode
        self.number=0                         # 预留的数值状态
        self.calComplete=['+','>','*','/','^','<','(',')','[',']','#']  # 允许的运算符与分组符号
        self.var={}                           # 用户变量，格式为 {变量名: 值}
        self.cpuCount=0                       # 当前脚本行或跳转位置
        self.errorCount=0                     # 本次运行累计表达式错误数
        self.codelist=[]                      # 已处理的输入或脚本内容
        self.filename=filename                # 当前脚本文件路径
        self.rest=False                       # 是否在下次循环切换到脚本模式
        self.dataobj=pydb.doDB()              # JSON 文件数据库对象
        self.dataobj.CrateDataBase("CalHistory")  # 确保计算历史数据库存在
        return None


    def isNumber(self,data):
        """判断指定值能否转换为浮点数。

        Args:
            data: 待检查的数字、字符串或任意对象。

        Returns:
            True 表示可转换为浮点数；False 表示转换失败。
        """
        try:
            float(str(data))
            return True
        except (TypeError, ValueError):
            return False

    def _get_value(self, token):
        """将数字标记或变量引用解析为浮点数。

        变量引用必须采用 ``#变量名#`` 格式。变量不存在时抛出
        ``ValueError``；普通标记则直接转换为浮点数。

        Args:
            token: 数字字符串或变量引用标记。

        Returns:
            对应的浮点数。

        Raises:
            ValueError: 变量未定义或标记不是有效数字。
        """
        if isinstance(token, str) and token.startswith('#') and token.endswith('#'):
            name = token[1:-1]
            if name not in self.var:
                raise ValueError("Undefined variable: " + name)
            return float(self.var[name])
        return float(token)

    def StringMake(self,inputM):
        """将表达式字符串拆分为词法标记。

        支持数字、负数、变量引用、圆括号、方括号以及自定义运算符。
        空白字符会被忽略。

        Args:
            inputM: 待解析的表达式。

        Returns:
            按输入顺序排列的标记列表。

        Raises:
            ValueError: 数字、负号、变量引用或符号格式无效。
        """
        tokens=[]
        i=0
        while i < len(inputM):
            ch=inputM[i]
            # 空白字符不参与表达式求值。
            if ch.isspace():
                i += 1
                continue
            # 单字符运算符与分组符号直接作为独立标记。
            if ch in ('+','>','*','/','^','<','(',')','[',']'):
                tokens.append(ch)
                i += 1
                continue
            # 负号可以作为负数，也可以表示括号前的乘 -1。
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
            # 连续数字可包含最多一个小数点。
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
            # 从开头到配对的 # 为变量引用标记。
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
    def contList(self,INT:list):
        """按照运算优先级计算标记列表。

        运算顺序为幂和方根、乘除、加减。每次只合并一个运算符，
        合并后会继续更新列表，直至剩下一个标记或无法继续识别。

        Args:
            INT: 已由词法解析器生成的标记列表。

        Returns:
            仅包含一个计算结果时返回结果列表；否则返回剩余标记。

        Raises:
            ValueError: 输入不是列表、为空、包含未知符号或缺少运算对象。
        """
        if not isinstance(INT, list):
            raise ValueError("Expected token list")
        if len(INT) == 0:
            raise ValueError("Empty expression")
        # 先校验所有标记，防止运算过程中出现未定义符号。
        for token in INT:
            if token in self.calComplete:
                continue
            if isinstance(token, str) and token.startswith('#') and token.endswith('#'):
                continue
            if not self.isNumber(token):
                logger.critical("SymbolError: Unknown symbol '" + str(token) + "'")
                raise ValueError("Unknown symbol")
        def apply_operator(tokens, op):
            """对指定运算符执行一次从左到右的合并。

            合并位置中的三个元素为左操作数、运算符和右操作数；
            合并成功后替换为一个字符串形式的计算结果。
            """
            i = 0
            while i < len(tokens):
                if tokens[i] == op:
                    left = self._get_value(tokens[i-1])
                    right = self._get_value(tokens[i+1])
                    if op == '^':
                        result = left ** right
                    elif op == '<':
                        result = right ** (1 /left )  # < 表示“右侧数的左侧分之一次方根”
                    elif op == '*':
                        result = left * right
                    elif op == '/':
                        result = left / right
                    elif op == '+':
                        result = left + right
                    elif op == '>':
                        result = left - right
                    tokens[i-1:i+2] = [str(result)]
                    i = max(i-1, 0)
                    continue
                i += 1
        # 按从高到低的优先级依次合并运算符。
        for op in ('^', '<'):
            apply_operator(INT, op)
        for op in ('*', '/'):
            apply_operator(INT, op)
        for op in ('>', '+'):   # 注意：这里的加减顺序是先减后加。如果用先加后减在使用uv run main.py action测试时会出现错误，如计算3*27>6/12+1+-9时，输出88.5
            #It is a fuck bug.
            apply_operator(INT, op)
        if len(INT) == 1:
            return [self._get_value(INT[0])]
        return INT
    def conut(self,inputM):
        """计算完整表达式，包括括号、方括号和变量引用。

        Args:
            inputM: 待计算的表达式字符串。

        Returns:
            包含最终浮点数的单元素列表。

        Raises:
            ValueError: 输入为空、括号不匹配或表达式无法化为单一结果。
        """
        if inputM is None:
            raise ValueError("Empty expression")
        inp = inputM
        def replace_innermost(expr, open_sym, close_sym):
            """查找并替换最内层的一对括号。

            最内层表达式先被词法解析并计算，再替换回原表达式。
            找不到成对括号时返回 None。
            """
            last_open = None
            for index, ch in enumerate(expr):
                if ch == open_sym:
                    last_open = index
                elif ch == close_sym and last_open is not None:
                    inner = expr[last_open+1:index]
                    tokens = self.StringMake(inner)
                    r = self.contList(tokens)
                    if len(r) != 1:
                        raise ValueError("Unable to evaluate inner expression")
                    return replaceString(expr, str(r[0]), last_open, index+1)
            return None
        # 优先计算圆括号中的所有最内层表达式。
        while True:
            updated = replace_innermost(inp, '(', ')')
            if updated is None:
                break
            inp = updated
        if '(' in inp or ')' in inp:
            raise ValueError("Mismatched parentheses")
        # 圆括号处理完毕后，重复处理方括号。
        while True:
            updated = replace_innermost(inp, '[', ']')
            if updated is None:
                break
            inp = updated
        if '[' in inp or ']' in inp:
            raise ValueError("Mismatched brackets")
        wo = self.StringMake(inp)
        logger.debug(wo)
        o1 = self.contList(wo)
        while len(o1) > 1:
            o1 = self.contList(o1,)
        return o1
    def stringF(self,string:str,keyword:str):
        """按关键字拆分命令参数。

        Args:
            string: 待拆分的参数字符串。
            keyword: 只使用第一次出现的分界关键字。

        Returns:
            [关键字左侧文本, 关键字右侧文本]，两侧均已去除首尾空白。

        Raises:
            ValueError: 字符串中不存在关键字或关键字出现次数不足一次。
        """
        parts = string.split(keyword, 1)
        if len(parts) != 2:
            raise ValueError("Expected '" + keyword + "' in string")
        result = [parts[0].strip(), parts[1].strip()]
        logger.debug(result)
        return result
    def symbol_complete(self,inp:str):
        """执行以 ``$`` 开头的内置命令。

        支持变量定义、变量输出、表达式赋值、退出、脚本计数器跳转、
        脚本文件切换等命令。未识别的命令不会写入变量或改变运行状态。

        Args:
            inp: 完整的内置命令字符串。
        """
        if inp.startswith('$var'):
            # $var name=value：保存原始值，不执行表达式求值。
            g=self.stringF(inp[4:].lstrip(),'=')
            logger.debug(g)
            self.var[g[0]]=g[1]
        elif inp.startswith('$out'):
            # $out name：读取变量；变量不存在时输出空字符串。
            key = inp[4:].strip()
            logger.info(self.var.get(key, ''))
        elif inp.startswith('$mov'):
            # $mov name=expression：先计算表达式，再保存浮点结果。
            g=self.stringF(inp[4:].lstrip(),'=')
            o=self.conut(g[1])[0]
            self.var[g[0]]=o
        elif inp.startswith('$ext'):
            # $ext code：将参数解析为整数退出码，并立即退出进程。
            try:
                e=int(inp[4:].strip())
                logger.info("Exit code : "+str(e))
            except ValueError:
                logger.warning("Unknown exit code: "+inp[4:].strip())
                e=-1
            exit(e)
        elif inp.startswith('$lop'):
            # $lop number：直接设置脚本程序计数器。
            try:
                self.cpuCount=int(inp[4:].strip())
            except ValueError as e:
                logger.critical("SyntaxError")
                logger.error(e)
        elif inp.startswith('$lpv'):
            # $lpv name：读取变量并将其作为脚本程序计数器。
            name = inp[4:].strip()
            try:
                self.cpuCount=int(self.var[name])
            except (ValueError, KeyError) as e:
                logger.critical("ValueError: Var is not number")
                logger.error(e)
        elif inp.startswith('$toc'):
            # $toc file：切换到指定脚本，并通知主循环重置模式与计数器。
            self.filename=inp[4:].strip()
            self.rest=True
            lget_code=open(self.filename,'r+').readlines()
            self.get_code=[]
            for i in range(len(lget_code)-1):
                # 逐行保留脚本内容，同时去除首尾空白。
                self.get_code.append(lget_code[i].strip())
            logger.debug(self.get_code)
    def shell(self,inps:str):
        """处理一条交互式输入或脚本指令。

        每条输入都会写入计算历史数据库。普通表达式先展开变量引用，
        再调用求值器；内置命令由 ``symbol_complete`` 处理。

        Args:
            inps: 用户输入或脚本中的一行文本。

        Returns:
            数值、``"help"``、``"COMMAND"`` 或 ``"ERROR"`` 状态值。

        Raises:
            ValueError: 输入为空或变量引用格式不完整。
        """
        # 使用历史数据库文件数量作为递增索引保存当前输入。
        self.dataobj.ChangeIndex("CalHistory",str(len(os.listdir(self.dataobj.getPath()+"CalHistory"))),inps)
        if inps is None:
            raise ValueError("No input provided")
        inps = inps.strip()
        if inps == 'exit':
            # exit 是 shell 中唯一直接执行系统退出的普通关键字。
            logger.info("Will stop,goodbye")
            exit(0)
        elif inps == "help":
            # help 展示当前实现支持的运算符与内置命令。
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
            # $ 开头的一行表示内置命令，不进入数学表达式解析器。
            self.symbol_complete(inps)
            self.codelist.append(inps)
            return "COMMAND"
        # 展开表达式中的所有 #变量名# 引用。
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
            # conut 返回列表，结果约定取其第一个元素。
            result = self.conut(inp)[0]
        except Exception as e:
            # 求值异常不会中断整个主循环，只记录错误并返回错误状态。
            logger.error("Expression error: " + str(e))
            self.errorCount += 1
            self.codelist.append(inp)
            return "ERROR"
        self.codelist.append(inp)
        return result
    def loop(self,Debugmode=False):
        """启动计算器主循环。

        shell 模式从标准输入读取表达式；code 模式按 cpuCount 逐行读取脚本；
        Action 模式运行预设的冒烟测试；complete 模式当前不执行任何操作。

        Args:
            Debugmode: 保留调试模式参数，供日志级别和调用方控制使用。
        """
        logger.info(self.mode)
        if self.mode==code:
            # code 模式启动时一次性读取脚本，并缓存到内存。
            self.get_code=[]
            lget_code=open(self.filename,"r+").readlines()
            for i in range(len(lget_code)-1):
                self.get_code.append(lget_code[i].lstrip())
            logger.debug(self.get_code)
        # 当前实现始终使用 DEBUG 输出级别；Debugmode 参数保留为兼容接口。
        wlog.ch.setLevel(logging.DEBUG)
        if self.mode=='Action':
            # Action 模式通过固定表达式验证核心运算和 exit 命令。
            logger.info("Work out:"+str(self.shell("1+3")))
            logger.info("Work out:"+str(self.shell("10>4")))
            logger.info("Work out:"+str(self.shell("2^3")))
            logger.info("Work out:"+str(self.shell("3<27")))
            logger.info("Work out:"+str(self.shell("3*27")))
            logger.info("Work out:"+str(self.shell("3*27>6/12+1+-9")))
            logger.info("Work out:"+str(self.shell("exit")))
        else:
            while True:
                # 每轮循环输出模式和计数器状态，便于调试脚本跳转。
                logger.debug("Mode : "+str(self.mode))
                logger.debug("CPU Count: "+str(self.cpuCount))
                logger.debug("Error Count: "+str(self.errorCount))
                try:
                    if self.rest:
                            # $toc 命令切换脚本后重置计数器并进入 code 模式。
                            self.cpuCount=0
                            self.mode=code
                            self.rest=False
                    if self.mode==shell:
                        try:
                            # 交互模式提示用户输入一条表达式或内置命令。
                            logger.info("Work out:"+str(self.shell(input("Count:>"))))
                        except ValueError as e:
                            logger.debug(e)
                            logger.error("ValueError: Input syntax has problem")
                            self.errorCount=self.errorCount+1
                        except IndexError as e:
                            logger.debug(e)
                            logger.error("ValueError: Input syntax has problem")
                            self.errorCount=self.errorCount+1
                    elif self.mode==code:
                        # 只执行当前计数器对应的脚本行，执行完再切回 shell。
                        if self.cpuCount<len(self.get_code):
                            logger.info("Work out:"+str(self.shell(self.get_code[self.cpuCount])))
                        else:
                            self.mode=shell
                    elif self.mode==complete:
                        # complete 为保留模式占位分支，暂时不执行操作。
                        pass
                    self.cpuCount=self.cpuCount+1
                except KeyboardInterrupt:
                    logger.info("Will stop,goodbye")
                    exit()
                logger.debug(self.cpuCount)
def main(obj,DebugMode=False,VerDebug=False):
    """运行计算器主入口。

    当同时启用 DebugMode 和 VerDebug 时，异常直接沿调用栈传递；
    否则捕获循环异常并输出严重日志，然后尝试重新启动循环。

    Args:
        obj: 已初始化的 ``cal`` 实例。
        DebugMode: 是否启用调试行为。
        VerDebug: 是否启用详细调试行为。

    Returns:
        正常从调试模式退出时返回 0。
    """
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
# 命令行参数 "action" 用于启动固定冒烟测试模式。
if len(sys.argv)>=2 and sys.argv[1]=="action":
    ca=cal(mode="Action")
else:
    ca=cal()
main(ca,DebugMode=True,VerDebug=True)
