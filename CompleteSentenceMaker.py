def JoinLines(lines:list[str]) ->list:
    joinedLines:list = []
    buffer:str = ""
    i=0

    while i < len(lines):
        if lines[i].endswith("."):
            joinedLines.append(lines[i])
            i+=1
        else:
            nextlineIndex = i+1
            buffer = lines[i]
            while nextlineIndex < len(lines) and not lines[nextlineIndex].endswith("."):
                buffer += " " + lines[nextlineIndex] + " "
                nextlineIndex+=1
            
            buffer+=lines[nextlineIndex]
            joinedLines.append(buffer)
            i = nextlineIndex + 1
            buffer = ""
    return joinedLines