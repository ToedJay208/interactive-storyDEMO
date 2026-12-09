import os

import streamlit as st
from dotenv import load_dotenv
from google import genai

if load_dotenv is not None:
    load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key is not None else None

# ================================================================
# 1. PAGE SETUP — SAME APPROACH AS THE FINAL APP
# ================================================================
st.set_page_config(page_title="Escape the Castle", page_icon= "🏰", layout="centered")
st.title("🏰 Escape the Castle")

# ================================================================
# 2. GAME SETUP — INITIALISE VALUES ONCE
# ================================================================

if "game_started" not in st.session_state:
    st.session_state.game_started = False

def start_game(name):
    """Set the same starting values and seven-room route as the final app."""
    st.session_state.game_started = True
    st.session_state.player_name = name
    st.session_state.health = 5
    st.session_state.max_health = 5
    st.session_state.inventory = []
    st.session_state.rooms = ["cell", "corridor", "crypt", "library",
        "guard_room", "dungeon", "castle_gate"]
    st.session_state.room_number = 0
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.session_state.action_complete = False


def restart_game():
    """Clear saved game values and return to the start screen."""
    st.session_state.clear()
    st.rerun()

def continue_game():
    """Clear the last action and move to the next room."""
    st.session_state.room_number +=1
    st.session_state.action_complete = False
    st.session_state.result_type = ""
    st.session_state.result_message = ""
    st.session_state.result_value = ""
    st.rerun()

def get_current_room():
    """Use the room number to find the name of the current room."""
    return st.session_state.rooms[st.session_state.room_number]

def generate_story(room, action, outcome, fallback):
    """Ask Gemini to narrate an event, as in the final app."""
    if client is None:
        return fallback, "No API key found. Showing the fallback description."
    
    inventory_text = ", ".join(st.session_state.inventory)

    prompt =f"""
You are the storyteller for a dark fantasy adventure game called Escape the Castle.

Player: {st.session_state.player_name}
Room: {room}
Health: {st.session_state.health} / {st.session_state.max_health}
Inventory: {inventory_text}

Action: {action}
Outcome: {outcome}

Describe what happens in 30-50 words.

Use second person.
Use atmospheric dark fantasy language.
Do not change the outcome.
Do not change health or inventory.
Do not introduce new choices.

"""
    try:
        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite", 
            input=prompt,
            generation_config={"thinking_level": "minimal"}
        )
        if interaction.output_text:
            return interaction.output_text
        return fallback
    except Exception as error:
        st.error(f"Gemini error: {error} ")
        return fallback
    



# ================================================================
# 3. REUSABLE DISPLAY FUNCTIONS — KEEP EVERY ROOM CONSISTENT
# ================================================================

def show_room(title, description):
    """Display a room heading and its description."""
    st.header(title)
    st.write(description)

def show_player_info():
    """Show the player information in the main page for today's lesson."""
    st.subheader(f"🧑 {st.session_state.player_name}")
    leftCol, rightCol = st.columns(2)
    with leftCol:
        st.write(f"❤️ Health: {st.session_state.health} / {st.session_state.max_health}")
    with rightCol:
        st.write(f"🎒 Inventory: {', '.join(st.session_state.inventory)}")
    st.caption(
        f"Room {st.session_state.room_number + 1}"
        f"of {len(st.session_state.rooms)}"
    )
    st.divider()

def set_result(result_type, message, value=""):
    """Save the outcome so it remains visible after a rerun."""
    st.session_state.result_type = result_type
    st.session_state.result_message = message
    st.session_state.result_value = value
    st.session_state.action_complete = True
    st.rerun()

def show_result():
    """Show an appropriate message based on the saved result type."""
    kind = st.session_state.result_type
    message = st.session_state.result_message
    if kind == "item":
        st.success(f"NEW ITEM: {st.session_state.result_value}" )
        st.write(message)
    elif kind == "success":
        st.success(message)
    else:
        st.info(message)


def show_continue_button(text ="Continue"):
    """Only offer Continue after the room action is finished."""  
    if st.button(text):
        continue_game()

def add_item(item):
    """Avoid duplicate items when a button is clicked again."""
    if item not in st.session_state.inventory:
        st.session_state.inventory.append(item)



# Initialise game values once per browser session.
# if "name" not in st.session_state:
#     st.session_state.name = ""
# if "health" not in st.session_state:
#     st.session_state.health = 100
# if "inventory" not in st.session_state:
#     st.session_state.inventory = []
# if "scene" not in st.session_state:
#     st.session_state.scene = "start"
# if "result" not in st.session_state:
#     st.session_state.result = ""




# ================================================================
# 4. START SCREEN —
# ================================================================

