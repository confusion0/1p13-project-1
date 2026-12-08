"""  
Title: Project 1 - Q-Arm and Order Processing System Software Interface
Course: 1P13-A
Team Members:
- Manav Shylesh (shyleshm)
- Arnav Ahuja (ahujaa20)
- John Kim (kim1167)
- Justin Wang (wang1522)
Purpose: To develop and integrate a software system in python that processes order based on scanned 
information from barcodes, and direct the Q-Arm to pick up and drop object to the loading bay and print
orders and customer summaries
"""
# Import Commands
import random
import bcrypt
import turtle
from time import sleep

# Turtle Setup
screen = turtle.Screen()
pen = turtle.Turtle()
pen.speed(0)
pen.hideturtle()
pen.penup()

# Global variables
USERS_FILE = "users.csv"
SYMBOLS = "!.@#$%^&*()_[]"

# Q-Arm Implementation
from Common.qarm_interface_wrapper import *
GRIPPER_IMPLEMENTATION = 1
arm = QArmInterface(GRIPPER_IMPLEMENTATION)
scan_barcode = BarcodeScanner.scan_barcode

## Functions
def sign_up():
    """This Function is to create a new account for the user. It will ask for a userid and password 
    and check if the userid is already taken. If it is, it will ask for a new userid. It will also 
    check if the password is valid and if it is not, it will ask for a new password. Once the userid 
    and password are valid, it will hash the password and save the userid and hashed password to the users.csv file.
    Parameters: None
    Returns: None
    Outputs: None"""
    # Name: Arnav Ahuja
    # MacID: ahujaa20
    
    # Creating a list to put all the old accounts and then the new one that will be added after the signup
    existing_userids = []

    try:
        file = open(USERS_FILE, "r") # Try catch to handle missing user file
        file.close()
    except FileNotFoundError:
        file = open(USERS_FILE, "x") # Creates a new file if it doesn't exist
        file.close()

    users_file = open(USERS_FILE, "r")

    for line in users_file:
        existing_userids.append(line.split(",")[0])
    users_file.close()

    userid = input("Input new userid: ")
    #Keep checking whether the userid is already taken or not
    while userid in existing_userids:
        print("Error: that userid is already taken.")
        userid = input("Input new userid: ")
    
    #Check for valid password
    valid = False
    while not valid:
        password = input("Input new password: ")
        has_upper = False
        has_lower = False
        has_digit = False
        has_symbol = False
        for character in password:
            if character.isupper():
                has_upper = True
            if character.islower():
                has_lower = True
            if character.isdigit():
                has_digit = True
            if character in SYMBOLS:
                has_symbol = True

        if len(password) >= 6 and has_upper and has_lower and has_digit and has_symbol:
            valid = True
        else:
            print("Error: password must be at least 6 characters and have an uppercase letter, a lowercase letter, a digit, and a symbol from " + SYMBOLS)

    #Hash is to protect the passwords of the people to ensure security; for example, if someone hacks into the file, it will just display a random set of words and numbers put together instead of the actual password
    hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    users_file = open(USERS_FILE, "a")
    users_file.write(userid + "," + hash + "\n")
    users_file.close()

    print("Success! Your account has been created.")


def authenticate():
    """This Function is to authenticate the user. It will ask for a userid and password and then 
    check if the userid and password match the ones in the users.csv file. If they do, it will return the userid. 
    If they don't, it will return None.
    Parameters: None
    Returns: userid
    Outputs: None"""
    # Name: Arnav Ahuja
    # MacID: ahujaa20

    #Do they already have an account? If yes, continue; if no, lead them to the sign_up function
    has_account = input("Do you have an account? (yes/no): ")
    if has_account != "yes":
        sign_up() 

    while True:
        userid = input("Enter your userid: ")
        password = input("Enter your password: ")
    #Opens the file and checks for their username and password and whether to see if its truly them
        users_file = open(USERS_FILE, "r")
        for line in users_file:
            parts = line.strip().split(",")
            if parts[0] == userid and bcrypt.checkpw(password.encode('utf-8'), parts[1].encode('utf-8')):
                users_file.close()
                print("Login successful!")
                return userid
        users_file.close()
        #Otherwise displays error message of wrong username or password
        print("Error: incorrect userid or password. Please try again.")


