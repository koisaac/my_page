# Get the request body, returning an empty dictionary if it is missing.
def get_body(requset):
    return requset.get("body",{})

# Get the client cookie dictionary from the request header.
def get_cookie(requset):
    return requset["Header"].get("cookie")

# Find a user index by comparing the given ID with the name field in the user list.
def check_user(id):
    for i, user in enumerate(server["database"]["user_list"]):
        if user.get("name") == id:
            return i
    # Return None if no user matches. This must be distinguished from index 0.
    return None


# Check whether the session ID in the cookie is registered in the server session store.
def is_login(requset):
    cookie = get_cookie(requset)
    if server["database"]["session"].get(cookie.get("session")) is None:
        return False
    else:
        return True

# Check the ID and password, create a session, and return the login result.
def login(requset):
    body = get_body(requset)
    id = body.get("id")
    password = body.get("password")

    # Reject a duplicate login request if the client is already logged in.
    if is_login(requset):
        return {
            "status" : 400,
            "message" : "You are already logged in."
        }

    user_index = check_user(id)
    # Return a not-found response (404) if no user has the given ID.
    if user_index is None:
        return {
            "status" : 404,
            "message" : "This ID does not exist."
        }

    # Return an authentication-failure response (401) if the entered password does not match the stored password.
    if server["database"]["user_list"][user_index]["password"] != password:
        return {
            "status" : 401,
            "message" : "The password is incorrect."
        }

    # Use the session count + 1 as the session ID. Sessions are not currently deleted, but adding deletion could cause ID collisions.
    session_id = len(server["database"]["session"]) + 1
    # Store the mapping between the session ID and the user ID on the server.
    server["database"]["session"][session_id] = id
    # Store a session cookie on the client so later requests can identify the logged-in user.
    set_cookie("session", session_id)
    return {
        "status" : 200,
        "message" : "Login successful"
    }

# Retrieve the shopping cart of the logged-in user.
def cart_list(requset):
    cookie = get_cookie(requset)
    session_id = cookie.get("session")
    # Use the session ID to find the logged-in user ID.
    user_id = server["database"]["session"].get(session_id)
    # Return a login-required response (401) if there is no valid session.
    if user_id is None:
        return {
            "status" : 401,
            "message" : "Login is required."
        }
    
    user_index = check_user(user_id)
    # Return a not-found response (404) if no user has the given ID.
    if user_index is None:
        return {
            "status" : 404,
            "message" : "This ID does not exist."
        }

    
    # Use an empty list if the cart key is missing.
    cart = server["database"]["user_list"][user_index].get("cart",[])
    return {
        "status" : 200,
        "message" : "Shopping cart retrieved successfully",
        "cart" : cart
    }

# Retrieve the logged-in user's orders in stored order, without sorting them by date from newest to oldest.
def order_list(requset):
    cookie = get_cookie(requset)
    session_id = cookie.get("session")
    user_id = server["database"]["session"].get(session_id)
    if user_id is None:
        return {
            "status" : 401,
            "message" : "Login is required."
        }
    
    user_index = check_user(user_id)
    if user_index is None:
        return {
            "status" : 404,
            "message" : "This ID does not exist."
        }

    
    order = server["database"]["user_list"][user_index]["order_list"]
    return {
        "status" : 200,
        "message" : "Recent orders retrieved successfully",
        "order" : order
    }


# Remove cart items at the indices provided in the request.
def delte_cart(requset):
    cookie = get_cookie(requset)
    session_id = cookie.get("session")
    user_id = server["database"]["session"].get(session_id)
    if user_id is None:
        return {
            "status" : 401,
            "message" : "Login is required."
        }
    
    user_index = check_user(user_id)
    if user_index is None:
        return {
            "status" : 404,
            "message" : "This ID does not exist."
        }

    
    cart = server["database"]["user_list"][user_index]["cart"]
    body = get_body(requset)
    # Receive deletion targets as a list of zero-based cart indices.
    items_index = body.get("item_index")

    # Return a bad-request response (400) if the list of indices to delete is missing.
    if items_index is None:
        return {
            "status" : 400,
            "message" : "Please enter the index of the item to delete."
        }



    # Mark items as None first so indices do not shift while selecting multiple items for deletion.
    for item_index in items_index:
        # Skip indices outside the cart range.
        if item_index < 0 or item_index >= len(cart):
            continue
        cart[item_index] = None
    # Save a new cart list that excludes items marked for deletion.
    server["database"]["user_list"][user_index]["cart"] = [item for item in cart if item is not None]
    return {
        "status" : 200,
        "message" : "Item removed from the shopping cart successfully"
    }


