# task1
sit = 23
print(type(sit))
see = 23.6
print(type(see))
who = 'shaibu'
print(type(who))
help = True
print(type(help))
# task2
float_num = 19.99
int_num = int(float_num)
print(int_num, "Type: ", type(int_num))
int_num = 50
str_num = str(int_num)
print(str_num, "Type: ", type(str_num))
str_num = 50
float_num = float(str_num)
print(float_num, "Type: ", type(float_num))
# task3
name = input('enter your first and last name? ')
print(f"Hello, {name}!")
# task4
# age = 20
# print("You are " + age + "Years Old!")  # Error Code
age = 20
print(f'you are {age} years old')  # Corrected Code
# (b) Reason: Strings and Integers can not be added in python.
# task5
letter = input('enter your favorite letter? ')
count = int(input("how many times should your favorite word be repeated? "))
print((letter + " ") * count)
