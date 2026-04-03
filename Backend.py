


'''
For legal/contract documents  → 0.60  (be conservative)
For general text/articles     → 0.50  (balanced)
For code files                → 0.40  (more aggressive)
'''
THRESHOLD = 0.4

STOP_WORDS = {"this", "the", "is", "a", "an", "and", "or", "in", "on", "at", "to", "of", "it"}

def LCS(ogLine:list,newLine:list):

    ogLineLength:int = len(ogLine)
    newLineLength:int = len(newLine)

    dpMatrix = [[0] * (newLineLength + 1) for _ in range(ogLineLength + 1)]

    for i in range(1,ogLineLength+1):
        tempList = []
        for j in range(1,newLineLength+1):

            if ogLine[i-1] == newLine[j-1]:
                dpMatrix[i][j] = dpMatrix[i-1][j-1] + 1
            else:
                dpMatrix[i][j] = max(dpMatrix[i-1][j], dpMatrix[i][j-1])
    
    return dpMatrix

def TraceBack(dpMatrix, ogLine, newLine):
    i, j = len(ogLine), len(newLine)
    result = []

    while i > 0 or j > 0:
        if i > 0 and j > 0 and ogLine[i-1] == newLine[j-1]:
            result.append(["KEEP", ogLine[i-1]])
            i -= 1
            j -= 1
        elif j > 0 and (i == 0 or dpMatrix[i][j-1] >= dpMatrix[i-1][j]):
            result.append(["INSERT", newLine[j-1]])  # prioritize INSERT
            j -= 1
        else:
            result.append(["DELETE", ogLine[i-1]])
            i -= 1
    # print(result)
    return result[::-1]


def DetectChanges(result: list) -> list:
    finalResult = []
    i = 0

    while i < len(result):
        currentAction = result[i][0]
        currentLine = result[i][1]

        # skip already paired INSERTs
        if currentAction == "INSERT PAIR FOUND":
            i += 1
            continue

        if currentAction == "DELETE":
            # find the next unpaired INSERT
            nextActionIndex = i + 1
            while nextActionIndex < len(result) and result[nextActionIndex][0] != "INSERT":
                nextActionIndex += 1

            if nextActionIndex < len(result):
                # pair found
                similarityScore = SimilarityScore(currentLine.split(" "), result[nextActionIndex][1].split(" "))
                # print(f'SimilarityScore: {similarityScore} for "{currentLine}" and "{result[nextActionIndex][1]}"')

                if(similarityScore >= THRESHOLD):
                    result[nextActionIndex][0] = "INSERT PAIR FOUND"
                    nextLine = result[nextActionIndex][1]
                    finalResult.append(["CHANGE", currentLine, nextLine])
                else:
                    finalResult.append(["DELETE", currentLine, ""])
            else:
                # no INSERT found → pure DELETE
                finalResult.append(["DELETE", currentLine, ""])
            i += 1
        else:
            finalResult.append([currentAction, currentLine])###############
            i += 1

    # print(finalResult)
    return finalResult


def Word_LCS(changeList: list) -> list:
    # for item in finalResult:
    # if(item[0]=="CHANGE"):
        lineRes = TraceBack(LCS(changeList[1].split(" "),changeList[2].split(" ")),changeList[1].split(" "),changeList[2].split(" "))
        # for action, line in lineRes:
        #     print(f"{action}: {line}")
        return lineRes


def SimilarityScore(line1:list, line2:list) -> float:
    for i in range(max(len(line1), len(line2))):
        if i < len(line1) and line1[i] in STOP_WORDS:
            line1.pop(i)
        if i < len(line2) and line2[i] in STOP_WORDS:
            line2.pop(i)
    dpMatrix = LCS(line1, line2)
    lcsLength = dpMatrix[len(line1)][len(line2)]
    maxLength = max(len(line1), len(line2))
    return lcsLength / maxLength if maxLength > 0 else 1.0

def PrettifySolution(finalResult:list) -> None:
    for i in range(len(finalResult)):
        match(finalResult[i][0]):
            case "KEEP":
                print(f"{finalResult[i][1]}\n")
                
            case "INSERT":
                print(f"++ {finalResult[i][1]}\n")
                
            case "DELETE":
                print(f"-- {finalResult[i][1]}\n")
                
            case "CHANGE":
                print("Modified:")
                lineResult = Word_LCS(finalResult[i])
                ogStr:str = ''
                newStr:str = ''
                for operation in lineResult:
                    match(operation[0]):
                        case "KEEP":
                            ogStr += " " + operation[1]
                            newStr += " " + operation[1]
                            
                        case "DELETE":
                            ogStr += " [" + operation[1] +"]"
                            
                        case "INSERT":
                            newStr += " [" + operation[1] +"]"
                print(f"OG: {ogStr}\nNEW: {newStr}")
                            

                print("\n")
                

def CheckFiles(ogLines:list, newLines:list) -> None:
    #Input
    # ogText ="the cat sat on the mat\nthis line gets deleted\nsame line stays"
    # newText = "the dog sat on the mat\nthis line is new\nsame line stays\nhello world"
    ogText ="""The quick brown fox jumps over the lazy dog.
The weather today is quite pleasant and sunny.
Python is a versatile programming language.
The stock market showed significant gains today.
Scientists discovered a new species of bird.
This line will be completely removed.
Another line that will also be deleted.
The restaurant serves delicious Italian food.
Students must submit assignments before deadline.
Regular exercise is essential for good health."""

    newText = """The quick brown fox jumps over the lazy dog.
The weather today is extremely hot and humid.
Python is a versatile programming language.
The stock market showed significant losses today.
Scientists discovered a new species of frog.
The restaurant serves delicious Chinese food.
Students must submit assignments before extended deadline.
A brand new shopping mall opened in the city.
This is a completely new line added here.
Regular exercise is essential for good health."""



    # print("ogLine:", ogLines)
    # print("\n")
    # print("newLine:", newLines)

    dpMatrix = LCS(ogLines,newLines)
    result = TraceBack(dpMatrix,ogLines,newLines)


    finalRes = DetectChanges(result)
    print(f"==========================================\n\nFINAL SOLUTION:")

    PrettifySolution(finalRes)            