# Add the orders provided in the request to the logged-in user's order history.
def add_order(requset):
    cookie = get_cookie(requset)
    session_id = cookie.get("session")
    user_id = server["database"]["session"].get(session_id)
    if user_id is None:
        return {
            "status" : 401,
            "message" : "Login is required."
        }
    
    user_index = check_user(user_id)
    if user_index is None:
        return {
            "status" : 404,
            "message" : "This ID does not exist."
        }
    orders = get_body(requset).get("orders")

    # Return a bad-request response (400) if the order list is missing.
    if orders is None:
        return {
            "status" : 400,
            "message" : "Please enter the item to order."
        }

    # Append the supplied orders to the existing order history in sequence.
    for order in orders:
        server["database"]["user_list"][user_index]["order_list"].append(order)
    return {
        "status" : 200,
        "message" : "Order added successfully"
    }

# Change the quantity of the specified cart item to the supplied value.
def patch_cart_item_num(requset):
    cookie = get_cookie(requset)
    session_id = cookie.get("session")
    user_id = server["database"]["session"].get(session_id)
    if user_id is None:
        return {
            "status" : 401,
            "message" : "Login is required."
        }
    
    user_index = check_user(user_id)
    if user_index is None:
        return {
            "status" : 404,
            "message" : "This ID does not exist."
        }
    
    body = get_body(requset)
    item_index = body.get("item_index")
    new_num = body.get("new_num")
    # Check whether the index of the item to update was provided.
    if item_index is None:
        return {
            "status" : 400,
            "message" : "Please enter the index of the item whose quantity you want to change."
        }

    cart = server["database"]["user_list"][user_index]["cart"]
    # Check whether the index is within the cart range.
    if item_index < 0 or item_index >= len(cart):
        return {
            "status" : 400,
            "message" : "Invalid index."
        }
    
    # Only the screen input checks for a positive integer; this server function assigns the supplied quantity without further validation.
    cart[item_index]["num"] = new_num
    return {
        "status" : 200,
        "message" : "Shopping cart quantity updated successfully"
    }


# Check for a duplicate ID and register a new user.
def add_user(request):
    body = get_body(request)
    id = body.get("id")
    password = body.get("password")

    # If an existing user index is returned, the ID is already registered.
    if check_user(id) is not None:
        return {
            "status" : 400,
            "message" : "This ID already exists."
        }
    
    # Initialize the new account with empty cart and order-history lists.
    server["database"]["user_list"].append({
        "name" : id,
        "password" : password,
        "cart" : [],
        "order_list" : []
    })
    return {
        "status" : 200,
        "message" : "Sign-up successful"
    }

# Return all products for the exact keyword 'all', or find product names containing the keyword without regard to case.
def get_goods_list(requset):
    body = get_body(requset)
    # Read the keyword from surch_key in the request body; the search screen supplies this field.
    surch_key = body.get("surch_key")
    goods_list_raw = server["database"]["goods"]
    # The exact lowercase keyword 'all' returns the original product list without filtering.
    if surch_key == "all":
        return goods_list_raw
    goods_list = []
    # Compare lowercase strings for a case-insensitive substring match; keep references to matching product dictionaries.
    for goods in goods_list_raw:
        if surch_key.lower() in goods["goods_name"].lower():
            goods_list.append(goods)
    return goods_list

# Find a product by its unique product ID (goods_id) and add it to the cart with the requested quantity.
def add_cart(requset):
    cookie = get_cookie(requset)
    session_id = cookie.get("session")
    user_id = server["database"]["session"].get(session_id)
    if user_id is None:
        return {
            "status" : 401,
            "message" : "Login is required."
        }
    
    user_index = check_user(user_id)
    if user_index is None:
        return {
            "status" : 404,
            "message" : "This ID does not exist."
        }
    
    body = get_body(requset)
    item_id = body.get("item_id")
    item_num = body.get("item_num")

    goods_list = server["database"]["goods"]
    # Search the product list for the requested goods_id.
    for goods in goods_list:
        if goods["goods_id"] == item_id:
            # Append the product name, price, and quantity as a new entry, even if the same product is already in the cart.
            server["database"]["user_list"][user_index]["cart"].append({
                "goods_name" : goods["goods_name"],
                "price" : goods["price"],
                "num" : item_num
            })
            return {
                "status" : 200,
                "message" : "Item added to the shopping cart successfully"
            }
    
    return {
        "status" : 404,
        "message" : "The product does not exist."
    }
