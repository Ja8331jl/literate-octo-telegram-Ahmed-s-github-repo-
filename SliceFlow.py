#Ahmed Farah, 12/1/2026.

crust_types = {
    1: {"name": "Hand-Tossed", "price": 12.99, "tier": "Middle Range"},
    2: {"name": "Thin & Crispy", "price": 11.99, "tier": "Affordable"},
    3: {"name": "New York Style", "price": 13.49, "tier": "Middle Range"},
    4: {"name": "Pan / Deep Dish", "price": 14.99, "tier": "Middle Range"},
    5: {"name": "Stuffed Crust", "price": 16.99, "tier": "High-End"},
}

pizza_types = {
    1: {"name": "Cheese Pizza", "toppings": ["Mozzarella", "Extra Mozzarella"], "price": 12.99, "tier": "Affordable"},
    2: {"name": "Chicken Pizza", "toppings": ["Grilled Chicken", "Mozzarella"], "price": 16.49, "tier": "Middle Range"},
    3: {"name": "Beef Pizza", "toppings": ["Beef", "Mozzarella"], "price": 16.99, "tier": "Middle Range"},
    4: {"name": "Ham and Bacon Pizza", "toppings": ["Ham", "Bacon", "Mozzarella"], "price": 17.49, "tier": "Middle Range"},
    5: {"name": "Pepperoni Pizza", "toppings": ["Pepperoni", "Mozzarella"], "price": 14.99, "tier": "Middle Range"},
    6: {"name": "Vegetarian Pizza", "toppings": ["Mushrooms", "Green Peppers", "Red Onions", "Black Olives", "Spinach", "Tomatoes"], "price": 15.99, "tier": "Middle Range"},
    7: {"name": "Taco Pizza", "toppings": ["Beef", "Tomatoes", "Red Onions", "Black Olives", "Mozzarella"], "price": 18.99, "tier": "High-End"},
}

sides = {
    1: {"name": "Garlic Knots", "price": 6.99, "tier": "Affordable"},
    2: {"name": "Breadsticks with Marinara", "price": 7.49, "tier": "Affordable"},
    3: {"name": "Cheesy Breadsticks", "price": 8.99, "tier": "Middle Range"},
    4: {"name": "Boneless Wings", "price": 10.99, "tier": "Middle Range"},
    5: {"name": "Traditional Bone-In Wings", "price": 12.99, "tier": "Middle Range"},
    6: {"name": "Caesar Salad", "price": 8.49, "tier": "Affordable"},
    7: {"name": "Garden Salad", "price": 8.49, "tier": "Affordable"},
}

desserts = {
    1: {"name": "Cinnamon Sticks", "price": 7.99, "tier": "Affordable"},
    2: {"name": "Chocolate Chip Cookie Brownie", "price": 9.99, "tier": "Middle Range"},
}

drinks = {
    1: {"name": "2-Liter Soda", "price": 4.99, "tier": "Affordable"},
    2: {"name": "20 oz Bottled Soda", "price": 2.99, "tier": "Affordable"},
    3: {"name": "Bottled Water", "price": 2.49, "tier": "Affordable"},
    4: {"name": "Root Beer", "price": 2.99, "tier": "Affordable"},
}

pizza_sauces = {
    1: {"name": "Classic Tomato Sauce", "price": 1.49, "tier": "Affordable"},
    2: {"name": "Garlic Parmesan Sauce", "price": 2.49, "tier": "Middle Range"},
    3: {"name": "Barbecue Sauce", "price": 2.49, "tier": "Middle Range"},
    4: {"name": "Buffalo Sauce", "price": 2.49, "tier": "Middle Range"},
    5: {"name": "Alfredo Sauce", "price": 2.99, "tier": "High-End"},
    6: {"name": "Pesto Sauce", "price": 3.49, "tier": "High-End"},
}

dipping_sauces = {
    1: {"name": "Marinara", "price": 1.49, "tier": "Affordable"},
    2: {"name": "Ranch", "price": 1.49, "tier": "Affordable"},
    3: {"name": "Garlic Butter", "price": 1.99, "tier": "Middle Range"},
    4: {"name": "Blue Cheese", "price": 1.99, "tier": "Middle Range"},
    5: {"name": "Hot Honey", "price": 2.49, "tier": "High-End"},
}


