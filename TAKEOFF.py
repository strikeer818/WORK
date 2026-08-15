takeoffs = {
    "Hot Rubberized CrackFill\n": [],
    "Apply Seal Coat\n": [],
    "Re-Stripe Existing Layout\n": [],
    "Construct Asphalt Paving\n": [],
    "Construct Asphalt Over Base\n": [],
    "Construct PCC Walkway\n": [],
    "Earthwork\n": [],
    "Existing\n": []

}
used_selections = set()

def SF(length, width):
    return length * width

def enter_buckets(name):

    buckets = get_number("\nEnter Amount of Buckets: ")

    entry = {
        "buckets": buckets
    }

    takeoffs[name].append(entry)

    print("\nCurrent Buckets:")
    for e in takeoffs[name]:
        print(f"Buckets: {e['buckets']:g}")

    print("-------------------------")
    print(f"Total Buckets: {buckets:g}")

def get_number(prompt):
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Please enter numbers only.")

def enter_area(name, crack=None, gallons=None, buckets=None, asphalt=None, base=None, concrete=None, dirt=None, reinforcements=None):

    while True:

        length = get_number("\nEnter Length: ")
        width = get_number("Enter Width: ")

        area = SF(length, width)

        entry = {
            "length": length,
            "width": width,
            "area": area
        }

        # CrackFill LF calculation
        if crack is not None:
            entry["lf"] = (length / crack) * width * 2
            entry["crack_ft"] = crack

        if buckets is not None:
            entry["buckets"] = buckets
        
        if asphalt is not None:
            entry["atons"] = (area / 9) * 0.055 * asphalt
            entry["asphalt_inch"] = asphalt

        if base is not None:
            entry["btons"] = (area / 9) * 0.054 * base
            entry["base_inch"] = base
        
        if concrete is not None:
            entry["yds"] = (area * (concrete / 12) ) / 27
            entry["concrete_inch"] = concrete
            entry["reinforcements"] = reinforcements

        if dirt is not None:
            entry["cyds"] = (area * (dirt / 12)) / 27
            entry["dirt_inch"] = dirt

        takeoffs[name].append(entry)

        print("\nCurrent Areas:")

        for e in takeoffs[name]:
            if "lf" in e:
                print(
                    f'{e["length"]:g} × {e["width"]:g} = '
                    f'{e["area"]:g} SF    '
                    f'{e["lf"]:g} LF'
                )

            else:
                if "atons" in e:
                    print(
                        f'{e["length"]:g} × {e["width"]:g} = '
                        f'{e["area"]:g} SF    '
                        f'{e["atons"]:g} TN'
                    )
                elif "btons" in e:
                    print(
                        f'{e["length"]:g} × {e["width"]:g} = '
                        f'{e["area"]:g} SF    '
                        f'{e["btons"]:g} TN'
                    )

                elif "yds" in e:
                    print(
                        f'{e["length"]:g} × {e["width"]:g} = '
                        f'{e["area"]:g} SF    '
                        f'{e["yds"]:g} yds'
                    )
                
                elif "cyds" in e:
                    print(
                        f'{e["length"]:g} × {e["width"]:g} = '
                        f'{e["area"]:g} SF    '
                        f'{e["cyds"]:g} cy'
                    )

                else:
                    print(
                        f'{e["length"]:g} × {e["width"]:g} = '
                        f'{e["area"]:g} SF'
                    )

        while True:
            again = input("\nAdd another area? (Y/N): ").upper()

            if again == "Y" or again == "N":
                break

            print("\nINVALID SELECTION, PLEASE ENTER Y OR N")

        if again == "N":
            print("\n-------------------------")

            total_sf = 0
            total_lf = 0
            total_atons = 0
            total_btons = 0
            total_yds = 0
            total_cyds = 0

            for e in takeoffs[name]:
                total_sf += e["area"]

                if "lf" in e:
                    total_lf += e["lf"]

                if "atons" in e:
                    total_atons +=e["atons"]

                if "btons" in e:
                    total_btons +=e["btons"]

                if "yds" in e:
                    total_yds +=e["yds"]
                
                if "cyds" in e:
                    total_cyds +=e["cyds"]

            print(f"Total SF: {total_sf:g}")

            if total_lf > 0:
                print(f"Total LF: {total_lf:g}")

            if total_atons > 0:
                print(f"Total TNs: {total_atons:g}")

            if total_btons > 0:
                print(f"Total TNs: {total_btons:g}")

            if total_yds > 0 and reinforcements is not None:
                if reinforcements == "Rebar":
                    rebar = (total_yds / 2) * 50 * 2 / 18

                    print(
                        f"Rebar (18' sticks): {rebar:g}"
                    )

                elif reinforcements == "Wiremesh":
                    rolls = total_sf / 1200
                    sheets = total_sf / 140

                    print(
                        f"Wiremesh Rolls: {rolls:g}"
                    )
                    print(
                        f"Wiremesh Sheets: {sheets:g}"
                    )
            
            if total_cyds > 0:
                print(f"Total cyds: {total_cyds:g}")
            # Seal Coat Gallon Calculation
            if gallons is not None:
                if isinstance(gallons, tuple):
                    coat1 = (total_sf / 1000) * gallons[0]
                    coat2 = (total_sf / 1000) * gallons[1]

                    total_gallons = coat1 + coat2
                    coat_type = "Two Coat"

                else:
                    total_gallons = (total_sf / 1000) * gallons
                    coat_type = "One Coat"

                # Save gallon information
                for e in takeoffs[name]:
                    e["gallons"] = total_gallons
                    e["coat"] = coat_type

                print(f"{coat_type} Total Gallons: {total_gallons:g}")

            break

