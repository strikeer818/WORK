from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins
from datetime import datetime
import math

BOLD = "\033[1m"
RESET = "\033[0m"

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
area_library = []

# ==========================================================
# CRACKFILL PRODUCT CALCULATIONS
# ==========================================================

def calculate_mastic_d(
    total_lf,
    crack_width,
    crack_depth,
    overband_width,
    overband_thickness
):

    crack_volume = (
        total_lf * 12 * crack_width * crack_depth
    )

    # Cubic inches of overband material
    overband_volume = (
        total_lf * 12 * overband_width * overband_thickness
    )

    total_volume = (
        crack_volume + overband_volume
    )

    # Convert cubic inches to gallons
    total_gallons = total_volume / 231

    return {
        "crack_volume": crack_volume,
        "overband_volume": overband_volume,
        "total_volume": total_volume,
        "total_gallons": total_gallons
    }


def calculate_elastoflex_670(
    total_lf,
    crack_width,
    crack_depth,
    overband_width,
    overband_thickness
):

    crack_volume = (
        total_lf * 12 * crack_width * crack_depth
    )

    # Cubic inches of overband material
    overband_volume = (
        total_lf * 12 * overband_width * overband_thickness
    )

    total_volume = (
        crack_volume + overband_volume
    )

    # Convert cubic inches to gallons
    total_gallons = total_volume / 231

    # Maxwell's calculator allows product density
    # to be used in lbs/gal.
    elastoflex_density = 10.43

    total_lbs = (
        total_gallons * elastoflex_density
    )

    return {
        "crack_volume": crack_volume,
        "overband_volume": overband_volume,
        "total_volume": total_volume,
        "total_gallons": total_gallons,
        "total_lbs": total_lbs
    }

def print_area_columns(entries, columns=4, indent=""):
    if not entries:
        return

    cell_width = 25

    for i in range(0, len(entries), columns):

        row_entries = entries[i:i + columns]

        row = ""

        for e in row_entries:

            text = (
                f'{e["length"]:g} × '
                f'{e["width"]:g} = '
                f'{e["area"]:g}'
            )

            row += f'{text:<{cell_width}}'

        print(indent + row.rstrip())

def print_deduction_columns(entries, columns=4, indent=""):
    if not entries:
        return

    cell_width = 25

    for i in range(0, len(entries), columns):

        row_entries = entries[i:i + columns]

        row = ""

        for e in row_entries:

            text = (
                f'<{e["deduction_length"]:g} × '
                f'{e["deduction_width"]:g}> = '
                f'{e["deduction"]:g}'
            )

            row += f'{text:<{cell_width}}'

        print(indent + row.rstrip())


def undo_last_area(name, start_index):
    current_entries = takeoffs[name][start_index:]

    # Find the most recent area entry
    for i in range(len(takeoffs[name]) - 1, start_index - 1, -1):

        if "area" in takeoffs[name][i]:

            removed = takeoffs[name].pop(i)

            print("\nLAST AREA UNDONE.")
            print(
                f'Removed: {removed["length"]:g} × '
                f'{removed["width"]:g} = '
                f'{removed["area"]:g} SF'
            )

            return True

    print("\nNO AREA TO UNDO.")
    return False

def undo_last_deduction(name, start_index):

    for i in range(len(takeoffs[name]) - 1, start_index - 1, -1):

        if "deduction" in takeoffs[name][i]:

            removed = takeoffs[name].pop(i)

            print("\nLAST DEDUCTION UNDONE.")
            print(
                f'Removed: '
                f'{removed["deduction_length"]:g} × '
                f'{removed["deduction_width"]:g} = '
                f'{removed["deduction"]:g} SF'
            )

            return True

    print("\nNO DEDUCTION TO UNDO.")
    return False

def save_area(
    source_name,
    areas,
    deductions=None
):
    area_library.append({
        "source": source_name.strip(),
        "areas": areas,
        "deductions": deductions or []
    })

def reuse_existing_areas(
    target_name,
    asphalt=None,
    base=None,
    concrete=None,
    dirt=None,
    crack=None,
    crack_width=None,
    crack_depth=None,
    overband_width=None,
    overband_thickness=None,
    product=None,
    box_size=None,
    gallons=None,
    reinforcements=None
):

    if not area_library:
        print("\nNO EXISTING AREA GROUPS AVAILABLE.")
        return False

    print("\nAVAILABLE AREA GROUPS")
    print("=====================")

    group_choices = {}

    for group_number, group in enumerate(area_library, start=1):

        source = group["source"]

        group_choices[group_number] = group

        total_area = sum(
            area["area"]
            for area in group["areas"]
        )

        total_deduction = sum(
            d["area"]
            for d in group.get("deductions", [])
        )

        net_area = max(
            total_area - total_deduction,
            0
        )

        print(
            f"\n{group_number}. "
            f"{source.upper()} "
            f"(NET: {net_area:g} SF)"
        )

        print("     Areas:")

        print_area_columns(
            group["areas"],
            columns=4,
            indent="       "
        )

        print("     --------------------------")
        print(
            f"{BOLD}     Total Areas: "
            f"{total_area:g} SF{RESET}"
        )
        print("     --------------------------")

        if group.get("deductions"):

            print("     Deductions:")

            deduction_entries = []

            for d in group.get("deductions", []):

                deduction_entries.append({
                    "deduction_length": d["length"],
                    "deduction_width": d["width"],
                    "deduction": d["area"]
                })

            print_deduction_columns(
                deduction_entries,
                columns=4,
                indent="       "
            )

            print("     --------------------------")
            print(
                f"{BOLD}     Total Deduction: "
                f"{total_deduction:g} SF{RESET}"
            )
            print("     --------------------------")

    print("\n  A. USE ALL GROUPS")
    print("  B. CANCEL")

    # ----------------------------------------------------------
    # SELECT GROUPS
    # ----------------------------------------------------------

    while True:

        selection = input(
            "\nSelect group(s) to reuse "
            "(ex. 1,3 or A): "
        ).upper().strip()

        if selection == "B":
            return False

        if selection == "A":

            selected_groups = list(
                area_library
            )

            break

        try:

            numbers = [
                int(x.strip())
                for x in selection.split(",")
            ]

            if not numbers:
                raise ValueError

            if any(
                number not in group_choices
                for number in numbers
            ):
                raise ValueError

            selected_groups = [
                group_choices[number]
                for number in numbers
            ]

            break

        except ValueError:

            print(
                "\nINVALID SELECTION."
                "\nExample: 1,3"
            )

    # ----------------------------------------------------------
    # COPY GROUPS
    # ----------------------------------------------------------

    total_reused_area = 0
    total_reused_deduction = 0
    total_reused_areas = 0
    total_reused_deductions = 0

    for group in selected_groups:

        # ======================================================
        # COPY AREAS
        # ======================================================

        for old_area in group["areas"]:

            length = old_area["length"]
            width = old_area["width"]
            area = old_area["area"]

            new_entry = {
                "length": length,
                "width": width,
                "area": area
            }

            # --------------------------------------------------
            # ASPHALT
            # --------------------------------------------------

            if asphalt is not None:

                new_entry["atons"] = (
                    (area / 9)
                    * 0.055
                    * asphalt
                )

                new_entry["asphalt_inch"] = asphalt

            # --------------------------------------------------
            # BASE
            # --------------------------------------------------

            if base is not None:

                new_entry["btons"] = (
                    (area / 9)
                    * 0.054
                    * base
                )

                new_entry["base_inch"] = base

            # --------------------------------------------------
            # CONCRETE
            # --------------------------------------------------

            if concrete is not None:

                new_entry["yds"] = (
                    area
                    * (concrete / 12)
                    / 27
                )

                new_entry["concrete_inch"] = concrete
                new_entry["reinforcements"] = reinforcements

            # --------------------------------------------------
            # EARTHWORK
            # --------------------------------------------------

            if dirt is not None:

                new_entry["cyds"] = (
                    area
                    * (dirt / 12)
                    / 27
                )

                new_entry["dirt_inch"] = dirt

            # --------------------------------------------------
            # CRACKFILL
            # --------------------------------------------------

            if crack is not None:

                new_entry["lf"] = (
                    (length / crack)
                    * width
                    * 2
                )

                new_entry["crack_ft"] = crack
                new_entry["crack_width"] = crack_width
                new_entry["crack_depth"] = crack_depth
                new_entry["overband_width"] = overband_width
                new_entry["overband_thickness"] = overband_thickness
                new_entry["product"] = product
                new_entry["box_size"] = box_size

            # --------------------------------------------------
            # SEAL COAT
            # --------------------------------------------------

            if gallons is not None:

                if isinstance(gallons, tuple):

                    coat1 = (
                        area / 1000
                    ) * gallons[0]

                    coat2 = (
                        area / 1000
                    ) * gallons[1]

                    total_gallons = (
                        coat1 + coat2
                    )

                    coat_type = "TWO COAT"

                else:

                    total_gallons = (
                        area / 1000
                    ) * gallons

                    coat_type = "ONE COAT"

                new_entry["gallons"] = total_gallons
                new_entry["coat"] = coat_type

            takeoffs[target_name].append(
                new_entry
            )

            total_reused_area += area
            total_reused_areas += 1

        # ======================================================
        # COPY DEDUCTIONS WITH THE GROUP
        # ======================================================

        for old_deduction in group.get("deductions", []):

            deduction_length = old_deduction["length"]
            deduction_width = old_deduction["width"]
            deduction_area = old_deduction["area"]

            deduction_entry = {
                "deduction_length": deduction_length,
                "deduction_width": deduction_width,
                "deduction": deduction_area
            }

            # CrackFill needs the crack spacing attached
            # to the deduction so it stays with the same group.
            if crack is not None:
                deduction_entry["crack_ft"] = crack
                deduction_entry["product"] = product
                deduction_entry["crack_width"] = crack_width
                deduction_entry["crack_depth"] = crack_depth
                deduction_entry["overband_width"] = overband_width
                deduction_entry["overband_thickness"] = overband_thickness

            takeoffs[target_name].append(
                deduction_entry
            )

            total_reused_deduction += deduction_area
            total_reused_deductions += 1

    # ----------------------------------------------------------
    # RESULTS
    # ----------------------------------------------------------

    net_reused_area = max(
        total_reused_area - total_reused_deduction,
        0
    )

    print(
        f"\n{len(selected_groups)} "
        f"group(s) reused."
    )

    print(
        f"{total_reused_areas} "
        f"area(s) reused."
    )

    print(
        f"{total_reused_deductions} "
        f"deduction(s) reused."
    )

    print(
        f"Gross Reused Area: "
        f"{total_reused_area:g} SF"
    )

    if total_reused_deduction > 0:

        print(
            f"Reused Deduction: "
            f"{total_reused_deduction:g} SF"
        )

        print(
            f"Net Reused Area: "
            f"{net_reused_area:g} SF"
        )

    else:

        print(
            f"Reused Area: "
            f"{total_reused_area:g} SF"
        )

    return True

