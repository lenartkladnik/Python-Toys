import requests
from flask import Flask, request, redirect, Response
from random import randrange
import numpy as np
import time

api = "https://the-trivia-api.com/v2/questions"

app = Flask(__name__)

CAT_OPT = ["music", "sport_and_leisure", "film_and_tv", "arts_and_literature", "history", "society_and_culture", "science", "geography", "food_and_drink", "general_knowledge"]
DIFF_OPT = ["easy", "medium", "hard"]
NICHE_OPT = ["true", "false"]

CATEGORY = 0
QUESTION = 1
CORRECT = 2
INCORRECT = 3
TAGS = 4
DIFF = 5
NICHE = 6

correct_count = 0
incorrect_count = 0

questions = []

session = []

def get() -> None:
    q = requests.get(api).json()

    global questions

    for qu in q:
        add = []

        add.append(qu["category"])
        add.append(qu["question"]["text"])
        add.append(qu["correctAnswer"])
        add.append(qu["incorrectAnswers"])
        add.append(qu["tags"])
        add.append(qu["difficulty"])
        add.append(True if qu["isNiche"] == "true" else False)
        
        questions.append(add)

get()

def get_q(category: str, diff: str, niche: str) -> list:
    global session

    allowed: list[str] = questions
    temp_allowed: list[str] = []

    if category != "any":
        if category in CAT_OPT:
            temp_allowed = []
            for q in allowed:
                if category == q[CATEGORY].lower():
                    temp_allowed.append(q)

            allowed = temp_allowed

    if diff != "any":
        if diff in DIFF_OPT:
            temp_allowed = []
            for q in allowed:
                if diff == q[DIFF].lower():
                    temp_allowed.append(q)

            allowed = temp_allowed

    if niche != "false":
        if niche in NICHE_OPT:
            temp_allowed = []
            for q in allowed:
                if niche == q[NICHE].lower():
                    temp_allowed.append(q)
            
            allowed = temp_allowed

    for q in allowed:
        if len(list(filter(lambda x: len(x) < 24, [q[CORRECT]] + q[INCORRECT]))) == 4 and len(q[QUESTION]) < 106:
            temp_allowed.append(q)

        allowed = temp_allowed


    if len(allowed) == 0:
        get()
        return get_q(category, diff, niche)
    
    allowed = allowed[randrange(0, len(allowed))]

    if allowed[QUESTION] in session:
        get()
        return get_q(category, diff, niche)

    session.append(allowed[QUESTION])
    return allowed

@app.route("/")
def index() -> str:
    html = html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Trivia</title>
    <style>
        * {{
            font-family: sans-serif;
            background-color: rgb(194, 202, 224);
            margin: 0;
            padding: 0;
        }}

        body {{
            height: 100%;
            margin: 0;
            padding: 0;
        }}

        #button {{
            text-decoration: none;
            background-color: rgb(226, 201, 201);
            text-align: center;
            font-size: 400%;
            margin: 20 auto;
            padding: 20px;
            margin-top: 80px;
            margin-left: 15px;
            margin-right: 15px;
            border: 5px solid rgb(0, 0, 0);
            border-radius: 8px;
            color: black;
            cursor: pointer;
        }}

        .center {{
            text-align: center;
            margin-bottom: 0;
        }}

        h1 {{
            font-size: 200px;
        }}

        .center_center {{
            text-align: center;
            margin-top: 10%;
        }}

        @media (max-width: 600px) {{
            #q {{
                margin-top: 40px;
                font-size: 200%;
                margin-bottom: 25px;
            }}

            #button {{
                min-width: 150px;
                font-size: 200%;
            }}

            .center {{
                margin-bottom: 2px;
            }}
        }}
    </style>
</head>
<body>
    <h1 class=center>Play</h1>
    <div class="center_center">
        <a href="/play?diff=easy" id="button">Easy</a>
        <a href="/play?diff=medium" id="button">Medium</a>
        <a href="/play?diff=hard" id="button">Hard</a>
        <a href="/play" id="button">All</a>
    </div>
