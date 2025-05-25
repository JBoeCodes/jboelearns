# decide if a customer can ride the cyclone based on their height and how many credits they have

height = input("How tall are you in cm?")
credits = input("How many credits do you have?")

if int(height) >= 137 and int(credits) >= 10:
  print("Enjoy the ride!")
elif int(height) < 137 and int(credits) >= 10:
  print("You are not tall enough to ride.")
elif int(height) >= 137 and int(credits) < 10:
  print("You don't have enough credits.")
else:
  print("You aren't tall enough and don't have enough credits")