while True:
    print("\nTakeoff")
    print("==========================")
    print("1. Hot Rubberized CrackFill")
    print("2. Apply Seal Coat")
    print("3. Re-Stripe Existing Layout")
    print("4. Construct Asphalt paving")
    print("5. Construct Asphalt Over Base")
    print("6. Construct PCC Walkway")
    print("7. Earthwork")
    print("8. Converter")
    print("9. Summmary")
    print("10. Reset")
    print("11. EXIT")

    choice = input("\nSelection > ")


    if choice not in ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11"]:
        print("\nINVALID SELECTION, TRY AGAIN!")
        continue

    if choice in used_selections:
        print("\nYOU ALREADY SELECTED THIS")
        continue

    # Hot Rubberized CrackFill
    if choice == "1":
        used_selections.add(choice)
        crack = get_number("\nEnter ft every crack: ")

        enter_area(
            "Hot Rubberized CrackFill\n",
            crack=crack
        )

    # Apply Seal Coat
    elif choice == "2":
        used_selections.add(choice)
        print("\nSeal Coat Type")
        print("================")
        print("1. One Coat")
        print("2. Two Coat")

        coat_choice = input("\nSelection > ")

        if coat_choice == "1":
            used_selections.add(choice)
            rate = get_number(
                "\nEnter Gallons: "
            )

            enter_area(
                "Apply Seal Coat\n",
                gallons=rate
            )

        elif coat_choice == "2":
            used_selections.add(choice)
            rate1 = get_number(
                "\nEnter First Coat Gallons: "
            )

            rate2 = get_number(
                "Enter Second Coat Gallons: "
            )

            enter_area(
                "Apply Seal Coat\n",
                gallons=(rate1, rate2)
            )

        else:
            print("Invalid Selection")

    # Re-Stripe Existing Layout
    elif choice == "3":
        used_selections.add(choice)

        enter_buckets(
            "\nRe-Stripe Existing Layout\n"
        )

    elif choice == "4":
        used_selections.add(choice)
        asphalt = get_number("\nEnter inch of AC: ")

        enter_area(
            "Construct Asphalt Paving\n",
            asphalt=asphalt
        )

    elif choice == "5":
        used_selections.add(choice)
        asphalt = get_number("\nEnter inch of AC: ")
        base = get_number("Enter inch of BASE: ")

        enter_area(
            "Construct Asphalt Over Base\n",
            asphalt=asphalt,
            base=base
        )

    elif choice == "6":
        used_selections.add(choice)
        print("\nRebar or Wiremesh")
        print("================")
        print("1. Rebar")
        print("2. Wiremesh")

        pcc_choice = input("\nSelection > ")

        if pcc_choice == "1":
            used_selections.add(choice)
            concrete = get_number("\nEnter inch of PCC: ")

            enter_area(
                "Construct PCC Walkway\n",
                concrete=concrete,
                reinforcements="Rebar"
            
            )

        elif pcc_choice == "2":
            used_selections.add(choice)
            concrete = get_number("\nEnter inch of PCC: ")

            enter_area(
                "Construct PCC Walkway\n",
                concrete=concrete,
                reinforcements="Wiremesh"
            )

        else:
            print("Invalid Selection")
        
    elif choice == "7":
        used_selections.add(choice)
        dirt = get_number("\nEnter inch of Dirt: ")

        enter_area(
            "Earthwork\n",
            dirt=dirt

        )

    elif choice == "8":
        while True:
            print("\nFT / IN Converter")
            print("=================")
            print("1. Feet to Inches")
            print("2. Inches to Feet")
            print("3. Back")

            selection = input("\nSelection > ")

            if selection == "1":
                ft = get_number("\nEnter Feet: ")
                inches = ft * 12
                print(f"\n{ft:g} ft = {inches:g} in")

            elif selection == "2":
                inches = get_number("\nEnter Inches: ")
                ft = inches / 12
                print(f"\n{inches:g} in = {ft:g} ft")

            elif selection == "3":
                break

            else:
                print("\nINVALID SELECTION")

    # Exit Summary
    elif choice == "9":
        print("\n========== TAKEOFF SUMMARY ==========")

        for name, entries in takeoffs.items():

            if not entries:
                continue

            total_sf = 0
            total_lf = 0
            total_gal = 0
            total_buckets = 0
            total_atons = 0
            total_btons = 0
            total_yds = 0
            total_cyds = 0
            coat_type = ""
            reinforcements = ""
            markup = 1.05

            # Calculate totals
            for e in entries:

                if "area" in e:
                    total_sf += e["area"]

                if "lf" in e:
                    total_lf += e["lf"]

                if "gallons" in e:
                    total_gal = e["gallons"]
                    coat_type = e["coat"]

                if "buckets" in e:
                    total_buckets += e["buckets"]

                if "atons" in e:
                    total_atons += e["atons"]

                if "btons" in e:
                    total_btons += e["btons"]

                if "yds" in e:
                    total_yds += e["yds"]

                if "cyds" in e:
                    total_cyds += e["cyds"]

                if "reinforcements" in e:
                    reinforcements = e["reinforcements"]

            print("-------------------------")

            # Title
            if name == "Construct Asphalt Paving\n":

                inch = entries[0].get("asphalt_inch", 0)
                print(
                    f"\nConstruct {inch:g}\" Asphalt Paving".ljust(35)
                    + f"{total_sf:g} SF"
                )

            elif name == "Construct Asphalt Over Base\n":

                asphalt_inch = entries[0].get("asphalt_inch", 0)
                base_inch = entries[0].get("base_inch", 0)

                print(
                    f"\nConstruct {asphalt_inch:g}\" Asphalt Over {base_inch:g}\" Base".ljust(35)
                    + f"{total_sf:g} SF"
                )

            elif name == "Apply Seal Coat\n":

                coat_type = entries[0].get("coat", "")
                print(
                    f"\nApply {coat_type} Seal Coat".ljust(35)
                    + f"{total_sf:g} SF"
                )

            elif name == "Hot Rubberized CrackFill\n":

                crack_ft = entries[0].get("crack_ft", 0)
                print(
                    f"\nHot Rubberized CrackFill @ Every {crack_ft:g} FT"
                )

            elif name == "Construct PCC Walkway\n":

                inch = entries[0].get("concrete_inch", 0)
                print(
                    f"\nConstruct {inch:g}\" PCC Walkway".ljust(35)
                    + f"{total_sf:g} SF"
                )

            else:
                print(f"\n{name.strip()}")

            # Print every takeoff
            for e in entries:
                if "area" in e:
                    print(
                        f'{e["length"]:g} × {e["width"]:g} = '
                        f'{e["area"]:g} SF'
                    )   

            # Totals
            if total_sf > 0:
                print(f"\nTotal SF: {total_sf:g} SF")

            if total_lf > 0:
                print(f"Total LF: {total_lf:g} LF")

            if total_gal > 0:
                markup_gal = total_gal * markup
                print(
                    f"{coat_type} Total Gallons: "
                    f"{total_gal:g} ----> {markup_gal:g} gal"
                )

            if total_buckets > 0:
                print(f"Total Buckets: {total_buckets:g} BUC")

            if total_atons > 0:
                markup_atons = total_atons * markup
                print(
                    f"Total AC TNs: "
                    f"{total_atons:g} ----> {markup_atons:g} TNs"
                )

            if total_btons > 0:
                markup_btons = total_btons * markup
                print(
                    f"Total BASE TNs: "
                    f"{total_btons:g} ----> {markup_btons:g} TNs"
                )

            if total_yds > 0:
                markup_yds = total_yds * markup
                print(
                    f"Total PCC yds: "
                    f"{total_yds:g} ----> {markup_yds:g} yd"
                )

                if reinforcements == "Rebar":
                    rebar = (total_yds / 2) * 50 * 2 / 18
                    markup_rebar = rebar * markup

                    print(
                        f"Rebar: "
                        f"{rebar:g} ----> {markup_rebar:g} ea #4 Rebar"
                    )

                elif reinforcements == "Wiremesh":
                    rolls = total_sf / 1200
                    sheets = total_sf / 140

                    markup_rolls = rolls * markup
                    markup_sheets = sheets * markup

                    print(
                        f"Wiremesh Rolls: "
                        f"{rolls:g} ----> {markup_rolls:g} rolls"
                    )

                    print(
                        f"Wiremesh Sheets: "
                        f"{sheets:g} ----> {markup_sheets:g} shts"
                    )

            if total_cyds > 0:
                markup_cyds = total_cyds * markup
                print(
                    f"Total Dirt cyds: "
                    f"{total_cyds:g} ----> {markup_cyds:g} cy"
                )

        print("\n====================================")
        #print("Exiting...")
        #break

    elif choice == "10":

        confirm = input("\nReset all takeoffs? (Y/N): ").upper()

        if confirm == "Y":
            for key in takeoffs:
                takeoffs[key].clear()

            used_selections.clear()

            print("\nAll takeoffs have been reset.")

        else:
            print("\nReset cancelled.")

    elif choice == "11":

        print("\nExisting...\n")

        break