# DON NOT DELETE DEF REUSE_EXISTING_AREAS MIGHT USE IT AGAIN
# def reuse_existing_areas(
#     target_name,
#     asphalt=None,
#     base=None,
#     concrete=None,
#     dirt=None,
#     crack=None,
#     crack_width=None,
#     crack_depth=None,
#     overband_width=None,
#     overband_thickness=None,
#     product=None,
#     box_size=None,
#     gallons=None,
#     reinforcements=None
# ):

#     if not area_library:
#         print("\nNO EXISTING AREA GROUPS AVAILABLE.")
#         return False

#     print("\nAVAILABLE AREA GROUPS")
#     print("=====================")

#     # ----------------------------------------------------------
#     # DISPLAY GROUPS
#     # ----------------------------------------------------------

#     group_choices = {}

#     for group_number, group in enumerate(area_library, start=1):

#         source = group["source"]

#         group_choices[group_number] = group

#         total_area = sum(
#             area["area"]
#             for area in group["areas"]
#         )

#         print(
#             f"\n{group_number}. "
#             f"{source.upper()} "
#             f"({total_area:g} SF)"
#         )

#         for area in group["areas"]:

#             print(
#                 f"     {area['length']:g} × "
#                 f"{area['width']:g} = "
#                 f"{area['area']:g} SF"
#             )

#         # Show deductions if there are any
#         if group["deductions"]:

#             total_deduction = sum(
#                 d["area"]
#                 for d in group["deductions"]
#             )

#             print(
#                 f"     Deductions: "
#                 f"{total_deduction:g} SF"
#             )

#     print("\n  A. USE ALL GROUPS")
#     print("  B. CANCEL")

#     # ----------------------------------------------------------
#     # SELECT GROUPS
#     # ----------------------------------------------------------

#     while True:

#         selection = input(
#             "\nSelect group(s) to reuse "
#             "(ex. 1,3 or A): "
#         ).upper().strip()

#         if selection == "B":
#             return False

#         if selection == "A":

#             selected_groups = list(
#                 area_library
#             )

#             break

#         try:

#             numbers = [
#                 int(x.strip())
#                 for x in selection.split(",")
#             ]

#             if not numbers:
#                 raise ValueError

#             if any(
#                 number not in group_choices
#                 for number in numbers
#             ):
#                 raise ValueError

#             selected_groups = [
#                 group_choices[number]
#                 for number in numbers
#             ]

#             break

#         except ValueError:

#             print(
#                 "\nINVALID SELECTION."
#                 "\nExample: 1,3"
#             )

#     # ----------------------------------------------------------
#     # COPY ENTIRE GROUPS
#     # ----------------------------------------------------------

#     total_reused_area = 0
#     total_reused_areas = 0

#     for group in selected_groups:

#         for old_area in group["areas"]:

#             length = old_area["length"]
#             width = old_area["width"]
#             area = old_area["area"]

#             new_entry = {
#                 "length": length,
#                 "width": width,
#                 "area": area
#             }

#             # --------------------------------------------------
#             # ASPHALT
#             # --------------------------------------------------

#             if asphalt is not None:

#                 new_entry["atons"] = (
#                     (area / 9)
#                     * 0.055
#                     * asphalt
#                 )

#                 new_entry["asphalt_inch"] = asphalt

#             # --------------------------------------------------
#             # BASE
#             # --------------------------------------------------

#             if base is not None:

#                 new_entry["btons"] = (
#                     (area / 9)
#                     * 0.054
#                     * base
#                 )

#                 new_entry["base_inch"] = base

#             # --------------------------------------------------
#             # CONCRETE
#             # --------------------------------------------------

#             if concrete is not None:

#                 new_entry["yds"] = (
#                     area
#                     * (concrete / 12)
#                     / 27
#                 )

#                 new_entry["concrete_inch"] = concrete
#                 new_entry["reinforcements"] = reinforcements

#             # --------------------------------------------------
#             # EARTHWORK
#             # --------------------------------------------------

#             if dirt is not None:

#                 new_entry["cyds"] = (
#                     area
#                     * (dirt / 12)
#                     / 27
#                 )

#                 new_entry["dirt_inch"] = dirt

#             # --------------------------------------------------
#             # CRACKFILL
#             # --------------------------------------------------

#             if crack is not None:

#                 new_entry["lf"] = (
#                     (length / crack)
#                     * width
#                     * 2
#                 )

#                 new_entry["crack_ft"] = crack
#                 new_entry["crack_width"] = crack_width
#                 new_entry["crack_depth"] = crack_depth
#                 new_entry["overband_width"] = overband_width
#                 new_entry["overband_thickness"] = overband_thickness
#                 new_entry["product"] = product
#                 new_entry["box_size"] = box_size

#             # --------------------------------------------------
#             # SEAL COAT
#             # --------------------------------------------------

#             if gallons is not None:
#                 if isinstance(gallons, tuple):

#                     coat1 = (
#                         area / 1000
#                     ) * gallons[0]

#                     coat2 = (
#                         area / 1000
#                     ) * gallons[1]

#                     total_gallons = (
#                         coat1 + coat2
#                     )

#                     coat_type = "TWO COAT"

#                 else:

#                     total_gallons = (
#                         area / 1000
#                     ) * gallons

#                     coat_type = "ONE COAT"

#                 new_entry["gallons"] = total_gallons
#                 new_entry["coat"] = coat_type

#             takeoffs[target_name].append(
#                 new_entry
#             )

#             total_reused_area += area
#             total_reused_areas += 1

#     print(
#         f"\n{len(selected_groups)} "
#         f"group(s) reused."
#     )

#     print(
#         f"{total_reused_areas} "
#         f"area(s) reused."
#     )

#     print(
#         f"Reused Area: "
#         f"{total_reused_area:g} SF"
#     )

#     return True


def finish_takeoff(
    name,
    start_index,
    crack=None,
    gallons=None,
    reinforcements=None,
    reused=False
):
    print("\n-------------------------")
    if reused:
        deduction = sum(
            e["deduction"]
            for e in takeoffs[name][start_index:]
            if "deduction" in e
        )

    else:
        while True:
            deduct = input(
                "Add Deduction Area? (Y/N): "
            ).upper()

            if deduct in ("Y", "N"):
                break

            print(
                "\nINVALID SELECTION, "
                "PLEASE ENTER Y OR N"
            )

        if deduct == "Y":

            deduction = DSF(
                name,
                crack_ft=crack,
                start_index=start_index,
                product=product,
                crack_width=crack_width,
                crack_depth=crack_depth,
                overband_width=overband_width,
                overband_thickness=overband_thickness
            )

        else:

            deduction = 0

    total_sf = 0
    total_lf = 0
    total_atons = 0
    total_btons = 0
    total_yds = 0
    total_cyds = 0

    for e in takeoffs[name][start_index:]:

        if "area" in e:
            total_sf += e["area"]

        if "lf" in e:
            total_lf += e["lf"]

        if "atons" in e:
            total_atons += e["atons"]

        if "btons" in e:
            total_btons += e["btons"]

        if "yds" in e:
            total_yds += e["yds"]

        if "cyds" in e:
            total_cyds += e["cyds"]

    total_sf -= deduction

    print(f"\nTotal SF: {total_sf:g}")

    if total_lf > 0:
        print(f"Total LF: {total_lf:g}")

    if total_atons > 0:
        print(f"\nTotal TNs: {total_atons:g}")

    if total_btons > 0:
        print(f"\nTotal BASE TNs: {total_btons:g}")

    if total_yds > 0:
        print(f"\nTotal PCC YDS: {total_yds:g}")

    if total_cyds > 0:
        print(
            f"\nTotal Dirt CYDS: "
            f"{total_cyds:g}"
        )

    if gallons is not None:

        if isinstance(gallons, tuple):

            coat1 = (
                total_sf / 1000
            ) * gallons[0]

            coat2 = (
                total_sf / 1000
            ) * gallons[1]

            total_gallons = coat1 + coat2
            coat_type = "TWO COAT"

        else:

            total_gallons = (
                total_sf / 1000
            ) * gallons

            coat_type = "ONE COAT"

        print(
            f"{coat_type} Total Gallons: "
            f"{total_gallons:g}"
        )

    return deduction