# def scan_barcode():
#     """This Function is to scan the barcode of the item. It will ask for the user to scan the barcode, and then it will return the barcode as a string.
#     Parameters: None  
#     Returns: barcode
#     Outputs: None"""
#     barcode_input = input("Please Scan the Desired Item/Items! ")
#     # item_list = barcode_input.strip().split()
#     # if ("and" in item_list):
#     #     item_list.remove("and")
#     return barcode_input


def lookup_products(products):
    """
    Converts products string into a 2D list with nameS and prices
    Parameters: products: str
    Outputs: Warning message when product not found
    Returns: 2D list of products
    """
    # Name: Justin Wang
    # MacID: wang1522

    products_list = []
    output = []

    try:
        with open("products.csv", "r") as file: #Open file
            for line in file:
                object = line.strip().split(",")
                if (len(object) != 2): #Handles if products.csv has more than 2 data sets in a line
                    print("INVALID FORMAT DETECTED in products.csv")
                    return []

                name = object[0]

                try:
                    price = float(object[1])
                except ValueError: #Handles if the 2nd data is not a number
                    print("INVALID Price Formatting in products.csv")
                    return []

                products_list.append([name, price]) #Appends to the list with the name and price of item
    except FileNotFoundError: #Handles if products.csv doesn't exist
        print("Unable to locate products.csv")
        return []

    scanned_input = products.strip().split() # Takes the string and splits into a list of items

    for product in scanned_input: # loop of all items in scanned_input
        found = False
        for item in products_list: # loop of all items in products_list(database)
            if product == item[0]:
                output.append(item) # Adds the list[product, price] into another 2D list
                found = True 
                break
        if not found: #Handles items not recognized by the database (labubu)
            print(f"Product {product} is not found!\n")
    return output


def pack_products(product_list):
    """
    Initiates the Q arm movements to grab the products in the orders and to drop it in the loading zone
    Parameters: products_list: 2D list
    Outputs: Q-Arm motor commands and Printed messages confirming each product packed
    Returns: None
    """
    # Name: Justin Wang
    # MacID: wang1522

    for item in product_list: # Loop in 2D list for each sub list
        name = item[0]
        
        #Q-arm movement indicator
        arm.set_led_colour([1,1,0]) #Yellow, to indicate it is ready to move

        #Q-arm commands using a helper function to pick up objects
        if name == "Sponge":
            grab_product(27, 58, -25, 25) # Sponge
        elif name == "Bottle":
            grab_product(20, 54, -24.5, 28) # Bottle
        elif name == "Rook":
            grab_product(14, 53, -20, 25) # Rook
        elif name == "D12":
            grab_product(8.5, 55, -18, 30) # D12
        elif name == "WitchHat":
            grab_product(-2.5, 55.5, -20, 12) # Witch Hat
        elif name == "Bowl":
            grab_product(-8, 56.5, -19, 40) # Bowl
        else:
            raise ValueError(f"Unknown product({name}) detected!!")
        
        #Status of Item
        print(f"Item: {name} is dropped in the basket.")
        
    arm.set_led_colour([0, 1, 0]) #Q-arm is done and will be at rest (Green)     


def grab_product(base_angle, shoulder_angle, elbow_angle, gripper_angle):
    """
    Helper function with coordinate system processing for pack_products function
    Parameters:
    - base_angle: int
    - shoulder_angle: int
    - elbow_angle: int
    - gripper_angle: int
    Outputs: None
    Returns: None
    """
    # Name: Justin Wang
    # MacID: wang1522
    
    #Origin
    arm.home()

    #Opening claw
    if (gripper_angle == 40): #Opening up for the bowl
        arm.rotate_gripper(gripper_angle*1.75)
    else:
        arm.rotate_gripper(gripper_angle)
    
    arm.set_led_colour([1, 0, 0]) # Indicating the arm is moving (Red) [red,green,blue]

    #Picking object up process
    arm.rotate_base(base_angle) # Base Motor Command
    arm.rotate_elbow(elbow_angle) # Elbow Motor Command
    arm.rotate_shoulder(shoulder_angle) # Shoulder Motor Command
    arm.rotate_gripper(-150) # Closing claw to MAX

    # Locking process
    if (gripper_angle == 40): # Locking bowl special case
        sleep(1)
        arm.rotate_gripper(-10)
    else:
        arm.rotate_gripper(-3.5)

    #Reset to home
    arm.rotate_shoulder(-shoulder_angle)
    arm.rotate_elbow(-elbow_angle)

    #Move to drop box process
    arm.rotate_base(-90 - base_angle)
    arm.rotate_elbow(30)
    arm.rotate_shoulder(10)
    arm.rotate_gripper(gripper_angle)

    #Resetting the claw to a standard point
    sleep(1)

    arm.rotate_gripper(-150)
    arm.set_led_colour([1, 0.3, 0]) #Indicating the arm is done and awaiting (Orange) [red,green,blue]
    return


