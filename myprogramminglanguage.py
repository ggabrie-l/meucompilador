class Emitter(): # a helper class for appending strings together.
    # code is the string containing the C code that is emitted
    def __init__(self, fullPath):
        self.fullPath = fullPath
        self.header = ""
        self.code = ""

    def emit(self, code):
        self.code += code

    def emitLine(self, code):
        self.code += code + '\n'

    def headerLine(self, code): # header contains things that 
        # we will prepend to the code later on
        # prepend -> add something to the beginning of something else
        self.header += code + '\n'

    def writeFile(self):
        with open(self.fullPath, 'w') as outputFile: # -> this auto-generates a file in the current folder
            outputFile.write(self.header + self.code)



class Token():
    def __init__(self, tokenType, value=''):
        self.tokenType = tokenType
        self.value = value

class parser():
    def __init__(self, lexer):
        self.lexer = lexer
        self.emitter = emitter

        self.curToken = lexer.getToken() # tokenType and tokenValue
        self.declarations = set()

    def nextToken(self):
        self.curToken = self.lexer.getToken()

    def program(self):  # will run the program in a loop
        self.emitter.headerLine("#include <stdio.h>")
        self.emitter.headerLine("int main(void){")

        #while self.checkToken(TokenType.NEWLINE):
        #    self.nextToken()

        while self.curToken.tokenType != "EOF":
            self.statement()
            self.nextToken()

        self.emitter.emitLine("return 0;")
        self.emitter.emitLine("}")



    def statement(self):
        stated = False
        print(self.curToken.tokenType)
        match(self.curToken.tokenType):
            case "PRINT":
                self.nextToken()
                if self.curToken.tokenType == "STRING":
                    emitter.emit(f'printf("{self.curToken.value}")')
                else: 
                # expect an expression. if no expression, raise error
                    self.expression()
                stated = True
            case "IF": 
                # print("IF") CHANGE ALL THE PRINTS TO ACTUAL C CODE
                self.nextToken()
                self.emitter.emit("if(")   
                self.comparison()
                

                # IF instructions body
                if self.curToken.tokenType == "DO":
                    self.nl()
                    self.emitter.emitLine("){")
                else:
                    self.lexer.warn(f"Expected a DO at {self.lexer.curPos} got {self.lexer.curChar}")
                
                while self.curToken.tokenType != "STOP" and self.curToken.tokenType != "EOF":
                    self.statement() # it would be the function of statement to handle this loop error
                    # print(self.curToken.tokenType) DO
                self.emitter.emit(";}")
                stated = True

            case "VAR":
                print("VAR ", self.curToken.value)
                stated = True
            case "MAKE":
                print("MAKE")
                self.nextToken()
                if self.curToken.tokenType == "VAR":
                    print(f"VAR [{self.curToken.value}]")
                    if self.curToken.value not in self.declarations:
                        self.declarations.add(self.curToken.value)
                    self.nextToken()
                else:
                    self.lexer.warn(f"Expected a VAR after MAKE {self.lexer.curPos}")

                if self.curToken.tokenType == "EQUAL":
                    print("EQUAL")
                else:
                    self.lexer.warn(f"Expected an EQUAL sign")
                    return  
            case "NUM":
                self.emitter.emit(self.curToken.value)

                self.nextToken()
                print("after num text token ", self.curToken.tokenType, self.curToken.value)
                self.expression()
                self.nextToken()
                stated = True
                
        if stated != True:
            self.curToken = Token("EOF")
        else: self.nl()
        
    def comparison(self): # IF ( expression ) [comparator] ( expression )
        self.expression()
        self.nextToken()
        if self.curToken.tokenType == "COMPARISON":
            print(self.curToken.value)
            self.emitter.emit(f" {self.curToken.value} ")
            self.nextToken()
            self.expression()
            self.nextToken()
        else:
            print(f"{self.curToken.tokenType} is not a comparator")


    # EXPRESSION -> TERM ( + ) TERM -> UNARY ( * ) UNARY -> PRIMARY PRIMARY -> NUMBER NUMBER 
    def expression(self):
        #print("EXPRESSION")

        self.term()

        while self.curToken == "+" or self.curToken == "-":
            self.nextToken()
            self.term()

    def term(self):
        #print("TERM")

        self.unary()
        while self.curToken == "*":
            self.nextToken()
            self.unary()

    def unary(self):
        #print("UNARY")

        # optional unary +/-
        while self.curToken.tokenType == "+" or self.curToken.tokenType == "-":
            self,emitter.emit("+")
            self.nextToken()
        self.primary()

    def primary(self):
        # last one
        if self.curToken.tokenType == "NUM":
            print(f"PRIMARY NUM [{self.curToken.value}]")
            self.emitter.emit(f"{self.curToken.value}")
        elif self.curToken.tokenType == "VAR":
            if self.curToken.value in self.declarations:
                print(f"VAR [{self.curToken.value}]")
                self.emitter.emit(f"{self.curToken.value}")
        else:
            self.lexer.warn(f"Expected expression, got {self.curToken.tokenType} {self.lexer.curPos}")

    def nl(self):
        #if self.curToken.tokenType != "NEWLINE" or self.lexer.curChar != "\n": return "maybe you forget a newline"

        while self.lexer.curChar == "\n" or self.curToken.tokenType == "NEWLINE":
            self.nextToken()

