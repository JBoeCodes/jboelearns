# Guess the number game
# The user has 3 tries to guess the number 6

guess = 0
tries = 0

while guess != 6 and tries <= 2:
  guess = int(input("Guess the number:  "))
  tries += 1
if guess != 6:
  print("You didn't get it.")
else:
  print("You got it!")