def write_text(message, x, y, align="left", size=12, colour="black", bold=False):
    """
    Helper function for complete_order function to print messages
    Parameters:
    - message: str
    - x: int
    - y: int
    - align: str - (left, middle, right), default = 'left'
    - size: int, default = 12
    - colour: str (color options available online), deafult="black"
    - bold: bool, default=False
    Outputs: Text in turtle graphics
    Returns: None
    """
    # Name: Manav Shylesh
    # MacID: shyleshm
    
    pen.goto(x, y)
    pen.color(colour)
    if bold:
        style = "bold"
    else:
        style = "normal"
    pen.write(message, align=align, font=("Arial", size, style))


def draw_line(y, colour="black"):
    """
    Draws a line on the turtle screen at a specified y level and with a specified colour.
    Parameters:
    - y: int, the specified y-level
    - colour: str (color options available online), deafult="black"
    Outputs: Line in turtle graphics
    Returns: None
    """
    # Name: Manav Shylesh
    # MacID: shyleshm
    pen.goto(-250, y)
    pen.color(colour)
    pen.pendown()
    pen.goto(250, y)
    pen.penup()


def complete_order(userid, product_list):
    """
    Calculates the total cost with random discount and tax and prints a formal reciept in turtle graphics. 
    updates orders.csv with new items, total cost and userID. Counts previous orders of the user so far.
    Parameters:
    - userid: str
    - product_list: list[list], the name and price of each product ordered by the customer
    Outputs: Formal orders summar in turtle graphics
    Returns: None
    """
    TAX = 0.13

    discount = (random.randint(5,50))/100 #Random discount
    sub_total = 0
    product_quantity = len(product_list)

    # Calculate subtotal
    for item in product_list:
        sub_total += float(item[1])

    # Calculates total
    current_discount = sub_total * discount
    sub_total_discounted = sub_total - current_discount
    total_tax = TAX * sub_total_discounted
    total = sub_total_discounted + total_tax

    # Save new order
    file = open("orders.csv", "a")
    total_output = []
    for item in product_list:
        total_output.append(str(item[0]))
    total_output = ",".join(total_output) #Makes one string of item names
    file.write(f"{userid},{total:.2f},{total_output}\n") #Adds to orders.csv
    file.close()

    # Count previous orders for this customer
    order_count = 0
    file = open("orders.csv", "r")
    for line in file:
        line_list = line.strip().split(",")
        if line_list[0] == userid:
            order_count += 1
    file.close()

    # Turtle receipt setup
    screen = turtle.Screen()
    screen.title("Warehouse Order Receipt")
    screen.setup(width=1.0, height=1.0)
    screen.bgcolor("white")
    pen.clear()
    pen.penup()

    height = screen.window_height() #Screen height value
    top = height/2 - 50 #Starting point

    # Receipt heading
    draw_line(top+30, "black")
    write_text("WAREHOUSE", 0, top-15, "center", 25, "black", True)
    write_text("ORDER RECEIPT", 0, top-40, "center", 15, "black", True)
    draw_line(top-50, "black")
    write_text("Customer ID:", -250, top-85, "left", colour="black", bold=True)
    write_text(f"{userid}", -145, top-85, "left", colour="red", bold=True)
    write_text("Thank you for shopping with us!", 250, top-85,"right", colour="green", bold=True)
    draw_line(top-100)

    # Product heading
    write_text("PRODUCT", -250, top-135, size=14, bold=True)
    write_text("PRICE", 250, top-135, "right", 14, "black", True)
    draw_line(top-150)

    # Display products
    current_y = top-185
    for i in range(product_quantity):
        item_name = str(product_list[i][0])
        item_cost = float(product_list[i][1])
        write_text(f"{i+1}.)  {item_name}", -250, current_y, size=12)
        write_text(f"${item_cost:.2f}", 250, current_y, "right", 12)
        current_y -= 25

    # Receipt calculations
    current_y = current_y - (product_quantity)+15
    draw_line(current_y)

    current_y -= 30
    write_text("Subtotal:", -250, current_y, size=12)
    write_text(f"${sub_total:.2f}", 250, current_y, "right", 12)

    current_y -= 30
    write_text("Tax (13%):", -250, current_y, size=12)
    write_text(f"${total_tax:.2f}", 250, current_y,"right", 12)

    current_y -= 30
    write_text(f"Discount ({int(discount*100)}%):",-250, current_y, size=12)
    write_text(f"-${current_discount:.2f}", 250, current_y, "right", 12, "green")

    # TOTAL
    current_y -= 10
    draw_line(current_y)
    current_y -= 40
    write_text("TOTAL:", -250, current_y, size=14, bold=True)
    write_text(f"${total:.2f}", 250, current_y,"right", 14, "red", True)
    current_y -= 20
    draw_line(current_y)

    # Summary
    current_y -= 30
    write_text("Thank you for purchasing from us!", 0, current_y, "center", 14, "green", True)
    current_y -= 30
    write_text(f"You have placed {order_count} orders so far.", 0, current_y, "center", 12, bold=True)


