# Makes the wordPatterns.py File
# https://www.nostarch.com/crackingcodes (BSD Licensed)

# Creates wordPatterns.py based on the words in our dictionary
# text file, dictionary.txt. (Download this file from
# https://invpy.com/dictionary.txt)

import pprint
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def getWordPattern(word):
    # Returns a string of the pattern form of the given word.
    # e.g. '0.1.2.3.4.1.2.3.5.6' for 'DUSTBUSTER'
    word = word.upper()
    nextNum = 0
    letterNums = {}
    wordPattern = []

    for letter in word:
        if letter not in letterNums:
            letterNums[letter] = str(nextNum)
            nextNum += 1
        wordPattern.append(letterNums[letter])
    return '.'.join(wordPattern)


def main():
    allPatterns = {}

    dictionary_path = BASE_DIR / "dictionary.txt"
    with dictionary_path.open(encoding="utf-8") as fo:
        wordList = fo.read().split('\n')

    for word in wordList:
        # Get the pattern for each string in wordList:
        pattern = getWordPattern(word)

        if pattern not in allPatterns:
            allPatterns[pattern] = [word]
        else:
            allPatterns[pattern].append(word)

    # This is code that writes code. The wordPatterns.py file contains
    # one very, very large assignment statement:
    output_path = BASE_DIR / "wordPatterns.py"
    with output_path.open('w', encoding="utf-8") as fo:
        fo.write('allPatterns = ')
        fo.write(pprint.pformat(allPatterns))


if __name__ == '__main__':
    main()
