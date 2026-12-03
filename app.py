# This code was generated using Claude (Anthropic) and reviewed and explained by the student.
#
# Card Creator
# ------------
# A Streamlit web app that makes soccer player cards.
# The user picks a position, types in attribute ratings (1-99), and the program
# calculates an overall rating, a card tier (Gold, Silver, Bronze), and,
# in team mode, checks that a 7-player team covers every required position.
#
# To run the app, type this in the terminal from the folder with this file:
#     streamlit run app.py

# Streamlit is the library that turns Python code into a web page.
# "as st" gives us a short name, so we write st.title() instead of streamlit.title().
import streamlit as st


# ---------------------------------------------------------------------------
# DATA
# ---------------------------------------------------------------------------

# POSITIONS is a dictionary (a collection type) that stores every position.
# - Each KEY is a position name, like "Goalkeeper".
# - Each VALUE is another dictionary: the attribute names for that position
#   (like "Diving") paired with how much each one counts toward the overall rating.
# - The weights in each position add up to 100, so the overall rating stays on
#   the same 1-99 scale no matter which position a player has.
POSITIONS = {
    "Goalkeeper": {"Diving": 25, "Handling": 25, "Reflexes": 25, "Positioning": 15, "Kicking": 10},
    "Defender": {"Defending": 35, "Physical": 25, "Pace": 20, "Passing": 20},
    "Midfielder": {"Passing": 30, "Dribbling": 20, "Stamina": 20, "Defending": 15, "Shooting": 15},
    "Forward": {"Shooting": 40, "Pace": 25, "Dribbling": 20, "Physical": 15},
}

# A list of the four positions every team must have at least one of.
REQUIRED_POSITIONS = ["Goalkeeper", "Defender", "Midfielder", "Forward"]

# How many players are on a 7-a-side team.
TEAM_SIZE = 7


# ---------------------------------------------------------------------------
# PROCEDURES (the logic of the program)
# ---------------------------------------------------------------------------

def calculate_overall(position, ratings):
    """Return the overall rating (1-99) for one player.

    position: the player's position, like "Forward". This picks the weights.
    ratings:  a dictionary of the player's attribute ratings, like {"Shooting": 80, ...}.
    """
    total = 0  # Start the running total at zero.

    # Loop through every attribute and weight in this position.
    # .items() gives us both the attribute name (category) and its weight.
    for category, weight in POSITIONS[position].items():
        # Multiply the rating by its weight and add it to the total.
        total += ratings[category] * weight

    # The weights add up to 100, so divide by 100 to get back to the 1-99 scale.
    # round() turns the decimal into a whole number.
    return round(total / 100)


def get_tier(overall):
    """Return the card tier that matches an overall rating.

    This is a selection (if/elif/else). Python checks the conditions from top to bottom
    and runs the first block that is true.
    """
    if overall >= 85:
        return "Gold"
    elif overall >= 70:
        return "Silver"
    else:
        # Anything that is not 85+ or 70-84 is Bronze, so this is the catch-all.
        return "Bronze"


def check_team_balance(positions):
    """Return a list of required positions that the team does not have.

    positions: a list of every player's position on the team, like
               ["Goalkeeper", "Defender", "Forward", ...].
    An empty list means the team is balanced.
    """
    missing = []  # Start with an empty list of problems.

    # Check each required position one at a time.
    for required in REQUIRED_POSITIONS:
        # "not in" is True when no player on the team has this position.
        if required not in positions:
            missing.append(required)  # Add it to the problem list.

    return missing


def team_overall(overalls):
    """Return the average overall rating of the whole team, as a whole number.

    overalls: a list of each player's overall rating.
    """
    # sum() adds up the list, len() counts how many players there are.
    # Dividing the total by the count gives the average.
    return round(sum(overalls) / len(overalls))


# ---------------------------------------------------------------------------
# INPUT HELPERS (the boxes the user types into)
# ---------------------------------------------------------------------------