def count_products(userid):
    """Helper function that counts how many of each product a user has ordered, using orders.csv.
    Parameters: userid:str
    Returns: count(integer list):the number of each product ordered, in the same order as the stock list
    Outputs: None"""
    #NAME:Juchan Kim
    #MacID:kim1167
    file=open("orders.csv") #Opens orders.csv
    stock=["Sponge","Bottle","Rook","D12","WitchHat","Bowl"] #Stock item list
    count=[0,0,0,0,0,0] #Counter list
    #The repeating list gets the file splits it into a list, which is then checked repeatedly against the products then gets added to the count
    for line in file:
        line_list=line.strip().split(",")
        if line_list[0]==userid:
            for i in range(2,len(line_list)):
                for k in range(len(stock)):
                    if stock[k]==line_list[i]:
                        count[k]+=1
    #returns the list of objects counted
    file.close()
    return count


def receipt_print(userid,count,total_order,total_spent):
    """Helper Function that prints out a winter themed receipt, giving information about the user, stating its userid, 
    amount of orders, amount spent and the amount of each object ordered across all orders
    Parameters: 
    - userid: str
    - count: 2D list
    - total_order: int
    - total_spent: float
    Outputs: Printed order history summary in turtle graphics
    Returns: None"""
    #NAME:Juchan Kim
    #MacID:kim1167
    pen.clear()
    pen.penup()
    screen = turtle.Screen()
    screen.setup(width=650, height=750)
    screen.title("Customer Order Receipt")
    t = turtle.Turtle()
    # Setting up Background Colour and Prepping for Writing
    screen.bgcolor(0,0,0.1)
    t.hideturtle()
    t.speed(0)
    t.penup()
    t.pencolor("light blue")
    # Title
    t.goto(0,350)
    t.write("-❄-✧-"*12,align="center",font=("Courier", 25))
    t.goto(0,305)
    t.write("CUSTOMER RECEIPT",align="center",font=("Courier",25))
    t.goto(0,285)
    t.write(f"✧-userid:{userid}-✧",align="center",font=("Courier",15))
    t.goto(0,265)
    t.write("-❄-✧-"*12,align="center",font=("Courier", 25))
    # Total Orders and Amount Spent Section
    t.goto(-280,225)
    t.write(f"✧ Number of Orders: {total_order}",font=("Courier",15))
    t.goto(-280,195)
    t.write(f"✧ Total Spent: ${total_spent:.2f}",font=("Courier",15))
    t.goto(0,160)
    t.write("-❄-✧-"*12,align="center",font=("Courier", 25))
    t.goto(0,120)
    # Orders and their Counts section
    t.write("ORDERS",align="center",font=("Courier",19))
    t.goto(-280,100)
    t.write(f"✧ Sponge ✧",font=("Courier",15))
    t.goto(280,100)
    t.write(f"{count[0]}",font=("Courier",15))
    t.goto(-280,60)
    t.write(f"✧ Bottle ✧",font=("Courier",15))
    t.goto(280,60)
    t.write(f"{count[1]}",font=("Courier",15))
    t.goto(-280,20)
    t.write(f"✧ Rook ✧",font=("Courier",15))
    t.goto(280,20)
    t.write(f"{count[2]}",font=("Courier",15))
    t.goto(-280,-20)
    t.write(f"✧ D12 ✧",font=("Courier",15))
    t.goto(280,-20)
    t.write(f"{count[3]}",font=("Courier",15))
    t.goto(-280,-60)
    t.write(f"✧ WitchHat ✧",font=("Courier",15))
    t.goto(280,-60)
    t.write(f"{count[4]}",font=("Courier",15))
    t.goto(-280,-100)
    t.write(f"✧ Bowl ✧",font=("Courier",15))
    t.goto(280,-100)
    t.write(f"{count[5]}",font=("Courier",15))
    t.goto(0,-140)
    t.write("-❄-✧-"*12,align="center",font=("Courier", 25))
    t.goto(0,-230)
    # End of the Receipt, Finishing features
    t.write("THANK YOU FOR A WONDERFUL YEAR",align="center",font=("Courier",25))
    t.setheading(0)
    t.fillcolor("light blue")
    x=-410
    for i in range (40):
        t.begin_fill()
        x+=30
        t.goto(x,-400)
        t.pendown()
        t.circle(45)
        t.end_fill()
    t.end_fill()