if not st.session_state.game_started:
    st.write("You wake beneath an ancient castle. Your goal is to escape. ")
    st.subheader("Create your Character:")
    entered_name = st.text_input("What is your name?")
    if st.button("Start Adventure"):
        if entered_name.strip():
            start_game(entered_name.strip())
            st.rerun()
        else:
            st.warning("Please enter your name first")

else:
    show_player_info()
    room = get_current_room()

# ============================================================
# ROOM 1 — CELL (MODEL SIMPLE CONTINUE NAVIGATION)
# ============================================================
    if room == "cell":
        show_room("The Cell", "You wake up in a dark castle cell. The iron creeks open. You can leave")
        show_continue_button("Leave The Cell")
    

        # if st.button("Investigate the Door"):
        #     st.session_state.result = "The Door is locked. You need a Key"
        # elif st.button("Investigate the Window"):
        #     st.session_state.result = "The window is too small to escape through."
        # elif st.button("Investigate the Bed"):
        #     if "Iron Key" not in st.session_state.inventory:
        #         st.session_state.inventory.append("Iron Key")
        #         st.session_state.result = "You found an Iron Key!"
        #         st.rerun()
        #     else:
        #         st.session_state.result = "There is nothing else under the bed"

        # if st.session_state.result:
        #     st.info(st.session_state.result)

        # if "Iron Key" in st.session_state.inventory:
        #     if st.button("Unlock the door and continue"):
        #         st.session_state.scene = "corridor"
        #         st.session_state.result = ""
        #         st.rerun()
# ============================================================
# ROOM 2 — CORRIDOR 
# ============================================================

    elif room == "corridor":
        show_room("The Corridor", "You enter a long, dark corridor. \n You notice an old wooden cabinet")
        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
               if st.button("Open the cabinet"):
                    add_item("Rusty Dagger")
                    set_result("item", "You found a Rusty Dagger!","Rusty Dagger")
            with right:          
                if st.button("Leave the cabinet"):
                    set_result("story", "You decide to leave the cabinet alone")
        else:
            show_result()
            show_continue_button()



# ============================================================
# ROOM 3 — Crypt 
# ============================================================

    elif room == "crypt":
        show_room("⚰️ The Crypt", "A heavy iron key glints beside a stone coffin.")
        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
                if st.button("🔎 Investigate"):
                    if "Iron Key" not in st.session_state.inventory:
                        st.session_state.inventory.append("Iron Key")
                    set_result("item", "You find an Iron Key.", "Iron Key")
                    st.rerun()
            with right:
                if st.button("🚪 Leave the crypt"):
                    set_result("story", "You leave the crypt without the key.")
                    st.rerun()
        else:
            show_result()
            show_continue_button()

# ============================================================
# ROOM 4 — Library 
# ============================================================



    elif room == "library":
        show_room("📚 The Forgotten Library", "A strange green book glows on a shelf.")
        if not st.session_state.action_complete:
            if st.button("📖 Read the book"):
                set_result("story", "The pages glow softly. You feel hopeful.")
                st.rerun()
            if st.button("🚪 Leave it alone"):
                set_result("story", "You leave the book behind.")
                st.rerun()
        else:
            show_result()
            show_continue_button()


# ================================================================
# 6. GUARD ROOM - GENERATE ENCOUNTER TEXT WITH AI
# ================================================================

    elif room == "guard_room":
        show_room(
            "⚔️ The Guard Room",
            'A ghostly knight blocks the doorway. "No prisoner leaves this castle."',
        )
        if not st.session_state.action_complete:
            left, right = st.columns(2)
            with left:
                if st.button("⚔️ Fight the knight"):
                    # IMPORTANT: Python fixes the result BEFORE AI is called.
                    outcome = "The player defeats the knight and can  continue"
                    story = generate_story("The Guard Room", "fight the ghostly knight", outcome, "You dodge the knight's sword. The armour crashes to the floor")
                    set_result("success", story)
                    st.rerun()
            with right:
                if st.button("🏃 Run past"):
                    outcome = "The player escapes past the knight without injury"
                    story = generate_story("The Guard Room", "run past the ghostly knight", outcome, "You sprint past the knight and escape through the doorway")
                    set_result("success", story)
                    st.rerun()    

        else:
            show_result()
            show_continue_button()    
# ============================================================
#  DUNGEON & 
# ============================================================
    #⛓️ The Dungeon A bottle of red liquid lies among abandoned belongings.

    # elif room == "dungeon":
    #         if not st.session_state.action_complete:
                
    #         else:
    #             show_result()
    #             show_continue_button()

    
# ============================================================
# CASTLE GATE FROM DAY 2
# ============================================================
    #🌙 The Castle Gate 
    #You reach the iron gate. Freedom is beyond it.

    # elif room == "castle_gate":
    #         if not st.session_state.action_complete:
               
    #         else:
    #             show_result()
    #           
    #     
    #         st.divider()
    #         if st.button("🔄 Play Again"):
    #             restart_game()