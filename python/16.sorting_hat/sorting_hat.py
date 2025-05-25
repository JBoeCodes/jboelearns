# Write code below 💖

# Introduction
print("Please write answer 1-4 for the following questions:")

# Question Pool
q1 = int(input('''
Q1) Do you like Dawn or Dusk?
    1) Dawn
    2) Dusk
    
    Answer: '''))

q2 = int(input('''
Q2) When I'm dead, I want people to remember me as:
    1) The Good
    2) The Great
    3) The Wise
    4) The Bold
    
    Answer: '''))

q3 = int(input('''
Q3) Which kind of instrument most pleases your ear?
    1) The violin
    2) The trumpet
    3) The piano
    4) The drum
    
    Answer: '''))

# Hogwarts Houses
Gryffindor = 0
Ravenclaw = 0
Hufflepuff = 0
Slytherin = 0

# Q1 Point Allocation
if q1 == 1:
  Gryffindor += 1
  Ravenclaw += 1
elif q1 == 2:
  Hufflepuff += 1
  Slytherin += 1
else:
  print("Invalid Answer, please enter 1 or 2")

# q2 Point Allocation
if q2 == 1:
  Hufflepuff += 2
elif q2 == 2:
  Slytherin += 2
elif q2 == 3:
  Ravenclaw += 2
elif q2 == 4:
  Gryffindor += 2
else:
  print("Invalid Answer, please enter 1-4")

# q3 Point Allocation
if q3 == 1:
  Slytherin += 4
elif q3 == 2:
  Hufflepuff += 4
elif q3 == 3:
  Ravenclaw += 4
elif q3 == 4:
  Gryffindor += 4
else:
  print("Invalid Answer, please enter 1-4")

print('''
Your Hogwarts House Totals:''')
print("Gryffindor: " + str(Gryffindor))
print("Ravenclaw: " + str(Ravenclaw))
print("Hufflepuff: " + str(Hufflepuff))
print("Slytherin: " + str(Slytherin))