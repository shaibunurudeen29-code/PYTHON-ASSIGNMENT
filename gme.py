import random
def guessing_game():
    num_to_guess=random.randint(1,20)
    attempt=0
    print('welcome to a guessing game!')
    print('guess a num from between 1 to 20')
    while True:
        try:
            guess=int(input('enter a num: '))
            attempt+=1
            if  guess < num_to_guess:
                print('the num guess is too low')
            elif guess > num_to_guess:
                print('the num guess is too high')
            else:
                print(f'congratulation you have guess from the the {attempt} attempt')
                break
        except ValueError:
            print('please enter a valid num.')    
guessing_game()              