def export_to_excel():

    # ==========================================================
    # PROJECT INFORMATION
    # ==========================================================

    project_name = input(
        "\nEnter Project Name: "
    ).strip()

    project_location = input(
        "Enter Project Location: "
    ).strip()

    filename = input(
        "Enter Excel File Name: "
    ).strip()

    if not filename:
        filename = "Takeoff_Summary.xlsx"

    if not filename.lower().endswith(".xlsx"):
        filename += ".xlsx"

    # ==========================================================
    # CREATE WORKBOOK
    # ==========================================================

    wb = Workbook()
    ws = wb.active
    ws.title = "Takeoff Summary"

    # ==========================================================
    # COLORS
    # ==========================================================

    dark_blue = "1F4E78"
    medium_blue = "5B9BD5"
    light_blue = "D9EAF7"
    light_gray = "E7E6E6"
    light_red = "F4CCCC"
    green = "C6E0B4"
    white = "FFFFFF"
    black = "000000"

    thin = Side(
        style="thin",
        color="B7B7B7"
    )

    border = Border(
        bottom=thin
    )

    # ==========================================================
    # COLUMN WIDTHS
    # ==========================================================

    ws.column_dimensions["A"].width = 5
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 12
    ws.column_dimensions["E"].width = 14
    ws.column_dimensions["F"].width = 5

    # ==========================================================
    # TITLE
    # ==========================================================

    ws.merge_cells("A1:F1")

    ws["A1"] = "TAKEOFF SUMMARY"

    ws["A1"].font = Font(
        bold=True,
        size=18,
        color=white
    )

    ws["A1"].fill = PatternFill(
        "solid",
        fgColor=dark_blue
    )

    ws["A1"].alignment = Alignment(
        horizontal="center",
        vertical="center"
    )

    ws.row_dimensions[1].height = 30

    # ==========================================================
    # PROJECT INFORMATION
    # ==========================================================

    ws.merge_cells("A3:F3")

    ws["A3"] = f"PROJECT: {project_name}"

    ws["A3"].font = Font(
        bold=True,
        size=11
    )

    ws.merge_cells("A4:F4")

    ws["A4"] = f"LOCATION: {project_location}"

    ws["A4"].font = Font(
        bold=True,
        size=11
    )

    ws.merge_cells("A5:F5")

    ws["A5"] = (
        "DATE: "
        + datetime.now().strftime("%m/%d/%Y")
    )

    ws["A5"].font = Font(
        bold=True,
        size=11
    )

    row = 7

    # ==========================================================
    # EACH TAKEOFF
    # ==========================================================

    for name, entries in takeoffs.items():

        if not entries:
            continue

        # ------------------------------------------------------
        # TOTALS
        # ------------------------------------------------------

        gross_sf = sum(
            e["area"]
            for e in entries
            if "area" in e
        )

        deduction = sum(
            e["deduction"]
            for e in entries
            if "deduction" in e
        )

        total_sf = max(
            gross_sf - deduction,
            0
        )

        total_lf = sum(
            e["lf"]
            for e in entries
            if "lf" in e
        )

        total_atons = sum(
            e["atons"]
            for e in entries
            if "atons" in e
        )

        total_btons = sum(
            e["btons"]
            for e in entries
            if "btons" in e
        )

        total_yds = sum(
            e["yds"]
            for e in entries
            if "yds" in e
        )

        total_cyds = sum(
            e["cyds"]
            for e in entries
            if "cyds" in e
        )

        total_buckets = sum(
            e["buckets"]
            for e in entries
            if "buckets" in e
        )

        total_gal = 0
        coat_type = ""

        for e in entries:

            if "gallons" in e:

                total_gal = e["gallons"]
                coat_type = e.get(
                    "coat",
                    ""
                )

        # ------------------------------------------------------
        # TITLE
        # ------------------------------------------------------

        if name == "Construct Asphalt Paving\n":

            inch = entries[0].get(
                "asphalt_inch",
                0
            )

            title = (
                f'CONSTRUCT {inch:g}" '
                f'ASPHALT PAVING'
            )

        elif name == "Construct Asphalt Over Base\n":

            asphalt_inch = entries[0].get(
                "asphalt_inch",
                0
            )

            base_inch = entries[0].get(
                "base_inch",
                0
            )

            title = (
                f'CONSTRUCT {asphalt_inch:g}" '
                f'ASPHALT OVER {base_inch:g}" BASE'
            )

        elif name == "Apply Seal Coat\n":

            title = (
                f"APPLY {coat_type.upper()} "
                f"SEAL COAT"
            )

        elif name == "Hot Rubberized CrackFill\n":

            crack_ft = entries[0].get(
                "crack_ft",
                0
            )

            title = (
                f"HOT RUBBERIZED CRACKFILL "
                f"@ EVERY {crack_ft:g} FT"
            )

        elif name == "Construct PCC Walkway\n":

            inch = entries[0].get(
                "concrete_inch",
                0
            )

            title = (
                f'CONSTRUCT {inch:g}" '
                f'PCC WALKWAY'
            )

        else:

            title = name.strip().upper()

        # ------------------------------------------------------
        # SECTION HEADER
        # ------------------------------------------------------

        ws.merge_cells(
            start_row=row,
            start_column=1,
            end_row=row,
            end_column=5
        )

        ws.cell(
            row=row,
            column=1,
            value=title
        )

        ws.cell(
            row=row,
            column=1
        ).font = Font(
            bold=True,
            size=11
        )

        ws.cell(
            row=row,
            column=1
        ).fill = PatternFill(
            "solid",
            fgColor=light_blue
        )

        # Total SF on right
        ws.cell(
            row=row,
            column=5,
            value=total_sf
        )

        ws.cell(
            row=row,
            column=5
        ).number_format = '#,##0.## "SF"'

        ws.cell(
            row=row,
            column=5
        ).font = Font(
            bold=True,
            size=11
        )

        ws.cell(
            row=row,
            column=5
        ).alignment = Alignment(
            horizontal="right"
        )

        row += 2

        # ------------------------------------------------------
        # AREA HEADER
        # ------------------------------------------------------

        ws.cell(
            row=row,
            column=2,
            value="AREA"
        )

        ws.cell(
            row=row,
            column=3,
            value="LENGTH"
        )

        ws.cell(
            row=row,
            column=4,
            value="WIDTH"
        )

        ws.cell(
            row=row,
            column=5,
            value="SF"
        )

        for col in range(2, 6):

            cell = ws.cell(
                row=row,
                column=col
            )

            cell.font = Font(
                bold=True
            )

            cell.fill = PatternFill(
                "solid",
                fgColor=light_gray
            )

            cell.alignment = Alignment(
                horizontal="center"
            )

        row += 1

        # ------------------------------------------------------
        # AREA ENTRIES
        # ------------------------------------------------------

        for e in entries:

            if "area" not in e:
                continue

            ws.cell(
                row=row,
                column=3,
                value=e["length"]
            )

            ws.cell(
                row=row,
                column=4,
                value=e["width"]
            )

            ws.cell(
                row=row,
                column=5,
                value=e["area"]
            )

            for col in range(3, 6):

                ws.cell(
                    row=row,
                    column=col
                ).number_format = '#,##0.##'

                ws.cell(
                    row=row,
                    column=col
                ).alignment = Alignment(
                    horizontal="right"
                )

            row += 1

        # ------------------------------------------------------
        # DEDUCTION AREAS
        # ------------------------------------------------------

        if deduction > 0:

            row += 1

            ws.merge_cells(
                start_row=row,
                start_column=2,
                end_row=row,
                end_column=5
            )

            ws.cell(
                row=row,
                column=2,
                value="DEDUCTION AREAS"
            )

            ws.cell(
                row=row,
                column=2
            ).font = Font(
                bold=True,
                color="9C0006"
            )

            ws.cell(
                row=row,
                column=2
            ).fill = PatternFill(
                "solid",
                fgColor=light_red
            )

            row += 1

            for e in entries:

                if "deduction" not in e:
                    continue

                ws.cell(
                    row=row,
                    column=3,
                    value=e["deduction_length"]
                )

                ws.cell(
                    row=row,
                    column=4,
                    value=e["deduction_width"]
                )

                ws.cell(
                    row=row,
                    column=5,
                    value=-e["deduction"]
                )

                for col in range(3, 6):

                    cell = ws.cell(
                        row=row,
                        column=col
                    )

                    cell.number_format = (
                        '#,##0.##'
                    )

                    cell.font = Font(
                        color="9C0006"
                    )

                    cell.alignment = Alignment(
                        horizontal="right"
                    )

                row += 1

        # ------------------------------------------------------
        # GROSS / DEDUCTION / TOTAL
        # ------------------------------------------------------

        row += 1

        summary = [
            ("GROSS AREA", gross_sf, 'SF'),
            ("DEDUCTION AREA", -deduction, 'SF'),
            ("TOTAL SF", total_sf, 'SF')
        ]

        for label, value, unit in summary:

            ws.cell(
                row=row,
                column=4,
                value=label
            )

            ws.cell(
                row=row,
                column=5,
                value=value
            )

            ws.cell(
                row=row,
                column=5
            ).number_format = (
                '#,##0.## "SF"'
            )

            ws.cell(
                row=row,
                column=4
            ).font = Font(
                bold=True
            )

            ws.cell(
                row=row,
                column=5
            ).font = Font(
                bold=True
            )

            ws.cell(
                row=row,
                column=4
            ).alignment = Alignment(
                horizontal="right"
            )

            ws.cell(
                row=row,
                column=5
            ).alignment = Alignment(
                horizontal="right"
            )

            if label == "TOTAL SF":

                ws.cell(
                    row=row,
                    column=4
                ).fill = PatternFill(
                    "solid",
                    fgColor=green
                )

                ws.cell(
                    row=row,
                    column=5
                ).fill = PatternFill(
                    "solid",
                    fgColor=green
                )

            row += 1

        # ------------------------------------------------------
        # GALLONS
        # ------------------------------------------------------

        if total_gal > 0:

            row += 1

            ws.cell(
                row=row,
                column=4,
                value=(
                    f"{coat_type.upper()} "
                    f"TOTAL GALLONS"
                )
            )

            ws.cell(
                row=row,
                column=5,
                value=total_gal
            )

            ws.cell(
                row=row,
                column=5
            ).number_format = (
                '#,##0.00'
            )

            ws.cell(
                row=row,
                column=4
            ).font = Font(
                bold=True
            )

            ws.cell(
                row=row,
                column=5
            ).font = Font(
                bold=True
            )

            row += 1

            markup_gal = total_gal * 1.05

            ws.cell(
                row=row,
                column=4,
                value="WITH 5% MARKUP"
            )

            ws.cell(
                row=row,
                column=5,
                value=markup_gal
            )

            ws.cell(
                row=row,
                column=5
            ).number_format = (
                '#,##0.00 "GAL"'
            )

            ws.cell(
                row=row,
                column=4
            ).font = Font(
                bold=True
            )

            ws.cell(
                row=row,
                column=5
            ).font = Font(
                bold=True
            )

            row += 1

        # ------------------------------------------------------
        # OTHER TOTALS
        # ------------------------------------------------------

        if total_lf > 0:

            row += 1

            ws.cell(
                row=row,
                column=4,
                value="TOTAL LF"
            )

            ws.cell(
                row=row,
                column=5,
                value=total_lf
            )

            ws.cell(
                row=row,
                column=5
            ).number_format = (
                '#,##0.## "LF"'
            )

            row += 1

        if total_buckets > 0:

            row += 1

            ws.cell(
                row=row,
                column=4,
                value="TOTAL BUCKETS"
            )

            ws.cell(
                row=row,
                column=5,
                value=total_buckets
            )

            ws.cell(
                row=row,
                column=5
            ).number_format = (
                '#,##0.## "BUC"'
            )

            row += 1

        if total_atons > 0:

            row += 1

            ws.cell(
                row=row,
                column=4,
                value="TOTAL AC TN"
            )

            ws.cell(
                row=row,
                column=5,
                value=total_atons
            )

            ws.cell(
                row=row,
                column=5
            ).number_format = (
                '#,##0.## "TN"'
            )

            row += 1

            markup = total_atons * 1.05

            ws.cell(
                row=row,
                column=4,
                value="WITH 5% MARKUP"
            )

            ws.cell(
                row=row,
                column=5,
                value=markup
            )

            ws.cell(
                row=row,
                column=5
            ).number_format = (
                '#,##0.## "TN"'
            )

            row += 1

        if total_btons > 0:

            row += 1

            ws.cell(
                row=row,
                column=4,
                value="TOTAL BASE TN"
            )

            ws.cell(
                row=row,
                column=5,
                value=total_btons
            )

            ws.cell(
                row=row,
                column=5
            ).number_format = (
                '#,##0.## "TN"'
            )

            row += 1

        if total_yds > 0:

            row += 1

            ws.cell(
                row=row,
                column=4,
                value="TOTAL PCC YDS"
            )

            ws.cell(
                row=row,
                column=5,
                value=total_yds
            )

            ws.cell(
                row=row,
                column=5
            ).number_format = (
                '#,##0.## "YDS"'
            )

            row += 1

        if total_cyds > 0:

            row += 1

            ws.cell(
                row=row,
                column=4,
                value="TOTAL DIRT CY"
            )

            ws.cell(
                row=row,
                column=5,
                value=total_cyds
            )

            ws.cell(
                row=row,
                column=5
            ).number_format = (
                '#,##0.## "CY"'
            )

            row += 1

        # Space before next takeoff
        row += 3

    # ==========================================================
    # GENERAL FORMATTING
    # ==========================================================

    for row_cells in ws.iter_rows():

        for cell in row_cells:

            cell.font = Font(
                name="Arial",
                size=10,
                bold=cell.font.bold,
                color=cell.font.color
                if cell.font.color
                else black
            )

    ws.sheet_view.showGridLines = False

    ws.freeze_panes = "A7"

    # ==========================================================
    # PRINT SETTINGS
    # ==========================================================

    ws.page_setup.orientation = "portrait"

    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0

    ws.sheet_properties.pageSetUpPr.fitToPage = True

    ws.page_margins = PageMargins(
        left=0.25,
        right=0.25,
        top=0.5,
        bottom=0.5,
        header=0.2,
        footer=0.2
    )

    # ==========================================================
    # SAVE
    # ==========================================================

    wb.save(filename)

    print(
        f"\nExcel file successfully created:"
        f"\n{filename}"
    )

