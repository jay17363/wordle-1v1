from fastapi import FastAPI, HTTPException
from backend.wordle import Wordle

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware



import random
import string


app = FastAPI()


# Allows browsers on other devices (phones, friends' laptops) to reach the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
 



app.mount("/static", StaticFiles(directory="html_logic"), name="static")


#page routes 

@app.get("/")
def home():
    return FileResponse("html_logic/homepage.html")

@app.get("/create")
def createpage():
    return FileResponse("html_logic/create.html")


@app.get("/join")
def joinpage():
    return FileResponse("html_logic/join.html")

@app.get("/game")
def gamepage():
    return FileResponse("html_logic/game.html")




#game logic

#load word list 
with open ("backend/wordle_words.txt", "r") as file:
    word_list = file.read().splitlines()

game = Wordle(word_list)
#print(word_list)



rooms={}

def generate_room_code():
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choices (chars, k=6))




@app.post("/create_game")
def create_room(host_name: str):
    code = generate_room_code()
    
    game = Wordle(word_list)
    rooms[code] = {
        "word": game.get_gameWord(),
        "players": [host_name],
        "finished": [],
        "game": game
    }
    print(f"Room {code} created by {host_name}, word: {rooms[code]['word']}")
    return {"room_code": code, "host": host_name}

@app.post("/join/{room_code}")
def join_room(room_code: str, player_name: str):
    if room_code not in rooms:
        raise HTTPException(status_code=404, detail="room not found")
    if len(rooms[room_code]["players"]) >= 5:
        raise HTTPException(status_code=400, detail="room is full")
    
    rooms[room_code]["players"].append(player_name)
    return {"room_code": room_code, "players": rooms[room_code]["players"]}


@app.get("/room/{room_code}")
def get_room(room_code: str):
    if room_code not in rooms:
        raise HTTPException(status_code=404, detail="room not found")
    room = rooms[room_code]
    return {
        "room_code": room_code,
        "players": room["players"],
        "started": room.get("started", False)
    }

@app.post("/start/{room_code}")
def start_game(room_code: str):
    if room_code not in rooms:
        raise HTTPException(status_code=404, detail="room not found")
    rooms[room_code]["started"] = True
    return {"status": "started"}


@app.get("/guess/{room_code}/{guess}")
def make_guess(room_code: str, guess: str):
    if room_code not in rooms:
        raise HTTPException(status_code=404, detail="room not found")
    game = rooms[room_code]["game"]
    if not game.is_valid_word(guess):
        return {"error": "not a valid word"}
    result = game.check_guess(guess)
    return {"result": result}
 

@app.post("/submit_guess/{room_code}/{player_name}")
def submit_guess(room_code: str, player_name: str, guess: str):
    """Stores a player's guess so opponents can see it."""
    if room_code not in rooms:
        raise HTTPException(status_code=404, detail="room not found")
    room = rooms[room_code]
    game = room["game"]

    if not game.is_valid_word(guess):
        return {"error": "not a valid word"}

    result = game.check_guess(guess)

    # map wordle.py color names to css class names
    state_map = {"green": "correct", "yellow": "present", "grey": "absent"}
    tiles = [{"letter": guess[i].upper(), "state": state_map[result[i]]} for i in range(5)]

    # init board for this player if first guess
    room.setdefault("boards", {}).setdefault(player_name, {"guesses": [], "finished": False, "won": False})
    room["boards"][player_name]["guesses"].append({"tiles": tiles})

    won = all(r == "green" for r in result)
    if won or len(room["boards"][player_name]["guesses"]) >= 6:
        room["boards"][player_name]["finished"] = True
        room["boards"][player_name]["won"] = won

    return {"result": result}


@app.post("/finish/{room_code}/{player_name}")
def finish(room_code: str, player_name: str, won: bool = False):
    """Records final placement when a player finishes."""
    if room_code not in rooms:
        raise HTTPException(status_code=404, detail="room not found")
    room = rooms[room_code]
    if player_name not in room["finished"]:
        room["finished"].append(player_name)
    room.setdefault("results", {})[player_name] = {"won": won, "place": len(room["finished"])}
    return {"place": len(room["finished"])}


@app.get("/game_state/{room_code}")
def game_state(room_code: str):
    if room_code not in rooms:
        raise HTTPException(status_code=404, detail="room not found")
    room = rooms[room_code]
    return {
        "players": room["players"],
        "boards": room.get("boards", {}),
        "results": room.get("results", {})
    }
 
@app.post("/reset/{room_code}")
def reset_game(room_code: str):
    if room_code not in rooms:
        raise HTTPException(status_code=404, detail="room not found")
    rooms[room_code]["game"].reset_gameWord()
    rooms[room_code]["word"] = rooms[room_code]["game"].get_gameWord()
    return {"status": "reset"}


def main():
    pass