# This dictionary acts as the server, holding in-memory data and handler functions for request paths.
server = {
    # Keep user, session, and product data in memory. Changes are lost when the program exits.
    "database" : {
        # The initial user list contains a test account with sample cart items and order history.
        "user_list" : [
            {
                "name" : "test1",
                "password" : "12345678",
                "cart" : [
                    {
                        "goods_name" : "SSD",
                        "price" : 100000,
                        "num" : 1
                    },
                    {
                        "goods_name" : "HDD",
                        "price" : 50000,
                        "num" : 2
                    },
                    {
                        "goods_name" : "RAM",
                        "price" : 80000,
                        "num" : 1
                    },
                    {
                        "goods_name" : "CPU",
                        "price" : 300000,
                        "num" : 1
                    },
                    {
                        "goods_name" : "GPU",
                        "price" : 500000,
                        "num" : 1
                    }
                ],
                "order_list" : [
                    {
                        "goods_name" : "monitor",
                        "price" : 100000,
                        "num" : 1,
                        "status" : "Delivered"
                    },
                    {
                        "goods_name" : "keyboard",
                        "price" : 50000,
                        "num" : 1,
                        "status" : "Delivered"
                    }
                ]
            }
        ],
        # On login, store the session ID as the key and the user ID as the value.
        "session" : {
        
        },
        # Store each product's unique ID (goods_id), name, price, and popularity.
        "goods" : [
            {"goods_id" : 1, "goods_name" : "SSD", "price" : 100000, "popularity" : 95},
            {"goods_id" : 2, "goods_name" : "HDD", "price" : 50000, "popularity" : 60},
            {"goods_id" : 3, "goods_name" : "RAM", "price" : 80000, "popularity" : 88},
            {"goods_id" : 4, "goods_name" : "CPU", "price" : 300000, "popularity" : 75},
            {"goods_id" : 5, "goods_name" : "GPU", "price" : 500000, "popularity" : 92},
            {"goods_id" : 6, "goods_name" : "monitor", "price" : 100000, "popularity" : 70},
            {"goods_id" : 7, "goods_name" : "keyboard", "price" : 50000, "popularity" : 85},
            {"goods_id" : 8, "goods_name" : "mouse", "price" : 30000, "popularity" : 85},
            {"goods_id" : 9, "goods_name" : "gaming mouse", "price" : 60000, "popularity" : 90},
            {"goods_id" : 10, "goods_name" : "mechanical keyboard", "price" : 120000, "popularity" : 82},
            {"goods_id" : 11, "goods_name" : "webcam", "price" : 45000, "popularity" : 55},
            {"goods_id" : 12, "goods_name" : "headset", "price" : 70000, "popularity" : 78},
            {"goods_id" : 13, "goods_name" : "USB hub", "price" : 20000, "popularity" : 40},
            {"goods_id" : 14, "goods_name" : "external SSD", "price" : 130000, "popularity" : 87},
            {"goods_id" : 15, "goods_name" : "router", "price" : 90000, "popularity" : 65},
            {"goods_id" : 16, "goods_name" : "power supply", "price" : 110000, "popularity" : 72},
            {"goods_id" : 17, "goods_name" : "motherboard", "price" : 250000, "popularity" : 68},
            {"goods_id" : 18, "goods_name" : "laptop stand", "price" : 35000, "popularity" : 50},
            {"goods_id" : 19, "goods_name" : "HDMI cable", "price" : 10000, "popularity" : 45},
            {"goods_id" : 20, "goods_name" : "mouse pad", "price" : 15000, "popularity" : 62}
        ]
    },


    # Map each request method and path to a handler function.
    "HTTP_Method" : {
        # Use GET to retrieve login status, cart items, orders, and products.
        "GET" : {
            "/is_login" : is_login,
            "/cart_list" : cart_list,
            "/order_list" : order_list,
            "/goods_list" : get_goods_list
        },
        # Use POST to log in, add orders, register users, and add cart items.
        "POST" : {
            "/login" : login,
            "/add_order" : add_order,
            "/add_user" : add_user,
            "/add_cart" : add_cart
        },
        # Use DELETE to remove cart items.
        "DELETE" :{
            "/cart_list" : delte_cart
        },
        # Use PATCH to update the quantity of a cart item.
        "PATCH" : {
            "/cart_list" : patch_cart_item_num
        }
    }
       
}