</body>
</html>
"""
    
    return html

@app.route("/play", methods=["GET", "POST"])
def html() -> str:
    global opts
    global q
    global correct_count
    global incorrect_count
    global full_path
    
    category = request.args.get("category", default="any").lower()
    diff = request.args.get("difficulty", default="any").lower()
    niche = request.args.get("niche", default="false").lower()

    full_path = request.full_path

    q = get_q(category, diff, niche)

    opts = np.array([q[CORRECT]] + q[INCORRECT])
    np.random.shuffle(opts)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Trivia</title>
    <style>
        * {{
            font-family: sans-serif;
            background-color: rgb(194, 202, 224);
            margin: 0;
            padding: 0;
        }}

        body {{
            height: 100%;
            margin: 0;
            padding: 0;
        }}

        #q {{
            color: black;
            text-align: center;
            font-size: 400%;
            background-color: rgb(226, 201, 201);
            max-width: fit-content;
            margin: 0 auto;
            padding: 20px;
            margin-top: 80px;
            border: 5px solid rgb(0, 0, 0);
            border-radius: 8px;
            margin-bottom: 100px;
        }}

        #button_red, #button_yellow, #button_blue, #button_green {{
            text-decoration: none;
            text-align: center;
            font-size: 400%;
            margin: 20 auto;
            padding: 20px;
            margin-top: 80px;
            margin-left: 15px;
            margin-right: 15px;
            border: 5px solid rgb(0, 0, 0);
            border-radius: 8px;
            color: black;
            cursor: pointer;
        }}

        .button{{
            min-width: 100px; 
        }}
        
        #button_red {{
            background-color: rgb(227, 34, 66);
        }}

        #button_red:active {{
            background-color: rgb(176, 26, 51);
        }}

        #button_yellow {{
            background-color: rgb(217, 161, 8);
        }}

        #button_yellow:active {{
            background-color: rgb(165, 123, 6);
        }}

        #button_blue {{
            background-color: rgb(26, 109, 208);
        }}

        #button_blue:active {{
            background-color: rgb(19, 82, 157);
        }}

        #button_green {{
            background-color: rgb(45, 141, 20);
        }}

        #button_green:active {{
            background-color: rgb(28, 90, 12);
        }}

        .center {{
            text-align: center;
            margin-bottom: 0;
        }}

        .button_grid {{
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 20px;
        }}

        .button_container {{
            display: flex;
            justify-content: center;
        }}

        .button_container a {{
            display: inline-block;
            padding: 10px 20px; /* Adjust padding as needed */
            text-decoration: none; /* Remove underline from links */
            border: 1px solid #ccc; /* Add border for better visibility */
            border-radius: 5px; /* Optional: rounded corners */
        }}

        .bottom_container {{
            position: relative;
            bottom: 0;
            min-width: 200px;
            height: fit-contents;
        }}

        .points {{
            display: inline-flex;
            height: fit-contents;
            position: fixed;
            bottom: 2%;
            right: 50%;
        }}
            
        div {{
            margin-bottom: 0;
            padding: 0;
        }}

        @media (max-width: 600px) {{
            #q {{
                margin-top: 40px;
                font-size: 200%;
                margin-bottom: 25px;
            }}

            #button_red, #button_yellow, #button_blue, #button_green {{
                min-width: 150px;
                font-size: 200%;
            }}

            .center {{
                margin-bottom: 2px;
            }}
        }}
    </style>
</head>
<body>
    <h1 id="q" style="margin-bottom: 40px;">{q[QUESTION]}</h1>

    <div class="center">
        <div class="button_grid">
            <div class="button_container">
                <a href="/opt?n=0" id="button_red", class="button">{opts[0]}</a>
                <a href="/opt?n=1" id="button_blue", class="button">{opts[1]}</a>
            </div>
            <div class="button_container">
                <a href="/opt?n=2" id="button_yellow", class="button">{opts[2]}</a>
                <a href="/opt?n=3" id="button_green", class="button">{opts[3]}</a>
            </div>
        </div>
    </div>
    
    <div class="bottom_container">
        <div class="points">
            <text style="background-color: rgb(45, 141, 20); border: 3px solid black; text-align: center; border-radius: 8px; font-size: 35px; padding: 2px; min-width: 100px; margin-left: 0; margin-right: 0;">{correct_count}</text>
            <text style="background-color: rgb(227, 34, 66); border: 3px solid black; text-align: center; border-radius: 8px; font-size: 35px; padding: 2px; min-width: 100px; margin-left: 0; margin-right: 0;">{incorrect_count}</text>
        </div>
    </div>
</body>
</html>
"""
    
    return html

