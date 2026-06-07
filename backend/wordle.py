import random

class Wordle:


    #constructor

     def __init__ (self, word_list):
          self.word_list = word_list
          self.game_word: str = None
          print("waiting for game word")
          self.set_gameWord()

     def get_word_list(self):
          return self.word_list
    
    #the hidden word

     def  set_gameWord(self):
          self.random_num = random.randint(0, len(self.word_list) -1 )
          self.game_word = self.word_list[self.random_num]
          print(self.game_word)

     def get_gameWord(self):
           return self.game_word
    

    

     def check_guess(self, guess):
          result = []
          guess = guess.lower()
          ans = self.game_word.lower()


          for i in range(5):
               if guess[i] == ans[i]:
                    result.append("green")
               elif guess[i] in ans:
                    result.append("yellow")
               else:
                    result.append ("grey")
          return result
          
        

     def reset_gameWord(self):
          self.set_gameWord()

     def is_valid_word(self, current_guess):
          return current_guess.lower() in self.word_list

def main():
     guesses = [None] * 6


     with open("backend/wordle_words.txt", "r") as file:
          content = file.read()
    
     word_list = content.splitlines()
     
     game = Wordle(word_list) #create obj and calls init

     print(game.get_gameWord())
     





if __name__ == "__main__":
    main()