# The host name for simulated request URLs; no actual network server is started.
HOST = "localhost"
# Preserve existing cookies while adding the specified cookie or updating its value if the name already exists.
def set_cookie(name, value):
    client["cookie"] = {**client["cookie"], name : value}

# Build a request dictionary and call the server function for the method and path without actual network communication.
def fetch(path,option = {}):
    # Remove the host portion of the full URL to obtain a path registered on the server.
    path = path.replace(f"http://{HOST}","")
    # Default to GET for retrieval if no request method is specified.
    option["HTTP_Method"] = option.get("HTTP_Method","GET")
    # Build the default headers and current cookies, then merge the supplied options, such as the body and method.
    requset = {
        "Header" : {
             "HOST" : HOST,
             "User-Agent" : "PYTHON CLI",
             "Accept" : "application/json",
             "Accept-Language" : "ko-KR",
             "cookie" : client["cookie"],
        },
        **option

    }
    # Find the function by method and path, pass it the request, and return its result.
    return server["HTTP_Method"][option["HTTP_Method"]][path](requset)


# This dictionary acts as the client, storing cookies issued after login.
client = {
    "cookie" : {}
}




# Center the title in a minimum string width of 20, padded with equals signs. Korean character display widths are not calculated.
def show_title(title):
    print(f"{f' {title} ':=^20}",)


# Show different main-menu options depending on the login state.
def show_main(is_login = False):
    show_title("Main")
    if is_login:
        print("1.  My Page")
    else:
        print("1.  Log in")
        print("1-1.  Sign up")
    print("2.  Product list")
    print("3.  Exit")
    print("="*20)

# Repeat until a valid menu choice is entered, then return the corresponding path name.
def get_user_input_main(is_login = False):
    while True:
        choice = input("Select an option >>>")
        if choice == "1":
            if is_login:
                return "mypage"
            else:
                return "login"
        elif choice == "2":
            return "Product_list"
        elif choice == "3":
            return "exit"
        elif choice == "1-1":
            return "signup"
        else:
            print("Invalid input. Please try again.")
            print("-"*20)
            continue



# Manage screen history as a stack. The last entry is the current screen, and the initial path is /.
url_stack = ["/"]
# Append a new path to the history to navigate to that screen.
def move_url(url):
    url_stack.append(url)
# If history has at least two entries, remove the current path and return the previous one.
def back_url():
    if len(url_stack) > 1:
        url_stack.pop()
        return url_stack[-1]
    else:
        return url_stack[0]
# Return the current screen path, which is the last history entry.
def get_now_url():
    return url_stack[-1]





# Check the login state and navigate to the screen selected from the main menu.
def main_page():
    login_state = fetch(f"http://{HOST}/is_login")


    show_main(login_state)
    action = get_user_input_main(login_state)

    move_url(f"/{action}")

# Read login details, send them to the server, and return to the previous screen on success or cancellation.
def login_page():
    show_title("Log in")
    while True:
        id = input("Enter your ID >>>")
        password = input("Enter your password >>>")

        # Send a login request with the entered ID and password in the body.
        result = fetch(f"http://{HOST}/login",{
            "HTTP_Method" : "POST",
            "body" : {
                "id" : id,
                "password" : password
            },

        })
        print(result["message"])
        
        # On successful login, return to the previous screen and stop the input loop.
        if result["status"] == 200:
            back_url()
            break
        choice = input("Would you like to try again? (y/n) >>>")
        if choice.lower() == "y":
            print("-"*20)
            continue
        else:
            back_url()
            break
# Handle the order-history, shopping-cart, and back options in My Page.
def mypage_root():
    show_title("My Page")
    print("1.  Recent orders")
    print("2.  View shopping cart")
    print("3.  Go back")
    print("="*20)
    while True:
        choice = input("Select an option >>>")
        if choice == "1":
            move_url("/mypage/order")
            break
        elif choice == "2":
            move_url("/mypage/cart")
            break
        elif choice == "3":
            back_url()
            break
        else:
            print("Invalid input. Please try again.")
            print("-"*20)