def SF(length, width):
    return length * width

def DSF(
        name,
        crack_ft=None,
        start_index=0,
        product=None,
        crack_width=None,
        crack_depth=None,
        overband_width=None,
        overband_thickness=None
    ):


    while True:

        length = get_number("\nEnter Length: ")
        width = get_number("Enter Width: ")

        area = SF(length, width)

        entry = {
            "deduction_length": length,
            "deduction_width": width,
            "deduction": area
        }

        if crack_ft is not None:
            entry["crack_ft"] = crack_ft
            entry["product"] = product
            entry["crack_width"] = crack_width
            entry["crack_depth"] = crack_depth
            entry["overband_width"] = overband_width
            entry["overband_thickness"] = overband_thickness

        takeoffs[name].append(entry)

        # ------------------------------------------------------
        # RECALCULATE FROM ACTUAL ENTRIES
        # ------------------------------------------------------

        deduction_entries = [
            e for e in takeoffs[name][start_index:]
            if "deduction" in e
        ]

        deduction = sum(
            e["deduction"]
            for e in deduction_entries
        )

        print("\nCurrent Deduction Areas:")

        deduction_entries = [
            e for e in takeoffs[name][start_index:]
            if "deduction" in e
        ]

        print_deduction_columns(
            deduction_entries,
            columns=4,
            indent="    "
)

        # items_per_row = 4

        # for i in range(
        #     0,
        #     len(deduction_entries),
        #     items_per_row
        # ):

        #     row_entries = deduction_entries[
        #         i:i + items_per_row
        #     ]

        #     output = []

        #     for e in row_entries:

        #         output.append(
        #             f'<{e["deduction_length"]:g} × '
        #             f'{e["deduction_width"]:g}> = '
        #             f'{e["deduction"]:g}'
        #         )

        #     print("     ".join(output))

        print("\n-------------------------")
        print(f"Total Deduction: {deduction:g} SF")
        print("-------------------------\n")

        while True:

            another = input(
                "Add Another Deduction Area? (Y/N/U): "
            ).upper()

            if another in ("Y", "N", "U"):
                break

            print(
                "\nINVALID SELECTION, "
                "PLEASE ENTER Y, N OR U"
            )

        # ------------------------------------------------------
        # UNDO
        # ------------------------------------------------------

        if another == "U":

            undone = undo_last_deduction(
                name,
                start_index
            )

            if undone:

                # Recalculate AFTER undo
                deduction = sum(
                    e["deduction"]
                    for e in takeoffs[name][start_index:]
                    if "deduction" in e
                )

                print(
                    f"\nUpdated Total Deduction: "
                    f"{deduction:g} SF"
                )

            continue

        # ------------------------------------------------------
        # FINISH
        # ------------------------------------------------------

        if another == "N":

            # Final calculation from actual entries
            deduction = sum(
                e["deduction"]
                for e in takeoffs[name][start_index:]
                if "deduction" in e
            )

            return deduction

def get_total_area(name, start_index=0):
    total_area = 0

    for e in takeoffs[name][start_index:]:
        if "area" in e:
            total_area += e["area"]

    return total_area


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
        value = input(prompt).strip()
        try:
            # Allow basic math expressions
            result = eval(
                value,
                {"__builtins__": None},
                {}
            )

            return float(result)

        except (ValueError, TypeError, SyntaxError, ZeroDivisionError):
            print(
                "Please enter a number or basic math expression "
                "(example: 298 / 2)."
            )