def card_input(prefix, position):
    """Show one number box for each attribute of a position and return the ratings.

    prefix:   a short label that makes each box's key unique. Streamlit needs unique
              keys, so two players on the same page don't clash.
    position: the position, which decides which attribute boxes to show.
    """
    ratings = {}  # The dictionary we will fill with the user's numbers.

    # One number box per attribute in this position.
    for category in POSITIONS[position]:
        ratings[category] = st.number_input(
            f"{category} (1-99)",   # The label the user sees.
            min_value=1,            # The smallest allowed rating.
            max_value=99,           # The largest allowed rating.
            value=50,               # The starting value shown in the box.
            key=f"{prefix}-{category}",  # A unique name for this box.
        )

    # Give back the filled-in dictionary, like {"Diving": 70, "Handling": 65, ...}.
    return ratings


# ---------------------------------------------------------------------------
# PAGES (what the user sees in each mode)
# ---------------------------------------------------------------------------

def single_card_page():
    """Show the single-card mode: one player in, one card out."""
    st.subheader("Single card")

    # A text box for the name. The key is unique to this page.
    name = st.text_input("Player name", key="single-name")

    # A dropdown with the four position names, taken from the POSITIONS dictionary.
    # list() turns the dictionary's keys into a list for the dropdown.
    position = st.selectbox("Position", list(POSITIONS.keys()), key="single-position")

    # Show the attribute boxes for the chosen position.
    ratings = card_input("single", position)

    # st.button() returns True only on the rerun right after it is clicked.
    # Everything inside this if-block runs only when the button is pressed.
    if st.button("Make card", key="single-button"):
        overall = calculate_overall(position, ratings)  # Do the math.

        # Show the card: the name (or a default if it is blank), the position,
        # the overall, and the tier.
        st.markdown(f"### {name or 'Unnamed player'}")
        st.write(f"**{position}**")
        st.metric("Overall", overall)
        st.write(f"Tier: **{get_tier(overall)}**")


def team_page():
    """Show the 7's team mode: build seven players, then check the team."""
    st.subheader("7's team")
    st.write(
        "Every required position needs at least one player. "
        "The other spots can be any position."
    )

    # We will store each player's info in this list, one dictionary per player.
    players = []

    # Loop seven times, once for each player on the team.
    # range(TEAM_SIZE) gives 0, 1, ..., 6, so i is the player's index.
    for i in range(TEAM_SIZE):
        # An expander is a collapsible box. The first player's box starts open.
        # i == 0 is True only for the first player.
        with st.expander(f"Player {i + 1}", expanded=(i == 0)):
            name = st.text_input("Name", key=f"team-name-{i}")
            position = st.selectbox(
                "Position", list(POSITIONS.keys()), key=f"team-position-{i}"
            )
            ratings = card_input(f"team{i}", position)

        # Save this player's details as one dictionary and add it to the team list.
        players.append({"name": name, "position": position, "ratings": ratings})

    # Only do the team math after the user presses the button.
    if st.button("Build team", key="team-button"):
        rows = []      # One row per player, for the table on the page.
        overalls = []  # Each player's overall rating, for the team average.

        # Work out every player's card.
        for player in players:
            overall = calculate_overall(player["position"], player["ratings"])
            overalls.append(overall)

            # Build one table row: a dictionary whose keys are the column titles.
            rows.append(
                {
                    "Name": player["name"] or "Unnamed",
                    "Position": player["position"],
                    "Overall": overall,
                    "Tier": get_tier(overall),
                }
            )

        # Show all seven players in a table.
        st.table(rows)

        # Show the team's average overall.
        st.metric("Team overall", team_overall(overalls))

        # Make a list of just the positions, then check which required ones are missing.
        missing = check_team_balance([player["position"] for player in players])

        # Selection: show a red error if anything is missing, a green success if not.
        if missing:
            st.error("Team is missing: " + ", ".join(missing))  # join() puts the list in one sentence.
        else:
            st.success("Team is balanced: every required position is covered.")


# ---------------------------------------------------------------------------
# MAIN PROGRAM (runs from top to bottom every time the page refreshes)
# ---------------------------------------------------------------------------

# Set the browser tab's title.
st.set_page_config(page_title="Card Creator")

# The big heading at the top of the page.
st.title("Card Creator")

# A radio button that lets the user pick a mode. The result is the chosen text.
mode = st.radio("Pick a mode", ["Single card", "7's team"])

# Selection: show the page that matches the chosen mode.
if mode == "Single card":
    single_card_page()
else:
    team_page()