# Retrieve orders and display each product's name, price, quantity, and delivery status.
def mypage_order():
    show_title("Recent orders")
    result = fetch(f"http://{HOST}/order_list")
    # If retrieval fails, display the server message and return to the previous screen.
    if result["status"] != 200:
        print(result["message"])
        input("Go back (Press Enter) >>>")
        back_url()
    else:
        for i, item in enumerate(result["order"]):
            print(f"id : {i+1}.  {item['goods_name']} - {item['price']} KRW x {item['num']} items - {item['status']}")
        input("Go back (Press Enter) >>>")
        back_url()

# Display cart items with screen numbers starting at 1.
def show_cart(cart):
     for i, item in enumerate(cart):
        # Skip None entries, such as items marked for deletion.
        if item is None:
            continue
        print(f"id : {i+1}.  {item['goods_name']} - {item['price']} KRW x {item['num']} items")

# Retrieve the cart and handle purchases, quantity changes, deletion, and back navigation.
def mypage_cart():
    show_title("View shopping cart")
    result = fetch(f"http://{HOST}/cart_list")
    if result["status"] == 200:
        cart = result["cart"]
        # The input loops below check item-number ranges and quantities (integers of at least 1), prompting again for invalid input.
        # If the cart is empty, display a message and return to the previous screen.
        if len(cart) == 0:
            print("The shopping cart is empty.")
            input("Go back (Press Enter) >>>")
            back_url()
        else:
            show_cart(cart)
            print("1. Purchase")
            print("2. Change quantity")
            print("3. Delete")
            print("4. Go back")
            action = input("Select an option >>>")

            # Simulate a purchase by adding order records for the selected items and removing them from the cart, without processing payment.
            if action == "1":
                
                while True:
                    items = input("Enter items to purchase, separated by commas (enter all to purchase everything) >>>")
                    # Select all cart indices when the user enters all.
                    if items == "all":
                        buy_items = [i for i in range(len(cart))]
                        break
                    try:
                        # Convert comma-separated screen numbers to indices and use set to remove duplicate selections.
                        buy_items = list(set(map(lambda x : int(x)-1 , items.split(","))))
                        # Check that every selected index is within the cart range.
                        for i in buy_items:
                            if i < 0 or i > len(cart)-1:
                                raise ValueError
                        break
                    except:
                        print("Invalid input. Please try again.")
                        continue

                print("Items to purchase")
                for i, item in enumerate(buy_items):
                    print(f"id : {item+1}.  {cart[item]['goods_name']} - {cart[item]['price']} KRW x {cart[item]['num']} items")
                # Calculate the total purchase amount by summing price times quantity for each selected item.
                total_price = sum([cart[item]['price'] * cart[item]['num'] for item in buy_items])
                print(f"Total: {total_price} KRW")
                act = input("Would you like to purchase? (y/n) >>>")
                if act.lower() == "y":
                    # Copy the selected items, set their status to In transit, and request their addition to the order history.
                    result_order = fetch(f"http://{HOST}/add_order",{
                        "HTTP_Method" : "POST",
                        "body" : {
                            "orders" : [{**cart[item],"status" : "In transit"} for item in buy_items]
                        }
                    })
                    # Send a DELETE request to remove the items selected for purchase from the cart.
                    result = fetch(f"http://{HOST}/cart_list",{
                        "HTTP_Method" : "DELETE",
                        "body" : {
                            "item_index" : buy_items
                        }
                    })
                    # Display purchase completion only if both order addition and cart deletion succeed.
                    if result["status"] == 200 and result_order["status"] == 200:
                        print("Purchase completed successfully.")
                    else:
                        print("Purchase failed.")

                    input("Return to the main page (Press Enter) >>>")
                    # After purchase processing, append the main path to history to return to the main screen.
                    move_url("/")
                else:
                    print("Purchase canceled.")
                    input("Return to the previous page (Press Enter) >>>")
                    back_url()
            # For a quantity change, check the item number and new quantity, then send a PATCH request.
            elif action == "2":
                while True:
                    item = input("Enter the ID of the item whose quantity you want to change >>>")
                    try:
                        # Screen numbers start at 1, so subtract 1 to convert them to list indices.
                        item_index = int(item)-1
                        if item_index < 0 or item_index > len(cart)-1:
                            raise ValueError
                        break
                    except:
                        print("Invalid input. Please try again.")
                        continue

                while True:
                    new_num = input("Enter the new quantity >>>")
                    try:
                        new_num = int(new_num)
                        # Allow only integer quantities of at least 1.
                        if new_num < 1:
                            raise ValueError
                        break
                    except:
                        print("Invalid input. Please try again.")
                        continue
                # Send a PATCH request to change the quantity of the selected cart item.
                result = fetch(f"http://{HOST}/cart_list",{
                    "HTTP_Method" : "PATCH",
                    "body" : {
                        "item_index" : item_index,
                        "new_num" : new_num
                    }
                })
                if result["status"] == 200:
                    print("Quantity updated successfully.")
                else:
                    print("Failed to update the quantity.")
                input("Return to the previous page (Press Enter) >>>")
                back_url()
                
            # For deletion, send the selected item indices in a DELETE request.
            elif action == "3":
                while True:
                    items = input("Enter items to delete, separated by commas (enter all to delete everything) >>>")
                    # Select all cart indices when the user enters all.
                    if items == "all":
                        del_items = [i for i in range(len(cart))]
                        break
                    try:
                        # Convert comma-separated numbers to indices and remove duplicate deletion targets.
                        del_items = list(set(map(lambda x : int(x)-1 , items.split(","))))
                        for i in del_items:
                            if i < 0 or i > len(cart)-1:
                                raise ValueError
                        break
                    except:
                        print("Invalid input. Please try again.")
                        continue
                # Send a DELETE request to remove the selected deletion targets from the cart.
                result = fetch(f"http://{HOST}/cart_list",{
                    "HTTP_Method" : "DELETE",
                    "body" : {
                        "item_index" : del_items
                    }
                })
                if result["status"] == 200:
                    print("Deletion completed successfully.")
                else:
                    print("Deletion failed.")
                input("Return to the previous page (Press Enter) >>>")
                back_url()
            elif action == "4":
                back_url()
            else:
                print("Invalid input. Please try again.")
                print("-"*20)
    else:
        print(result["message"])
        input("Go back (Press Enter) >>>")
        back_url()  