def enter_area(
        name, 
        crack=None, 
        gallons=None, 
        buckets=None, 
        asphalt=None, 
        base=None, 
        concrete=None, 
        dirt=None, 
        reinforcements=None,
        crack_width=None,
        crack_depth=None,
        overband_width=None,
        overband_thickness=None,
        product=None,
        box_size=None,
    ):

    start_index = len(takeoffs[name])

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

            # Store crack sealant dimensions
            entry["crack_width"] = crack_width
            entry["crack_depth"] = crack_depth
            entry["overband_width"] = overband_width
            entry["overband_thickness"] = overband_thickness
            entry["product"] = product
            entry["box_size"] = box_size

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

        # save_area(
        #     name,
        #     length,
        #     width,
        #     area
        # )


        print("\nCurrent Areas:")

        area_entries = [
            e for e in takeoffs[name][start_index:]
            if "area" in e
        ]

        print_area_columns(
            area_entries,
            columns=4,
            indent="    "
)

        # area_entries = [
        #     e for e in takeoffs[name] [start_index:]
        #     if "area" in e
        # ]

        # item_per_row = 4

        # for i in range(0, len(area_entries), item_per_row):

        #     row_entries = area_entries[
        #         i:i + item_per_row
        #     ]

        #     output = []

        #     for e in row_entries:
        #         if "lf" in e:
        #             text = (
        #                 f'{e["length"]:g} × {e["width"]:g} = '
        #                 f'{e["area"]:g}     '
        #                 #f'{e["lf"]:g} LF'
        #             )
        #         else:
        #             if "atons" in e:
        #                 text = (
        #                     f'{e["length"]:g} × {e["width"]:g} = '
        #                     f'{e["area"]:g}     '
        #                     #f'{e["atons"]:g} TN'
        #                 )
        #             elif "btons" in e:
        #                 text = (
        #                     f'{e["length"]:g} × {e["width"]:g} = '
        #                     f'{e["area"]:g}     '
        #                     #f'{e["btons"]:g} TN'
        #                 )

        #             elif "yds" in e:
        #                 text = (
        #                     f'{e["length"]:g} × {e["width"]:g} = '
        #                     f'{e["area"]:g}     '
        #                     #f'{e["yds"]:g} YDS'
        #                 )
                    
        #             elif "cyds" in e:
        #                 text = (
        #                     f'{e["length"]:g} × {e["width"]:g} = '
        #                     f'{e["area"]:g}     '
        #                     #f'{e["cyds"]:g} CY'
        #                 )

        #             else:
        #                 text = (
        #                     f'{e["length"]:g} × {e["width"]:g} = '
        #                     f'{e["area"]:g} '
        #                 )

        #         output.append(text)

        #     print("          ".join(output))

        total_area = get_total_area(name, start_index)
        print("\n-------------------------")
        print(f"Total Area: {total_area:g} SF")
        print("-------------------------\n")

        while True:
            again = input("\nAdd Another Area? (Y/N/U): ").upper()
        
            if again in ("Y", "N", "U"):
                break
        
            print(
                "\nINVALID SELECTION, "
                "PLEASE ENTER Y OR N"
            )
        
        if again == "U":
            undo_last_area(
                name,
                start_index
            )

            continue
        
        if again == "N":
        
            #print("\n-------------------------")
            deduction = 0
        
            while True:
                deduct = input(
                    "Add Deduction Area? (Y/N/U): ").upper()
        
                if deduct in ("Y", "N", "U"):
                    break
        
                print(
                    "\nINVALID SELECTION, "
                    "PLEASE ENTER Y OR N"
                )

            if deduct == "Y":
                deduction = DSF(
                    name,
                    crack_ft=crack,
                    start_index=start_index,
                    product=product,
                    crack_width=crack_width,
                    crack_depth=crack_depth,
                    overband_width=overband_width,
                    overband_thickness=overband_thickness
                )
            else:
                deduction = 0


            # ------------------------------------------------------
            # SAVE COMPLETE AREA GROUP FOR REUSE
            # ------------------------------------------------------

            areas_to_save = []

            for e in takeoffs[name][start_index:]:

                if "area" in e:

                    areas_to_save.append({
                        "length": e["length"],
                        "width": e["width"],
                        "area": e["area"]
                    })

            deductions_to_save = []

            for e in takeoffs[name][start_index:]:

                if "deduction" in e:

                    deductions_to_save.append({
                        "length": e["deduction_length"],
                        "width": e["deduction_width"],
                        "area": e["deduction"]
                    })

            save_area(
                name,
                areas_to_save,
                deductions_to_save
            )
                    
            total_sf = 0
            total_lf = 0
            total_atons = 0
            total_btons = 0
            total_yds = 0
            total_cyds = 0

            for e in takeoffs[name][start_index:]:
                if "area" in e:
                    total_sf += e["area"]

                if "lf" in e:
                    total_lf += e["lf"]

                if "atons" in e:
                    total_atons += e["atons"]

                if "btons" in e:
                    total_btons += e["btons"]

                if "yds" in e:
                    total_yds += e["yds"]

                if "cyds" in e:
                    total_cyds += e["cyds"]

            total_sf -= deduction

            print(f"\nTotal SF: {total_sf:g}")

            if total_lf > 0:
                print(f"Total LF: {total_lf:g}")

            if total_atons > 0:
                print(f"\nTotal TNs: {total_atons:g}")

            if total_btons > 0:
                print(f"\nTotal TNs: {total_btons:g}")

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
                    coat_type = "TWO COAT"

                else:
                    total_gallons = (total_sf / 1000) * gallons
                    coat_type = "ONE COAT"

                # Save gallon information
                for e in takeoffs[name][start_index:]:
                    e["gallons"] = total_gallons
                    e["coat"] = coat_type

                print(f"{coat_type} Total Gallons: {total_gallons:g}")

            break