class lexer():
    def __init__(self, source):
        self.source = source

        self.curPos = 0
        self.curChar = self.source[self.curPos]
        
        # list for tokens

    def warn(self, msg):
        print("WARN :", msg)

    def next(self):
        self.curPos += 1
        if self.curPos > len(self.source) - 1:
            self.curChar = "EOF"
        else:
            self.curChar = self.source[self.curPos]

    def peek(self):
        if self.curPos + 1 > len(self.source) - 1:
            return "EOF"
        else:
            return self.source[self.curPos + 1]
        
    def getToken(self):
        self.skipWhitespace()
        token = None

        if self.isAtEnd():
            print("EOF")
            token = Token("EOF")
        elif self.curChar.isalpha():
            start = self.curPos

            while self.peek().isalpha() and not self.peek() == "EOF" and not self.curChar == "EOF":
                self.next()

            end = self.curPos + 1
            tokenName = self.source[start:end]

            if tokenName == "PRINT":
                if self.peek() == "(":
                    self.next()
                    #self.next() # Now you can get the string or whatever it is that's inside the print statement.
                    # the curChar is now another token, caution | starts after this block ends
                token = Token("PRINT")
            elif tokenName == "MAKE":
                token = Token("MAKE")
            elif tokenName == "IF":
                token = Token("IF")
            elif tokenName == "DO":
                token = Token("DO")
            elif tokenName == "STOP":
                token = Token("STOP")
            else:
                token = Token("VAR", tokenName)
        
        elif self.curChar.isnumeric():
            start = self.curPos
            while self.curChar.isnumeric() and not self.curChar == "EOF":
                self.next()

            end = self.curPos 
            self.curPos -= 1
            NumValue = self.source[start:end]
            token = Token("NUM", NumValue)

        if token == None:
            match self.curChar:
                case "-":
                    token = Token("-")
                case "+":
                    token = Token("+")
                case '/': # cur char == /
                    if self.peek() == '/': # peek char == /
                        self.next()   # now at second /
                        while self.peek() != "/":
                            self.next()
                        self.next()
                        token = ('Comment')
                    else:
                        self.warn(f'Expected expression at line: {self.curPos}, -> {self.curChar}')
                        token = Token('')
                case "!":
                    if self.peek() == "=":
                        self.next()
                        token = Token('NEGATION')
                case "\n":
                    print("newline hate")
                    token = Token('NEWLINE')
                case "<":
                    token = Token('COMPARISON', '<')
                case ">":
                    token = Token('COMPARISON', '>')
                case '\"': # QUO
                    self.next()
                    start = self.curPos

                    while self.curChar.isalpha() and self.curChar != "EOF":
                        self.next()

                    end = self.curPos
                    tokenString = self.source[start:end]
                    token = Token('STRING', tokenString)
                    if self.peek() == '"': self.next()
                    if self.peek() == ")": self.next()
                case '=':
                    token = Token('EQUAL')
                #...
            
            if token == None:
                self.warn(f"No valid token in {self.curPos}, char {self.curChar}")
                token =  Token("WARN")
                print("no token")

        self.next()

        
        return token


    def addToken(self, token):
        pass

    def isAtEnd(self):
        return self.curPos >= len(self.source)
    
    def match(self, expected_char):
        if self.isAtEnd(): return False
        if self.curChar != expected_char: return False

        self.next()
        return True
        #self.next() ? should we?

    def skipWhitespace(self):
        while self.curChar == " ":
            self.next()

if __name__ == "__main__":
    # We need "" for strings, mandatory because idents exist :,)
    #Lexer = lexer("PRINT(ASKASKASK)")


    Lexer = lexer('IF 1 > 2 DO\n 1 + 2 STOP ')
    print("SOURCE :",Lexer.source)
    emitter = Emitter("out.c")
    Parser = parser(Lexer)

    Parser.program()
    emitter.writeFile()