# Check the login state, then display the screen matching the My Page subpath.
def mypage(Paths):
    # Send users who are not logged in to the login screen.
    if not fetch(f"http://{HOST}/is_login"):
        print("Login is required.")
        move_url("/login")
    else:
        # Show the main My Page menu for /mypage itself, or the corresponding screen for a subpath.
        if len(Paths) == 2:
            mypage_root()
        elif len(Paths) > 2:
            if Paths[2] == "order":
                mypage_order()
            elif Paths[2] == "cart":
                mypage_cart()
            else:
                print("Invalid URL.")
                back_url()






# Interpret the current path to handle the main screen, login, My Page, product search, sign-up, and exit.
def index():
    now_url = get_now_url()
    # For example, split /mypage/cart into [an empty string, mypage, cart] to select the screen.
    Paths = now_url.split('/')
    print(f"Current URL: {now_url}")
    if Paths[1] == "":
        main_page()
    elif Paths[1] == "login":
        login_page()
    elif Paths[1] == "mypage":
        mypage(Paths)
    # Product-list screen: search by name, then sort, paginate, and add items from the results to the cart.
    elif Paths[1] == "Product_list":
        show_title("surch products")
        surch_key = input("Enter a search keyword (Enter 'all' Retrieve all products.) >>>")
        # Send the entered keyword in the body of a simulated GET request.
        goods_list_raw = fetch(f"http://{HOST}/goods_list",{
            "HTTP_Method" : "GET",
            "body" : {
                "surch_key" : surch_key
            }
        })
        # Return to the previous screen before pagination so an empty result is not shown as page 1 of 0.
        if len(goods_list_raw) == 0:
            print("No products found.")
            input("Return to the previous page (Press Enter) >>>")
            back_url()
            return
        # Sort the search results by product name in a new list. Product dictionaries are still shared with the server data.
        goods_list = sorted(goods_list_raw, key=lambda x: x["goods_name"])
        # Display five products per page.
        window_size = 5
        # Internal page numbers start at 0; add 1 for display.
        page = 0
        sort_key = "goods_name"
        reverse = False
        while True:
            print(f"Sorting criteria: {sort_key} {'descending' if reverse else 'ascending'}" )
            print(f"Page {page+1} / {(len(goods_list)-1)//window_size + 1}")
            # Display the current page range without going beyond the last product index.
            for i in range(page*window_size, min((page+1)*window_size, len(goods_list))):
                item = goods_list[i]
                print(f"num : {i+1}.  {item['goods_name']} - {item['price']} KRW - Popularity : {item['popularity']}")
            print("1. Previous page")
            print("2. Next page")
            print("3. Add to shopping cart")
            print("4. Change sorting criteria")
            print("5. Go back")
            action = input("Select an option >>>")
            if action == "1":
                if page > 0:
                    page -= 1
                else:
                    print("This is the first page.")
            elif action == "2":
                # Move to the next page only if the current page is before the last page.
                if page < (len(goods_list)-1)//window_size:
                    page += 1
                else:
                    print("This is the last page.")
            # Check the screen-number range and quantity (an integer of at least 1), prompt again for invalid input, then request addition to the cart.
            elif action == "3":
                while True:
                    item = input("Enter the number of the item to add to the shopping cart >>>")
                    try:
                        # Convert the screen number in the sorted search results to a zero-based index.
                        item_index = int(item)-1
                        if item_index < 0 or item_index > len(goods_list)-1:
                            raise ValueError
                        break
                    except:
                        print("Invalid input. Please try again.")
                        continue

                while True:
                    num = input("Enter the quantity to add >>>")
                    try:
                        num = int(num)
                        # Allow only integer quantities of at least 1 when adding to the cart.
                        if num < 1:
                            raise ValueError
                        break
                    except:
                        print("Invalid input. Please try again.")
                        continue
                result = fetch(f"http://{HOST}/add_cart",{
                    "HTTP_Method" : "POST",
                    "body" : {
                        # Searching and sorting change screen numbers, so send the unique product ID to identify the chosen product on the server.
                        "item_id" : goods_list[item_index]["goods_id"],
                        "item_num" : num
                    }
                })
                print(result["message"])
                input("Return to the previous page (Press Enter) >>>")
            # Read the sort field and the order: ascending (asc) or descending (desc).
            elif action == "4":
                while True:
                    sort_key = input("Enter the sorting criteria (goods_name, price, popularity) >>>")
                    if sort_key not in ["goods_name", "price", "popularity"]:
                        print("Invalid input. Please try again.")
                        continue
                    break
                while True:
                    order = input("Enter the sort order (asc, desc) >>>")
                    if order not in ["asc", "desc"]:
                        print("Invalid input. Please try again.")
                        continue
                    reverse = True if order == "desc" else False
                    break
                # Re-sort the current search results and reset the page to 0 to display the new ordering from the beginning.
                goods_list = sorted(goods_list, key=lambda x: x[sort_key], reverse=reverse)
                page = 0
            elif action == "5":
                back_url()
                break
            else:
                print("Invalid input. Please try again.")
                continue


    # Sign-up screen: confirm the repeated password and request user registration.
    elif Paths[1] == "signup":
        login_state = fetch(f"http://{HOST}/is_login")
        if login_state:
            print("You are already logged in.")
            back_url()
        else:
            show_title("Sign up")
            while True:
                id = input("Enter your ID >>>")
                password = input("Enter your password >>>")
                password_check = input("Re-enter your password >>>")
                # If the passwords do not match, prompt again without registering the user on the server.
                if password != password_check:
                    print("The passwords do not match. Please try again.")
                    continue
                # Send the ID and password to the server's user-registration handler.
                result = fetch(f"http://{HOST}/add_user",{
                    "HTTP_Method" : "POST",
                    "body" : {
                        "id" : id,
                        "password" : password
                    }
                })
                print(result["message"])
                if result["status"] == 200:
                    back_url()
                    break
                else:
                    choice = input("Would you like to try again? (y/n) >>>")
                    if choice.lower() == "y":
                        print("-"*20)
                        continue
                    else:
                        back_url()
                        break



    # Stop the program when the exit path is selected.
    elif Paths[1] == "exit":
        print("Exiting the program.")
        exit()
    print()
    print()
# Repeatedly display the screen for the current path until the exit menu calls exit().
while True:
    index()