while True:
    print("""\n
 ███████████           █████                           ██████     ██████ 
░█░░░███░░░█          ░░███                           ███░░███   ███░░███
░   ░███  ░   ██████   ░███ █████  ██████   ██████   ░███ ░░░   ░███ ░░░ 
    ░███     ░░░░░███  ░███░░███  ███░░███ ███░░███ ███████    ███████   
    ░███      ███████  ░██████░  ░███████ ░███ ░███░░░███░    ░░░███░    
    ░███     ███░░███  ░███░░███ ░███░░░  ░███ ░███  ░███       ░███     
    █████   ░░████████ ████ █████░░██████ ░░██████   █████      █████    
   ░░░░░     ░░░░░░░░ ░░░░ ░░░░░  ░░░░░░   ░░░░░░   ░░░░░      ░░░░░                                                                                                   
    """)
    print("=========================================================================")
    print("1. Hot Rubberized CrackFill")
    print("2. Apply Seal Coat")
    print("3. Re-Stripe Existing Layout")
    print("4. Construct Asphalt Paving")
    print("5. Construct Asphalt Over Base")
    print("6. Construct PCC Walkway")
    print("7. Earthwork")
    print("8. Converter")
    print("9. Summary")
    print("10. Export to Excel")
    print("11. Reset")
    print("12. EXIT")

    choice = input("\nSelection > ")


    if choice not in ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]:
        print("\nINVALID SELECTION, TRY AGAIN!")
        continue

    #ADD WHERE THEY CANT SELECT THE SAME ANYMORE
    #if choice in used_selections:
    #    print("\nYOU ALREADY SELECTED THIS")
    #    continue

    # Hot Rubberized CrackFill
    #if choice == "1":
    #    used_selections.add(choice)
    #    crack = get_number("\nEnter ft every crack: ")
    #
    #    enter_area(
    #        "Hot Rubberized CrackFill\n",
    #        crack=crack
    #    )

    #if choice == "1":
    #    used_selections.add(choice)

    #    crack = get_number("\nEnter ft every crack: ")

    #    print("\nCRACK SEALANT PRODUCT")
    #    print("====================")
    #    print("1. Mastic D")
    #    print("2. Elasoflex 670")

    #    while True:
    #        product_choice = input("\nSelection > ")

    #        if product_choice == "1":
    #            product = "Mastic D"
    #            box_size = 31
    #            break

    #        elif product_choice == "2":
    #            product = "Elasoflex 670"
    #            box_size = 21
    #            break

    #        else:
    #            print("\nINVALID SELECTION, TRY AGAIN!")

    #    print("\nCRACK SEALANT CALCULATION")
    #    print("=========================")

    #    crack_width = get_number(
    #        'Crack Width (in): '
    #    )

    #    crack_depth = get_number(
    #        'Crack Depth (in): '
    #    )

    #    overband_width = get_number(
    #        'Overband Width (in): '
    #    )

    #    overband_thickness = get_number(
    #        'Overband Thickness (in): '
    #    )

    #    enter_area(
    #        "Hot Rubberized CrackFill\n",
    #        crack=crack,
    #        crack_width=crack_width,
    #        crack_depth=crack_depth,
    #        overband_width=overband_width,
    #        overband_thickness=overband_thickness,
    #        product=product,
    #        box_size=box_size
    #    )

    elif choice == "1":

        used_selections.add(choice)

        crack = get_number(
            "\nEnter ft every crack: "
        )

        print("\nCRACK SEALANT PRODUCT")
        print("====================")
        print("1. Mastic D")
        print("2. Elasoflex 670")

        while True:

            product_choice = input(
                "\nSelection > "
            )

            if product_choice == "1":

                product = "Mastic D"
                box_size = 31
                break

            elif product_choice == "2":

                product = "Elasoflex 670"
                box_size = 21
                break

            else:

                print(
                    "\nINVALID SELECTION, TRY AGAIN!"
                )

        print("\nCRACK SEALANT CALCULATION")
        print("=========================")

        crack_width = get_number(
            "Crack Width (in): "
        )

        crack_depth = get_number(
            "Crack Depth (in): "
        )

        overband_width = get_number(
            "Overband Width (in): "
        )

        overband_thickness = get_number(
            "Overband Thickness (in): "
        )

        reused = False

        if area_library:

            while True:

                reuse_choice = input(
                    "\nReuse Existing Area(s)? (Y/N): "
                ).upper()

                if reuse_choice in ("Y", "N"):
                    break

                print(
                    "\nINVALID SELECTION, "
                    "PLEASE ENTER Y OR N"
                )

            if reuse_choice == "Y":

                reused = reuse_existing_areas(
                    "Hot Rubberized CrackFill\n",
                    crack=crack,
                    crack_width=crack_width,
                    crack_depth=crack_depth,
                    overband_width=overband_width,
                    overband_thickness=overband_thickness,
                    product=product,
                    box_size=box_size
                )

        if not reused:

            enter_area(
                "Hot Rubberized CrackFill\n",
                crack=crack,
                crack_width=crack_width,
                crack_depth=crack_depth,
                overband_width=overband_width,
                overband_thickness=overband_thickness,
                product=product,
                box_size=box_size
            )

    # Apply Seal Coat
    #elif choice == "2":
    #    used_selections.add(choice)
    #    print("\nSeal Coat Type")
    #    print("================")
    #    print("1. One Coat")
    #    print("2. Two Coat")

    #    coat_choice = input("\nSelection > ")

    #    if coat_choice == "1":
    #        used_selections.add(choice)
    #        rate = get_number(
    #            "\nEnter Gallons: "
    #        )

    #        enter_area(
    #            "Apply Seal Coat\n",
    #            gallons=rate
    #        )

    #    elif coat_choice == "2":
    #        used_selections.add(choice)
    #        rate1 = get_number(
    #            "\nEnter First Coat Gallons: "
    #        )

    #        rate2 = get_number(
    #            "Enter Second Coat Gallons: "
    #        )

    #        enter_area(
    #            "Apply Seal Coat\n",
    #            gallons=(rate1, rate2)
    #        )

    #    else:
    #        print("Invalid Selection")

    elif choice == "2":

        used_selections.add(choice)

        print("\nSeal Coat Type")
        print("================")
        print("1. One Coat")
        print("2. Two Coat")

        coat_choice = input(
            "\nSelection > "
        )

        # ----------------------------------------------------------
        # ONE COAT
        # ----------------------------------------------------------

        if coat_choice == "1":

            rate = get_number(
                "\nEnter Gallons: "
            )

            reused = False

            if area_library:

                while True:

                    reuse_choice = input(
                        "\nReuse Existing Area(s)? (Y/N): "
                    ).upper()

                    if reuse_choice in ("Y", "N"):
                        break

                    print(
                        "\nINVALID SELECTION, "
                        "PLEASE ENTER Y OR N"
                    )

                if reuse_choice == "Y":

                    start_index = len(
                        takeoffs[
                            "Apply Seal Coat\n"
                        ]
                    )

                    reused = reuse_existing_areas(
                        "Apply Seal Coat\n",
                        gallons=rate
                    )

                    if reused:

                        finish_takeoff(
                            "Apply Seal Coat\n",
                            start_index,
                            gallons=rate,
                            reused=True
                        )

            if not reused:

                enter_area(
                    "Apply Seal Coat\n",
                    gallons=rate
                )

        # ----------------------------------------------------------
        # TWO COAT
        # ----------------------------------------------------------

        elif coat_choice == "2":

            rate1 = get_number(
                "\nEnter First Coat Gallons: "
            )

            rate2 = get_number(
                "Enter Second Coat Gallons: "
            )

            reused = False

            if area_library:

                while True:

                    reuse_choice = input(
                        "\nReuse Existing Area(s)? (Y/N): "
                    ).upper()

                    if reuse_choice in ("Y", "N"):
                        break

                    print(
                        "\nINVALID SELECTION, "
                        "PLEASE ENTER Y OR N"
                    )

                if reuse_choice == "Y":

                    start_index = len(
                        takeoffs[
                            "Apply Seal Coat\n"
                        ]
                    )

                    reused = reuse_existing_areas(
                        "Apply Seal Coat\n",
                        gallons=(rate1, rate2)
                    )

                    if reused:

                        finish_takeoff(
                            "Apply Seal Coat\n",
                            start_index,
                            gallons=(rate1, rate2),
                            reused=True
                        )

            if not reused:

                enter_area(
                    "Apply Seal Coat\n",
                    gallons=(rate1, rate2)
                )

        else:

            print(
                "\nINVALID SELECTION"
            )


    # Re-Stripe Existing Layout
    elif choice == "3":
        used_selections.add(choice)

        enter_buckets(
            f"Re-Stripe Existing Layout\n"
        )

    #elif choice == "4":
    #    used_selections.add(choice)
    #    asphalt = get_number("\nEnter inch of AC: ")

    #    enter_area(
    #        "Construct Asphalt Paving\n",
    #        asphalt=asphalt
    #    )
    elif choice == "4":

        used_selections.add(choice)

        asphalt = get_number(
            "\nEnter inch of AC: "
        )

        reused = False

        if area_library:

            while True:

                reuse_choice = input(
                    "\nReuse Existing Area(s)? (Y/N): "
                ).upper()

                if reuse_choice in ("Y", "N"):
                    break

                print(
                    "\nINVALID SELECTION, "
                    "PLEASE ENTER Y OR N"
                )

            if reuse_choice == "Y":

                start_index = len(
                    takeoffs["Construct Asphalt Paving\n"]
                )

                reused = reuse_existing_areas(
                    "Construct Asphalt Paving\n",
                    asphalt=asphalt
                )

                if reused:

                    finish_takeoff(
                        "Construct Asphalt Paving\n",
                        start_index,
                        reused=True
                    )

        if not reused:

            enter_area(
                "Construct Asphalt Paving\n",
                asphalt=asphalt
            )



    #elif choice == "5":
    #    used_selections.add(choice)
    #    asphalt = get_number("\nEnter inch of AC: ")
    #    base = get_number("Enter inch of BASE: ")

    #    enter_area(
    #        "Construct Asphalt Over Base\n",
    #        asphalt=asphalt,
    #        base=base
    #     )

    elif choice == "5":

        used_selections.add(choice)

        asphalt = get_number(
            "\nEnter inch of AC: "
        )

        base = get_number(
            "Enter inch of BASE: "
        )

        reused = False

        if area_library:

            while True:

                reuse_choice = input(
                    "\nReuse Existing Area(s)? (Y/N): "
                ).upper()

                if reuse_choice in ("Y", "N"):
                    break

                print(
                    "\nINVALID SELECTION, "
                    "PLEASE ENTER Y OR N"
                )

            if reuse_choice == "Y":

                start_index = len(
                    takeoffs["Construct Asphalt Over Base\n"]
                )

                reused = reuse_existing_areas(
                    "Construct Asphalt Over Base\n",
                    asphalt=asphalt,
                    base=base
                )

                if reused:

                    finish_takeoff(
                        "Construct Asphalt Over Base\n",
                        start_index,
                        reused=True
                    )

        if not reused:

            enter_area(
                "Construct Asphalt Over Base\n",
                asphalt=asphalt,
                base=base
            )

    # elif choice == "6":
    #     used_selections.add(choice)
    #     print("\nRebar or Wiremesh")
    #     print("================")
    #     print("1. Rebar")
    #     print("2. Wiremesh")

    #     pcc_choice = input("\nSelection > ")

    #     if pcc_choice == "1":
    #         used_selections.add(choice)
    #         concrete = get_number("\nEnter inch of PCC: ")

    #         enter_area(
    #             "Construct PCC Walkway\n",
    #             concrete=concrete,
    #             reinforcements="Rebar"
            
    #         )

    #     elif pcc_choice == "2":
    #         used_selections.add(choice)
    #         concrete = get_number("\nEnter inch of PCC: ")

    #         enter_area(
    #             "Construct PCC Walkway\n",
    #             concrete=concrete,
    #             reinforcements="Wiremesh"
    #         )

    #     else:
    #         print("Invalid Selection")

    elif choice == "6":

        used_selections.add(choice)

        print("\nRebar or Wiremesh")
        print("================")
        print("1. Rebar")
        print("2. Wiremesh")

        pcc_choice = input("\nSelection > ")

        if pcc_choice == "1":

            concrete = get_number(
                "\nEnter inch of PCC: "
            )

            reinforcements = "Rebar"

        elif pcc_choice == "2":

            concrete = get_number(
                "\nEnter inch of PCC: "
            )

            reinforcements = "Wiremesh"

        else:

            print("Invalid Selection")
            continue

        reused = False

        if area_library:

            while True:

                reuse_choice = input(
                    "\nReuse Existing Area(s)? (Y/N): "
                ).upper()

                if reuse_choice in ("Y", "N"):
                    break

                print(
                    "\nINVALID SELECTION, "
                    "PLEASE ENTER Y OR N"
                )

            if reuse_choice == "Y":

                start_index = len(
                    takeoffs["Construct PCC Walkway\n"]
                )

                reused = reuse_existing_areas(
                    "Construct PCC Walkway\n",
                    concrete=concrete,
                    reinforcements=reinforcements
                )

                if reused:

                    finish_takeoff(
                        "Construct PCC Walkway\n",
                        start_index,
                        reinforcements=reinforcements,
                        reused=True
                    )

        if not reused:

            enter_area(
                "Construct PCC Walkway\n",
                concrete=concrete,
                reinforcements=reinforcements
            )

        
    # elif choice == "7":
    #     used_selections.add(choice)
    #     dirt = get_number("\nEnter inch of Dirt: ")

    #     enter_area(
    #         "Earthwork\n",
    #         dirt=dirt

    elif choice == "7":

        used_selections.add(choice)

        dirt = get_number(
            "\nEnter inch of Dirt: "
        )

        reused = False

        if area_library:

            while True:

                reuse_choice = input(
                    "\nReuse Existing Area(s)? (Y/N): "
                ).upper()

                if reuse_choice in ("Y", "N"):
                    break

                print(
                    "\nINVALID SELECTION, "
                    "PLEASE ENTER Y OR N"
                )

            if reuse_choice == "Y":

                start_index = len(
                    takeoffs["Earthwork\n"]
                )

                reused = reuse_existing_areas(
                    "Earthwork\n",
                    dirt=dirt
                )

                if reused:

                    finish_takeoff(
                        "Earthwork\n",
                        start_index,
                        reused=True
                    )

        if not reused:

            enter_area(
                "Earthwork\n",
                dirt=dirt
            )


    #     )

    # elif choice == "8":
    #     while True:
    #         print("\nFT / IN Converter")
    #         print("=================")
    #         print("1. Feet to Inches")
    #         print("2. Inches to Feet")
    #         print("3. Back")

    #         selection = input("\nSelection > ")

    #         if selection == "1":
    #             ft = get_number("\nEnter Feet: ")
    #             inches = ft * 12
    #             print(f"\n{ft:g} ft = {inches:g} in")

    #         elif selection == "2":
    #             inches = get_number("\nEnter Inches: ")
    #             ft = inches / 12
    #             print(f"\n{inches:g} in = {ft:g} ft")

    #         elif selection == "3":
    #             break

    #         else:
    #             print("\nINVALID SELECTION")

    # Exit Summary
    elif choice == "9":
        print("\n==============================================| TAKEOFF SUMMARY |==============================================")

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
            deduction = 0

            gross_sf = sum(
                e["area"] for e in entries if "area" in e
                )

            deduction = sum(
                e["deduction"] for e in entries if "deduction" in e
            )

            total_sf = max(gross_sf - deduction, 0)
            # Calculate totals
            for e in entries:
  
                if "lf" in e:
                    total_lf += e["lf"]

                if "gallons" in e:
                    coat_type = e["coat"]
                    #total_gal += e["gallons"]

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

            if coat_type == "ONE COAT":
                total_gal = (total_sf / 1000) * rate
            if coat_type == "TWO COAT":
                total_gal = (total_sf / 1000) * (rate1 + rate2)

            #gross_sf = total_sf
            #total_sf = gross_sf - deduction

            #if total_sf < 0:
                #total_sf = 0

            #print("-------------------------")

            # Title
            if name == "Construct Asphalt Paving\n":

                inch = entries[0].get("asphalt_inch", 0)
                print(
                    f"\n{BOLD}CONSTRUCT {inch:g}\" ASPHALT PAVING{RESET}    ".ljust(35)
                    + f"{BOLD}{total_sf:g} SF{RESET}\n"
                )

            elif name == "Construct Asphalt Over Base\n":

                asphalt_inch = entries[0].get("asphalt_inch", 0)
                base_inch = entries[0].get("base_inch", 0)

                print(
                    f"\n{BOLD}CONSTRUCT {asphalt_inch:g}\" ASPHALT OVER {base_inch:g}\" BASE{RESET}    ".ljust(35)
                    + f"{BOLD}{total_sf:g} SF{RESET}\n"
                )

            elif name == "Apply Seal Coat\n":

                coat_type = entries[0].get("coat", "")
                print(
                    f"\n{BOLD}APPLY {coat_type} SEAL COAT{RESET}    ".ljust(35)
                    + f"{BOLD}{total_sf:g} SF{RESET}\n"
                )

            elif name == "Hot Rubberized CrackFill\n":

                #crack_ft = entries[0].get("crack_ft", 0)
                #print(
                #    f"\n{BOLD}Hot Rubberized CrackFill @ Every {crack_ft:g} FT{RESET}"
                #)
                print(f"\n{BOLD}HOT RUBBERIZED CRACKFILL{RESET}")

                crack_groups = {}

                for e in entries:

                    if "area" not in e:
                        continue

                    group_key = (
                        round(e.get("crack_ft", 0), 6),
                        e.get("product", ""),
                        round(e.get("crack_width", 0), 6),
                        round(e.get("crack_depth", 0), 6),
                        round(e.get("overband_width", 0), 6),
                        round(e.get("overband_thickness", 0), 6)
                    )

                    if group_key not in crack_groups:
                        crack_groups[group_key] = []

                    crack_groups[group_key].append(e)


                # Print each crack spacing
                for group_key, group in crack_groups.items():
                    crack_ft = group_key[0]
                    product = group_key[1]
                    crack_width = group_key[2]
                    crack_depth = group_key[3]
                    overband_width = group_key[4]
                    overband_thickness = group_key[5]
                    print(
                        f"\n  {BOLD}Every {crack_ft:g} FT{RESET}"
                    )

                    group_sf = 0
                    group_lf = 0
                    group_deduction = 0

                    # -----------------------------
                    # AREA
                    # -----------------------------
                    #PRINTS IN COLUMNS for CRACKS
                    #print("     Area:")
                    #for e in group:
                    #    group_sf += e["area"]
                    #    group_lf += e["lf"]
                    #    print(
                    #        f'       {e["length"]:g} × '
                    #        f'{e["width"]:g} = '
                    #        f'{e["area"]:g}     '
                    #        f'{e["lf"]:g} '
                    #    )

                    # -----------------------------
                    # AREA
                    # -----------------------------

                    print("     Area:")

                    group_sf = sum(
                        e["area"]
                        for e in group
                    )

                    group_lf = sum(
                        e["lf"]
                        for e in group
                    )

                    print_area_columns(
                        group,
                        columns=4,
                        indent="       "
                    )

                    # items_per_row = 4

                    # for i in range(0, len(group), items_per_row):
                    #     row_entries = group[
                    #         i:i + items_per_row
                    #     ]

                    #     output = []

                    #     for e in row_entries:
                    #         group_sf += e["area"]
                    #         group_lf += e["lf"]

                    #         output.append(
                    #             f'  {e["length"]:g} × '
                    #             f'{e["width"]:g} = '
                    #             f'{e["area"]:g} '
                    #         )

                    #     print("     " + "     ".join(output))

                    # -----------------------------
                    # DEDUCTIONS
                    # -----------------------------
                    #PRINTS IN COLUMS for CRACKS
                    #deduction_group = [
                    #    e for e in entries
                    #    if "deduction" in e
                    #    and e.get("crack_ft") == crack_ft
                    #]
                    #if deduction_group:
                    #    print("\n     Deductions:")
                    #    for e in deduction_group:
                    #        group_deduction += e["deduction"]
                    #        print(
                    #            f'        {e["deduction_length"]:g} × '
                    #            f'{e["deduction_width"]:g} = '
                    #            f'-{e["deduction"]:g} '
                    #        )
                    # deduction_group = [
                    #     e for e in entries
                    #     if "deduction" in e
                    #     and e.get("crack_ft") == crack_ft
                    # ]
                    deduction_group = [
                        e for e in entries
                        if "deduction" in e
                        and round(e.get("crack_ft", 0), 6) == crack_ft
                        and e.get("product", "") == product
                        and round(e.get("crack_width", 0), 6) == crack_width
                        and round(e.get("crack_depth", 0), 6) == crack_depth
                        and round(e.get("overband_width", 0), 6) == overband_width
                        and round(e.get("overband_thickness", 0), 6) == overband_thickness
                    ]

                    if deduction_group:
                        print("\n     Deductions:")

                        group_deduction = sum(
                            e["deduction"]
                            for e in deduction_group
                        )

                        print_deduction_columns(
                            deduction_group,
                            columns=4,
                            indent="       "
                        )

                        # items_per_row = 4

                        # for i in range(0, len(deduction_group), items_per_row):
                        #     row_entries = deduction_group[
                        #         i:i + items_per_row
                        #     ]

                        #     output = []

                        #     for e in row_entries:
                        #         group_deduction += e["deduction"]

                        #         output.append(
                        #             f'  <{e["deduction_length"]:g} × '
                        #             f'{e["deduction_width"]:g}> = '
                        #             f'{e["deduction"]:g} '
                        #         )

                        #     print("     " + "     ".join(output))
                    # -----------------------------
                    # TOTALS
                    # -----------------------------

                    # -----------------------------
                    # CRACKFILL MATERIAL CALCULATION
                    # -----------------------------
                    print("\n     ------------------------")
                    print("     Gross_SF: ", gross_sf)
                    print("     Deduction: ", deduction)
                    print("     ------------------------")
                    print("     Total SF: ", total_sf)
                    print("     Total LF: ", total_lf)
                    print("     ------------------------")

                    product = group[0].get(
                        "product",
                        ""
                    )

                    # ==========================================================
                    # MASTIC D
                    # ==========================================================

                    if product == "Mastic D":
                        calc = calculate_mastic_d(
                            total_lf=group_lf,
                            crack_width=crack_width,
                            crack_depth=crack_depth,
                            overband_width=overband_width,
                            overband_thickness=overband_thickness
                        )

                        # ------------------------------------------------------
                        # MASTIC D
                        # ------------------------------------------------------

                        # Volume of material inside the crack
                        flush_volume = (
                            group_lf * 12 * crack_width * crack_depth
                        )

                        # Volume of material used for overband
                        overband_volume = (
                            group_lf * 12 * overband_width * overband_thickness
                        )

                        # Convert cubic inches to gallons
                        flush_gallons = flush_volume / 231
                        overband_gallons = overband_volume / 231

                        # Mastic D density
                        mastic_density = 12.5  # LB / GAL
                        mastic_d_factor = 1

                        # Convert each component separately to pounds
                        flush_fill = (
                            flush_gallons * mastic_density * mastic_d_factor
                        )

                        overband = (
                            overband_gallons * mastic_density * mastic_d_factor
                        )

                        total_material = (
                            flush_fill + overband
                        )

                        group_lf = math.ceil(group_lf)
                        flush_fill = math.ceil(flush_fill)
                        overband = math.ceil(overband)
                        total_material = math.ceil(total_material)

                        print("\n     CRACK SEALANT CALCULATION")
                        print("     ==========================")
                        print(
                            f"     Crack Width: "
                            f"        {crack_width:,.2f} in"
                        
                        )
                        print(
                            f"     Crack Depth: "
                            f"        {crack_depth:,.2f} in"
                        
                        )
                        print(
                            f"     Overband Width:"
                            f"      {overband_width:,.2f} in"
                        )
                        print(
                            f"     Overband Thickness: "
                            f" {overband_thickness:,.3f} in"
                        )
                        
                        print(
                            f"     Linear Feet: "
                            f"        {group_lf:,.0f} lf"
                        )

                        print(
                            f"\n     MASTIC D CALCULATION"
                        )
                        print("     ============================")

                        print(
                            f"     Flush Fill: "
                            f"{flush_fill:,.0f} lbs"
                        )

                        print(
                            f"     Overband:   "
                            f"{overband:,.0f} lbs"
                        )

                        print(
                            f"     TOTAL:      "
                            f"{total_material:,.0f} lbs"
                        )

                        # Box calculation
                        box_count = (
                            total_material
                            / group[0]["box_size"]
                        )


                    # ==========================================================
                    # ELASTOFLEX 670
                    # ==========================================================

                    elif product == "Elasoflex 670":

                        calc = calculate_mastic_d(
                            total_lf=group_lf,
                            crack_width=crack_width,
                            crack_depth=crack_depth,
                            overband_width=overband_width,
                            overband_thickness=overband_thickness
                        )
                        # ------------------------------------------------------
                        # ELASTOFLEX 670
                        # ------------------------------------------------------

                        # Volume of material inside the crack
                        flush_volume = (
                            group_lf
                            * 12
                            * crack_width
                            * crack_depth
                        )

                        # Volume of material used for overband
                        overband_volume = (
                            group_lf
                            * 12
                            * overband_width
                            * overband_thickness
                        )

                        # Convert cubic inches to gallons
                        flush_gallons = flush_volume / 231
                        overband_gallons = overband_volume / 231

                        # Elastoflex 670 density
                        elastoflex_density = 10.43  # LB / GAL
                        elastoflex_factor = 1 


                        # Convert each component separately to pounds
                        flush_fill = (
                            flush_gallons * elastoflex_density * elastoflex_factor
                        )

                        overband = (
                            overband_gallons * elastoflex_density * elastoflex_factor
                        )

                        total_material = (
                            flush_fill + overband
                        )

                        # print(
                        #     f"       Crack Volume:     "
                        #     f"{calc['crack_volume']:,.2f} CU IN"
                        # )
                        
                        print("\n     CRACK SEALANT CALCULATION")
                        print("     ==========================")
                        print(
                            f"     Crack Width: "
                            f"        {crack_width:,.2f} in"

                        )
                        print(
                            f"     Crack Depth: "
                            f"        {crack_depth:,.2f} in"

                        )
                        print(
                            f"     Overband Width:"
                            f"      {overband_width:,.2f} in"
                        )
                        print(
                            f"     Overband Thickness: "
                            f" {overband_thickness:,.3f} in"
                        )

                        print(
                            f"     Linear Feet: "
                            f"        {group_lf:,.0f} lf"
                        )

                        print(
                            f"\n     ELASTOFLEX 670 CALCULATION"
                        )
                        print("     ==========================")

                        print(
                            f"     Flush Fill: "
                            f"{flush_fill:,.0f} lbs"
                        )

                        print(
                            f"     Overband:   "
                            f"{overband:,.0f} lbs"
                        )

                        print(
                            f"     TOTAL:      "
                            f"{total_material:,.0f} lbs"
                        )

                        # Box calculation
                        box_count = (
                            total_material
                            / group[0]["box_size"]
                        )


                    # ==========================================================
                    # UNKNOWN PRODUCT
                    # ==========================================================

                    else:

                        print(
                            f"\n     ERROR: Unknown CrackFill product: "
                            f"{product}"
                        )

                        flush_fill = 0
                        overband = 0
                        total_material = 0
                        box_count = 0


                    # ==========================================================
                    # BOXES + 5% MARKUP
                    # ==========================================================

                    if total_material > 0:

                        markup_box = math.ceil(
                            box_count * 1.05
                        )

                        print(
                            f"\n     {BOLD}PRODUCT: "
                            f"{product}{RESET}"
                        )

                        print(
                            f"     TOTAL BOX: "
                            f"{box_count:,.2f}"
                            f" ----> "
                            f"{BOLD}{markup_box} BOXES{RESET}"
                        )


                    # # Material density
                    # density = 80
                    # # Flush Fill
                    # flush_fill = (
                    #     group_lf
                    #     * crack_width
                    #     * crack_depth
                    #     / 144
                    #     * density
                    # )
                    # # Overband
                    # overband = (
                    #     group_lf
                    #     * overband_width
                    #     * overband_thickness
                    #     / 144
                    #     * density
                    # )
                    # total_material = (
                    #     flush_fill
                    #     + overband
                    # )
                    # print(
                    #     f"\n     Flush Fill: "
                    #     f"{flush_fill:,.2f} LB"
                    # )
                    # print(
                    #     f"     Overband:   "
                    #     f"{overband:,.2f} LB"
                    # )
                    # print(
                    #     f"     TOTAL:      "
                    #     f"{total_material:,.2f} LB"
                    # )

                    # box_count = total_material / group[0]["box_size"]

                    # print(
                    #     f"\n     {BOLD}PRODUCT: {group[0]['product']}{RESET}"
                    # )

                    # markup_box = math.ceil(box_count * 1.05)
                    
                    # print(
                    #     f"     {BOLD}TOTAL BOX: {box_count} ----> {markup_box} BOXES{RESET}"
                    #)

            elif name == "Construct PCC Walkway\n":

                inch = entries[0].get("concrete_inch", 0)
                print(
                    f"\n{BOLD}CONSTRUCT {inch:g}\" PCC WALKWAY{RESET}".ljust(35)
                    + f"{BOLD}{gross_sf:g} SF{RESET}\n"
                )

            elif name == "Re-Stripe Existing Layout\n":
                print(
                    f"\n{BOLD}RE-STRIPE EXISTING LAYOUT{RESET}\n"
                )

            else:
                #EARTHWORK
                #print(f"\n{BOLD}{name.strip()}{RESET}")
                print(f"\n{BOLD}EARTHWORK{RESET}")

            # Print every takeoff
            has_area = (
                any("area" in e for e in entries)
                and name != "Hot Rubberized CrackFill\n"
            )

            if has_area:
                print(f"  Areas:")

                area_entries = [
                    e for e in entries 
                    if "area" in e
                ]

                # items_per_row = 4

                # for i in range(0, len(area_entries), items_per_row):
                #     row_entries = area_entries[
                #         i:i + items_per_row
                #     ]

                print_area_columns(
                    area_entries,
                    columns = 4,
                    indent = "    "
                )

            if deduction > 0 and name != "Hot Rubberized CrackFill\n":
                print("\n  Deduction Areas:")

                deduction_entries = [
                    e for e in entries
                    if "deduction" in e
                ]

                print_deduction_columns(
                    deduction_entries,
                    columns=4,
                    indent="    "
                )

            if deduction > 0 and name != "Hot Rubberized CrackFill\n":
                print(f"\n  Gross Area: {gross_sf:g} SF")
                print(f"  Deduction Area: <{deduction:g}> SF")

            # Totals
            if name != "Hot Rubberized CrackFill\n":
                if total_sf > 0:
                    print(f"\n  Total SF: {total_sf:g} SF")

                if total_lf > 0:
                    print(f"  Total LF: {total_lf:g} LF")

            if total_gal > 0:
                markup_gal = math.ceil(total_gal * markup)
                total_gal = total_gal
                #total_gal = sum(e["area"] for e in area_entries)
                if coat_type == "TWO COAT":
                    print(f"\n  Total: {total_sf:g} SF" + " @ " + f"{rate1} GAL / " + f"{rate2} GAL" + " = " + f"{total_gal:g} GAL")
                    #print(f"  Total: {total_sf:g} SF" + " @ " + f"{rate2} GAL" + " = " + f"{total_gal:g} GAL")
                else:
                    print(f"\n  Total: {total_sf:g} SF" + " @ " + f"{rate} GAL" + " = " + f"{total_gal:g} GAL")

                print(
                    f"  {coat_type} Total Gallons: "
                    f"  {total_gal:g} ----> {BOLD}{markup_gal:g} GAL{RESET}"
                )

            if total_buckets > 0:
                print(f"  Total Buckets: {total_buckets:g} BUC")

            if total_atons > 0:
                markup_atons = math.ceil(total_atons * markup)
                #total_atons = sum(e["area"] for e in area_entries)
                total_atons = total_atons
                print(f"\n  Total: {total_sf:g} SF" + " @ " + f"{asphalt} AC" + " = " + f"{total_atons:g} TN")
                print(
                    f"  Total AC TNs: "
                    f"  {total_atons:g} ----> {BOLD}{markup_atons:g} TNs{RESET} AC"
                )

            if total_btons > 0:
                markup_btons = math.ceil(total_btons * markup)
                #total_btons = sum(e["area"] for e in area_entries)
                total_btons = total_btons
                print(f"\n  Total: {total_sf:g} SF" + " @ " + f"{base} BASE" + " = " + f"{total_btons:g} TN")
                print(
                    f"  Total BASE TNs: "
                    f"  {total_btons:g} ----> {BOLD}{markup_btons:g} TNs{RESET} BASE"
                )

            if total_yds > 0:
                markup_yds = math.ceil(total_yds * markup)
                #total_yds = sum(e["area"] for e in area_entries)
                total_yds = total_yds
                print(f"\n  Total: {total_sf:g} SF" + " @ " + f"{concrete} PCC" + " = " + f"{total_yds:g} yd")
                print(
                    f"  Total PCC yds: "
                    f"  {total_yds:g} ----> {BOLD}{markup_yds:g} yd{RESET} PCC"
                )

                if reinforcements == "Rebar":
                    rebar = (total_yds / 2) * 50 * 2 / 18
                    markup_rebar = math.ceil(rebar * markup)
                    total_rebar = rebar

                    print(
                        f"  Rebar: "
                        f"  {rebar:g} ----> {BOLD}{markup_rebar:g} ea #4 Rebar{RESET}"
                    )

                elif reinforcements == "Wiremesh":
                    rolls = total_sf / 1200
                    sheets = total_sf / 140

                    markup_rolls = math.ceil(rolls * markup)
                    markup_sheets = math.ceil(sheets * markup)
                    total_rolls = rolls
                    total_sheets = sheets

                    print(
                        f"  Wiremesh Rolls: "
                        f"  {total_rolls:g} ----> {BOLD}{markup_rolls:g} rolls{RESET}"
                    )

                    print(
                        f"  Wiremesh Sheets: "
                        f"  {total_sheets:g} ----> {BOLD}{markup_sheets:g} shts{RESET}"
                    )

            if total_cyds > 0:
                markup_cyds = math.ceil(total_cyds * markup)
                total_cyds = total_cyds
                print(f"\n  Total: {total_sf:g} SF" + " @ " + f"{dirt} DIRT" + " = " + f"{total_cyds:g} cy")
                print(
                    f"  Total Dirt cyds: "
                    f"  {total_cyds:g} ----> {BOLD}{markup_cyds:g} cy{RESET}"
                )

        print("\n===============================================================================================================")
        #print("Exiting...")
        #break

    elif choice == "10":
        export_to_excel()

    elif choice == "11":

        confirm = input("\nReset all takeoffs? (Y/N): ").upper()

        if confirm == "Y":
            for key in takeoffs:
                takeoffs[key].clear()

            used_selections.clear()

            print("\nAll takeoffs have been reset.")

        else:
            print("\nReset cancelled.")

    elif choice == "12":

        print("\nExisting...\n")

        break