class AddToppings:
    toppings_types = {
        "meats": [
            "Chicken",
            "Beef",
            "Pepperoni",
            "Italian Sausage",
            "Bacon",
            "Ham",
            "Grilled Chicken",
        ],
        "cheese": ["Mozzarella", "Extra Mozzarella"],
        "veggies": [
            "Mushrooms",
            "Green Peppers",
            "Red Onions",
            "Black Olives",
            "Spinach",
            "Jalapeños",
            "Tomatoes",
            "Pineapple",
        ],
    }

    def add_topping(self, topping):
        for category in self.toppings_types.values():
            if topping in category:
                return True
        return False

    @staticmethod
    def print_numbered_menu(items, heading):
        print(f"\n{heading}")
        for number, item in items.items():
            print(f"{number}. {item['name']} - ${item['price']:.2f} - {item['tier']}")

    @staticmethod
    def get_choice(items, heading):
        while True:
            AddToppings.print_numbered_menu(items, heading)
            try:
                choice = int(input(f"Enter a number from 1 to {len(items)}: ").strip())
            except ValueError:
                print("Error: Please enter a whole number, not a word or decimal.")
                continue

            if choice not in items:
                print(f"Error: {choice} is outside the valid range of 1 to {len(items)}.")
                continue

            return choice

    def pizza_types(self):
        choice = self.get_choice(pizza_types, "Pizza Types")
        print(f"Selected Pizza: {pizza_types[choice]['name']}")
        print("Toppings:", ", ".join(pizza_types[choice]["toppings"]))
        return pizza_types[choice]

    def build_pizza(self):
        selected_items = []
        total = 0.0

        crust_choice = self.get_choice(crust_types, "1. Crust Types")
        crust = crust_types[crust_choice]
        selected_items.append(crust)
        total += crust["price"]

        sauce_choice = self.get_choice(pizza_sauces, "2. Pizza Sauces")
        sauce = pizza_sauces[sauce_choice]
        selected_items.append(sauce)
        total += sauce["price"]

        print("\nAvailable Toppings:")
        topping_numbers = {}
        next_number = 1
        for category, toppings in self.toppings_types.items():
            print(f"\n{category.title()}:")
            for topping in toppings:
                topping_numbers[next_number] = topping
                print(f"{next_number}. {topping}")
                next_number += 1

        selected_toppings = []
        while True:
            entry = input("Enter a topping number, or press Enter when finished: ").strip()
            if entry == "":
                break

            try:
                topping_choice = int(entry)
            except ValueError:
                print("Error: Please enter a topping number or press Enter.")
                continue

            if topping_choice not in topping_numbers:
                print(f"Error: {topping_choice} is outside the valid topping range of 1 to {len(topping_numbers)}.")
                continue

            topping = topping_numbers[topping_choice]
            if topping not in selected_toppings:
                selected_toppings.append(topping)
                print(f"Added: {topping}")
            else:
                print(f"Error: {topping} has already been added.")

        return {
            "name": "Build-Your-Own Pizza",
            "crust": crust,
            "sauce": sauce,
            "toppings": selected_toppings,
            "price": total,
            "tier": "Custom",
        }

    def print_sides(self):
        self.print_numbered_menu(sides, "3. Sides")

    def print_desserts(self):
        self.print_numbered_menu(desserts, "4. Desserts")

    def print_drinks(self):
        self.print_numbered_menu(drinks, "5. Drinks")

    def print_dipping_sauces(self):
        self.print_numbered_menu(dipping_sauces, "6. Dipping Sauces")


def yes_or_no(prompt):
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("yes", "y"):
            return True
        if answer in ("no", "n"):
            return False
        print("Error: Please enter Yes or No (Y or N).")


def take_order():
    menu = AddToppings()
    print("Welcome to SliceFlow!")
    print("Which kind of pizza would you like to order?")

    print("\nMain Pizza Options")
    print("1. Choose a preset pizza")
    print("2. Build my own pizza from scratch")

    while True:
        try:
            pizza_choice = int(input("Enter 1 or 2: ").strip())
        except ValueError:
            print("Error: Please enter a whole number: 1 or 2.")
            continue

        if pizza_choice == 1:
            pizza = menu.pizza_types()
            break
        if pizza_choice == 2:
            pizza = menu.build_pizza()
            break
        print("Error: 1 and 2 are the only valid choices. Please try again.")

    order_total = pizza["price"]
    ordered_items = [pizza]

    if yes_or_no("Would you like to add a side? (Yes or No): "):
        side_choice = menu.get_choice(sides, "3. Sides")
        side = sides[side_choice]
        ordered_items.append(side)
        order_total += side["price"]

    if yes_or_no("Would you like to add an optional dessert? (Yes or No): "):
        dessert_choice = menu.get_choice(desserts, "4. Desserts")
        dessert = desserts[dessert_choice]
        ordered_items.append(dessert)
        order_total += dessert["price"]

    if yes_or_no("Would you like to add a drink? (Yes or No): "):
        drink_choice = menu.get_choice(drinks, "5. Drinks")
        drink = drinks[drink_choice]
        ordered_items.append(drink)
        order_total += drink["price"]

    if yes_or_no("Would you like to add dipping sauce? (Yes or No): "):
        dipping_choice = menu.get_choice(dipping_sauces, "6. Dipping Sauces")
        dipping_sauce = dipping_sauces[dipping_choice]
        ordered_items.append(dipping_sauce)
        order_total += dipping_sauce["price"]

    print("\nYour Order")
    for item in ordered_items:
        print(f"- {item['name']} - ${item['price']:.2f}")
    print(f"Total Price: ${order_total:.2f}")


if __name__ == "__main__":
    take_order()