@app.route("/opt")
def opt():
    global opts
    global q
    global full_path

    num = request.args.get("n")
    
    try:
        if opts[int(num)] == q[CORRECT]:
            return redirect("/correct")
    except:
        return redirect(full_path)
    
    return redirect("/incorrect")

@app.route("/correct")
def correct():
    global correct_count
    global full_path

    correct_count += 1

    def generate():
        yield """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Trivia - Correct</title>
    <style>
        * {
            font-family: sans-serif;
            background-color: rgb(194, 202, 224);
            margin: 0;
            padding: 0;
        }

        body {
            margin: 0;
            padding: 0;
        }

        #q {
            color: black;
            text-align: center;
            font-size: 400%;
            background-color: rgb(226, 201, 201);
            max-width: fit-content;
            margin: 0 auto;
            padding: 20px;
            margin-top: 80px;
            border: 5px solid rgb(0, 0, 0);
            border-radius: 8px;
            margin-bottom: 100px;
        }           

        .green {
            background-color: rgb(45, 141, 20);
        }

        .center {
            display: block;
            margin-left: auto;
            margin-right: auto;
        }

        img {
            border: 8px solid black;
            border-radius: 300px;
            size: 200%;
        }

        div {
            margin-bottom: 0;
            padding: 0;
        }

        @media (max-width: 600px) {
            #q {
                margin-top: 40px;
                font-size: 200%;
                margin-bottom: 25px;
            }

            .center {
                margin-bottom: 2px;
            }
        }
    </style>
</head>
<body>
    <br />
    <br />
    <img src="/static/correct.png" class="center" alt="Correct"/>
    <h1 id="q" class="green">Correct</h1>

</body>
</html>"""
        time.sleep(2)
        yield f'<script>window.location.href="{full_path}";</script>'

    return Response(generate(), content_type='text/html')

@app.route("/incorrect")
def incorrect():
    global incorrect_count
    global full_path

    incorrect_count += 1

    def generate():
        yield f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Trivia - Incorrect</title>
    <style>
        * {{
            font-family: sans-serif;
            background-color: rgb(194, 202, 224);
            margin: 0;
            padding: 0;
        }}

        body {{
            margin: 0;
            padding: 0;
        }}

        #q {{
            color: black;
            text-align: center;
            font-size: 400%;
            background-color: rgb(226, 201, 201);
            max-width: fit-content;
            margin: 0 auto;
            padding: 20px;
            margin-top: 80px;
            border: 5px solid rgb(0, 0, 0);
            border-radius: 8px;
            margin-bottom: 100px;
        }}           

        .green {{
            background-color: rgb(45, 141, 20);
        }}

        .center {{
            display: block;
            margin-left: auto;
            margin-right: auto;
        }}

        img {{
            border: 8px solid black;
            border-radius: 300px;
            size: 200%;
        }}

        div {{
            margin-bottom: 0;
            padding: 0;
        }}

        @media (max-width: 600px) {{
            #q {{
                margin-top: 40px;
                font-size: 200%;
                margin-bottom: 25px;
            }}

            .center {{
                margin-bottom: 2px;
            }}
        }}
    </style>
</head>
<body>
    <br />
    <br />
    <img src="/static/incorrect.png" class="center" alt="Incorrect"/>
    <h1 id="q">Incorrect</h1>
    <p id="q">The correct answer was '{q[CORRECT]}'.</p>
    
</body>
</html>
"""
        time.sleep(2.5)
        yield f'<script>window.location.href="{full_path}";</script>'

    return Response(generate(), content_type='text/html')

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")