def customer_summary(userid):
    """This function calculates the total number of orders and total amount spent by a specific user. It reads from the "orders.csv" file, counts the orders associated with the given userid, and sums up the total amount spent. It then calls the count_products function to get the quantity of each product ordered by the user and finally calls receipt_print to display a summary receipt.
    Parameters:
    - userid: str, the unique identifier of the user whose order summary is to be calculated
    Outputs: Displays a summary receipt using the turtle graphics library.
    Returns: None"""
    #NAME:Juchan Kim
    #MacID:kim1167
    file = open("orders.csv", "r")
    total_order = 0
    total_spent = 0

    for line in file: #Counts the amount of orders and how much is spent overall in orders.csv
        line_list = line.strip().split(",")
        if line_list[0] == userid:
            total_order += 1
            total_spent += float(line_list[1])
    file.close()

    count = count_products(userid) #Counts how many items were purchased using helper function
    receipt_print(userid, count, total_order, total_spent) #Prints reciept


def main():
    """Runs the Warehouse Control System. The user signs up or logs in, scans items into one or more orders 
    and then sees a summary of their order and the summary of all their orders placed so far.
    Parameters: None
    Returns: None
    Outputs: Prompts and messages in the console, Q-Arm actions, the complete order and the customer summary receipt made on turtle graphics"""

    print("Welcome to the Warehouse Control System!")
    userid = None
    status = False #Changes to true once user logs in successfully

    #Forced login Loop, keeps asking until status is True
    while not status:
        try:
            user_choice = int(input("Do you wish to sign up or login?\n1. Sign up\n2. Login\n"))
            if user_choice == 1: #Signs up
                sign_up()
            elif user_choice == 2:
                userid = authenticate() #Returns the user ID if its legal
                if userid:
                    status = True
                else:
                    print("Login Authentication Failed!")
            else:
                print("Invalid Input, Please only input 1 or 2")
        except ValueError: #Handles any input that is beyond the parameters requested like "hello"
            print("Invalid Input, Please try again")

    #Order loop, each loop is one order
    while status:
        user_scan = ""

        #asks until the answer is strictly Y or N
        while True:
            user_scan = input("Do you wish to start scanning? \nEnter Y or N Only!")
            user_scan = user_scan.strip().lower()
            if user_scan != "y" and user_scan != "n":
                print("\nInvalid input, please try again.")
            else:
                break
        
        if (user_scan=="y"):
            scanner = True
            item_list = [] #empty list for every item scanned for this order
            
            #loop for scanning, scans until user says N (no)
            while scanner:
                barcode = scan_barcode() #given function

                product_info = lookup_products(barcode) #Makes 2D list of items scanned
                item_list += product_info

                scan_continue = input("Do you wish to continue scanning? \nY or N Only!")
                scan_continue = scan_continue.strip().lower()

                if scan_continue == "n":
                    scanner = False
            
            if len(item_list) > 0:
                pack_products(item_list) #Q-arm movement
                complete_order(userid, item_list) #Order summary of current order
            else:
                print("No valid products found. Order cancelled.")

            new_order = input("Do you wish to do another order? \nY or N Only!") #Start another order command
            new_order = new_order.strip().lower()
            
            if new_order == "n":
                status = False
                break
        else:
            status = False

    customer_summary(userid) #Overall orders summary
    screen.exitonclick() #Exit Turtle

##Call Main
main()
##END Q-Arm Connection
arm.end_arm_connection()