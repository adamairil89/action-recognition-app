with open("Word_Structure\\verbs.txt", "r") as file: verbs = file.read().splitlines()
with open("Word_Structure\q_words.txt", "r") as file: q_words = file.read().splitlines()
with open("Word_Structure\\nouns.txt", "r") as file: nouns = file.read().splitlines() 
with open("Word_Structure\comms.txt", "r") as file: comms = file.read().splitlines()

sentence = ["how","go","hospital"]

def check(sentence, preVar, postVar):
    checkFlag = False
    length = len(sentence) - 1
    if preVar in sentence and sentence.index(preVar) < length and sentence[sentence.index(preVar) + 1] == postVar:
        checkFlag = True
        return checkFlag

def standard_sentence(sentence):
    length = len(sentence) - 1
    
    for comm in comms: 
        if comm in sentence:
            if comm == "hello":
                return(f"hello")
            elif comm == "thank you":
                return(f"thank you so much")
            elif comm == "pardon":
                return(f"pardon ?")

    for q_word in q_words:
        for verb in verbs:
            for noun in nouns:
                for comm in comms:
                    if check(sentence, q_word, noun):
                        if q_word in ["where","what"]:
                            return(f"{q_word} is the {noun}")
                            break
                    elif check(sentence, q_word, comm):
                        if comm == "there":
                            return(f"{q_word} is the that ?")
                            break
                        elif comm == "here":
                            return(f"{q_word} is the this ?")
                            break
                    elif check(sentence, q_word, verb):
                        if check(sentence, verb, noun):
                            if q_word == "how":
                                if verb == "go":
                                    return(f"{q_word} to {verb} to the {noun}")
                                    break
                                elif verb == "use":
                                    return(f"{q_word} to {verb} the {noun}")
                                    break

    for noun in nouns:
        for comm in comms:
            if comm in ["there", "here"]:
                if check(sentence, noun, comm):
                    return(f"the {noun} is {comm}")
        
print(standard_sentence(sentence))
