#  checks whether a pH level is basic, acidic, or neutral.
ph = int(input("Enter the pH level: "))
if ph == 7:
    print("The solution is neutral.")
elif ph < 7:
    print("The solution is acidic.")
elif ph > 7:
    print("The solution is basic.")
else:
    print("Invalid input. Please enter a valid pH level.")