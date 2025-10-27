from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Quiz,Question,Option, GameSession, Player,PlayerAnswer,Leaderboard


import random, string

from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from django.http import JsonResponse, Http404 , HttpResponseForbidden

from django.utils.timezone import now

from .forms import QuizForm, QuestionForm ,RoomCodeForm, NicknameForm
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

import time

def home(request):
    return render(request, "quiz/home.html")

# # Signup (using built-in UserCreationForm)
# def signup(request):
#     if request.method == "POST":
#         form = UserCreationForm(request.POST)
#         if form.is_valid():
#             user = form.save()
#             login(request, user)  # auto login after signup
#             return redirect("quiz:dashboard")
#     else:
#         form = UserCreationForm()
#     return render(request, "quiz/signup.html", {"form": form})

# # Login
# def login_view(request):
#     if request.method == "POST":
#         form = AuthenticationForm(request, data=request.POST)
#         if form.is_valid():
#             user = form.get_user()
#             login(request, user)
#             return redirect("quiz:dashboard")
#     else:
#         form = AuthenticationForm()
#     return render(request, "quiz/login.html", {"form": form})


from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.hashers import make_password

def signup(request):
    if request.method == "POST":
        first_name = request.POST.get('first_name').strip()
        last_name = request.POST.get('last_name').strip()
        email = request.POST.get('email').strip()
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return redirect('quiz:signup')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email is already registered!")
            return redirect('quiz:signup')

        user = User.objects.create_user(
            username=email,
            email=email,
            first_name=first_name,
            last_name=last_name,
            password=password
        )
        user.save()
        messages.success(request, "Account created successfully! You can now log in.")
        return redirect('quiz:login')

    return render(request, 'quiz/signup.html')


from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.decorators import login_required

# Login view
def login_view(request):
    if request.method == "POST":
        email = request.POST.get('email').strip()
        password = request.POST.get('password')

        # Since email is used as username
        user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)  # Log the user in
            messages.success(request, f"Welcome back, {user.first_name}!")
            return redirect('quiz:dashboard')  # Redirect to dashboard
        else:
            messages.error(request, "Invalid email or password!")
            return redirect('quiz:login')

    return render(request, 'quiz/login.html')






# Dashboard (only logged-in users)
@login_required
def dashboard(request):
    # Get all quizzes created by the logged-in user
    quizzes = Quiz.objects.filter(user=request.user)
    return render(request, "quiz/dashboard.html", {"quizzes": quizzes})





# @login_required
# def create_quiz(request):
#     if request.method == "POST":
#         quiz_form = QuizForm(request.POST)
#         if quiz_form.is_valid():
#             # Create the quiz and associate it with the logged-in user
#             quiz = quiz_form.save(commit=False)
#             quiz.user = request.user  # Set the user who created the quiz
#             quiz.save()

#             # Get number of questions to add dynamically
#             question_count = int(request.POST.get('question_count', 1))  # Default to 1 if not provided

#             # Loop through the number of questions to add
#             for i in range(1, question_count + 1):
#                 question_text = request.POST.get(f"question_{i}")
#                 time_limit = request.POST.get(f"time_limit_{i}")
#                 points = request.POST.get(f"points_{i}")
#                 correct_option = request.POST.get(f"correct_option_{i}")
                
#                 # Create the question
#                 question = Question.objects.create(
#                     text=question_text, 
#                     quiz=quiz, 
#                     time_limit=time_limit, 
#                     points=points
#                 )
                
#                 # Add options for the question (assuming 4 options per question)
#                 for j in range(1, 5):
#                     option_text = request.POST.get(f"option_{j}_{i}")
#                     is_correct = (correct_option == f"option_{j}")
#                     Option.objects.create(
#                         text=option_text, 
#                         question=question, 
#                         is_correct=is_correct
#                     )

#             # Redirect to the quiz list or any other page you want to show
#             return redirect('quiz:list')
#     else:
#         quiz_form = QuizForm()

#     return render(request, 'quiz/create_quiz.html', {
#         'quiz_form': quiz_form,
#         'range_options': range(1, 5),  # Options 1 to 4 for questions
#     })

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Quiz, Question, Option

@login_required
def create_quiz(request):
    if request.method == "POST":
        # 1️⃣ Get quiz info
        title = request.POST.get("quiz_title")
        description = request.POST.get("quiz_desc")
        user = request.user

        # 2️⃣ Create the Quiz
        quiz = Quiz.objects.create(title=title, description=description, user=user)

        # 3️⃣ Loop through questions dynamically
        question_index = 1
        while True:
            q_text = request.POST.get(f"question_{question_index}")
            if not q_text:
                break  # no more questions

            time_limit = request.POST.get(f"time_limit_{question_index}") or 20
            points = request.POST.get(f"points_{question_index}") or 1000

            # Create Question
            question = Question.objects.create(
                text=q_text,
                quiz=quiz,
                time_limit=int(time_limit),
                points=int(points)
            )

            # Create Options
            correct_option = request.POST.get(f"correct_option_{question_index}")
            for i in range(1, 5):  # 4 options
                option_text = request.POST.get(f"option_{i}_{question_index}")
                if option_text:
                    is_correct = str(i) == correct_option
                    Option.objects.create(
                        text=option_text,
                        is_correct=is_correct,
                        question=question
                    )

            question_index += 1

        messages.success(request, "Quiz created successfully!")
        # ✅ Redirect to dashboard instead of staying on create_quiz page
        return redirect("quiz:dashboard")  

    # GET request → render form
    return render(request, "quiz/create_quiz.html")















# -----------------------------
# helpers
# -----------------------------



def _make_room_code(length: int = 6) -> str:
    alphabet = string.ascii_uppercase + string.digits
    while True:
        code = "".join(random.choices(alphabet, k=length))
        if not GameSession.objects.filter(code=code).exists():
            return code

# -----------------------------
# host: create game + lobby
# -----------------------------
@login_required
def host_create_game(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id, user=request.user)
    code = _make_room_code()
    game = GameSession.objects.create(
        quiz=quiz,
        code=code,
        host=request.user,
        is_active=True,
        current_q_index=0,
        started_at=now(),
    )
    return redirect("quiz:host_lobby", code=game.code)



@login_required
def host_lobby(request, code):
    game = get_object_or_404(GameSession, code=code, host=request.user, is_active=True)

    # Use the header to check if the request is AJAX
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return lobby_players_api(request, code)

    return render(request, "quiz/host_lobby.html", {"game": game})



def lobby_players_api(request, code):
    """
    JSON list of players + current state for polling.
    """
    game = get_object_or_404(GameSession, code=code, is_active=True)
    # Return players' ID and nickname
    players = list(game.players.order_by("joined_at").values("id", "nickname"))

    return JsonResponse({
        "players": players,
        "q_index": game.current_q_index,  # Track the question index
        "count": len(players),
        "code": game.code,
    })

















# -----------------------------
# player: join flow
# -----------------------------


def waiting_room(request, code):
    game = get_object_or_404(GameSession, code=code)
    
    if request.method == 'POST':
        nickname = request.POST.get('nickname')
        
        # Ensure the nickname is unique within the game
        if not nickname:
            return render(request, 'quiz/waiting_room.html', {'game': game, 'error': 'Nickname is required'})
        
        unique_nickname = Player.create_unique_nickname(game, nickname)
        
        player = Player.objects.create(
            game=game,
            nickname=unique_nickname,
            user=request.user if request.user.is_authenticated else None
        )

        return redirect('quiz:game_play', code=game.code)

    return render(request, 'quiz/waiting_room.html', {'game': game})


def game_play(request, game_code):
    game = get_object_or_404(GameSession, code=game_code, is_active=True)
    return render(request, "quiz/game_play.html", {"game": game})




def player_enter_code(request):
    if request.method == "POST":
        form = RoomCodeForm(request.POST)
        if form.is_valid():
            code = form.cleaned_data["code"].strip().upper()
            if GameSession.objects.filter(code=code, is_active=True).exists():
                return redirect("quiz:player_join_nickname", code=code)
            form.add_error("code", "No active room with that code.")
    else:
        form = RoomCodeForm()
    return render(request, "quiz/player_enter_code.html", {"form": form})

def player_join_nickname(request, code):
    game = get_object_or_404(GameSession, code=code, is_active=True)
    if request.method == "POST":
        form = NicknameForm(request.POST)
        if form.is_valid():
            nickname = form.cleaned_data["nickname"].strip()
            player = Player.objects.create(game=game, nickname=nickname)
            return redirect("quiz:player_wait_room", code=code, player_id=player.id)
    else:
        form = NicknameForm()
    return render(request, "quiz/player_join_nickname.html", {"game": game, "form": form})


def join_game(request):
    if request.method == "POST":
        game_code = request.POST.get("game_code", "").strip().upper()
        nickname = request.POST.get("nickname", "").strip()

        if not game_code or not nickname:
            return render(request, "quiz/join_game.html", {"error": "Enter code and nickname."})

        
        game = get_object_or_404(GameSession, code=game_code, is_active=True)
        
        
        unique_nickname = Player.create_unique_nickname(game, nickname)
        
        
        player = Player.objects.create(game=game, nickname=unique_nickname)
        
        
        return redirect("quiz:player_wait_room", code=game.code, player_id=player.id)

    return render(request, "quiz/join_game.html")


from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import GameSession, Player

def player_wait_room(request, code, player_id):
    # Get the game and the player based on the given game code and player ID
    game = get_object_or_404(GameSession, code=code)
    player = get_object_or_404(Player, id=player_id, game=game)

    # Poll the game status every second by checking if the game is started
    if game.is_started:
        # If the game has started, redirect to the player's screen
        return redirect(f"/game/{game.code}/player_screen/{player.id}/")

    # Otherwise, continue rendering the waiting room page
    return render(request, "quiz/player_wait_room.html", {"game": game, "player": player})


from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import GameSession

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import GameSession

def check_game_status(request, game_code):
    game = get_object_or_404(GameSession, code=game_code) 

    return JsonResponse({
        "is_started": game.is_started
    })





from django.shortcuts import get_object_or_404, redirect
from django.http import JsonResponse
from .models import GameSession, Player

def start_game(request, game_code):
    game = get_object_or_404(GameSession, code=game_code)
    
    if not game.is_active:
        return JsonResponse({"status": "error", "message": "Game is already finished or not active!"})

    # Set the game to started
    game.is_started = True
    game.save()

    # Start from the first question
    game.current_q_index = 0
    game.save()

    # Get the first question
    question = game.quiz.questions.all().first()

    return JsonResponse({
        "status": "success",
        "message": "Game started!",
        "redirect": f"/game/{game_code}/host_screen/"
    })







from django.shortcuts import get_object_or_404, render
from .models import GameSession, Question

# def host_screen(request, game_code):
#     # Get the GameSession object
#     game = get_object_or_404(GameSession, code=game_code)

#     # Get the current question for the game
#     question = game.quiz.questions.all()[game.current_q_index]  # Get question based on current question index
#     options = question.options.all()  # Get all options for the current question

#     game.next_question = False
#     game.save()

#     # Send the question and options to the template
#     return render(request, 'quiz/host_screen.html', {
#         'game': game,
#         'question': question,
#         'options': options,
#         'time_limit': question.time_limit  # Assuming time_limit is stored in the Question model
#     })


def host_screen(request, game_code):
    # Get the game object based on the game code
    game = get_object_or_404(GameSession, code=game_code)
    

    game.next_question = False
    game.save()
    # Ensure the game is still active and has questions
    if game.is_active:
        # Check if there are still questions left
        if game.current_q_index < game.quiz.questions.count():
            # Get the current question based on the index
            question = game.quiz.questions.all()[game.current_q_index]
            options = question.options.all()  # Get the options for the current question
            time_limit = question.time_limit  # Get the time limit for the current question
        else:
            # No more questions, redirect to end game
            return redirect('quiz:end_game', game_code=game_code)
    else:
        return redirect('quiz:end_game', game_code=game_code)
    
    return render(request, 'quiz/host_screen.html', {
        'game': game,
        'question': question,  # Pass the question object to the template
        'options': options,  # Pass the options to the template
        'time_limit': time_limit  # Pass the time limit to the template
    })




from django.shortcuts import get_object_or_404, render, redirect
from .models import GameSession, Player, Question
def player_screen(request, game_code, player_id):
    game = get_object_or_404(GameSession, code=game_code, is_active=True)
    player = get_object_or_404(Player, id=player_id, game=game)

    question = game.quiz.questions.all()[game.current_q_index]
    options = question.options.all()

    if request.method == 'POST':
        option_id = request.POST.get('option_id')
        selected_option = get_object_or_404(Option, id=option_id)
        player_answer = PlayerAnswer.objects.create(player=player, question=question, option=selected_option)

        return redirect('quiz:player_leaderboard', game_code=game_code, player_id=player_id)

    return render(request, 'quiz/player_screen.html', {
        'game': game,
        'question': question.text,
        'options': options,
        'time_limit': question.time_limit,
        'player': player,
    })


from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import Player, Question, Option, PlayerAnswer, Leaderboard
import json
import json
from django.http import JsonResponse
import json
from django.http import JsonResponse
from .models import Player, GameSession, Option, PlayerAnswer, Leaderboard

import json
from django.http import JsonResponse
from .models import Player, GameSession, Option, PlayerAnswer, Leaderboard

def submit_answer(request, game_code, player_id):
    player = Player.objects.get(id=player_id)
    game = GameSession.objects.get(code=game_code)
    current_question = game.quiz.questions.all()[game.current_q_index]

    data = json.loads(request.body)
    option_id = data.get('option_id', None)
    time_taken_ms = data.get('time_taken_ms', 0)

    if option_id:
        option = Option.objects.get(id=option_id)
        is_correct = option.is_correct
    else:
        option = None
        is_correct = False

    player_answer = PlayerAnswer.objects.create(
        player=player,
        question=current_question,
        option=option,
        is_correct=is_correct,
        time_taken_ms=int(time_taken_ms)
    )

    points = player_answer.calculate_points()
    player.score += points
    player.save()

    Leaderboard.update_or_create_leaderboard(game, player)

    correct_option = current_question.options.filter(is_correct=True).first()
    correct_text = correct_option.text if correct_option else "Unknown"

    return JsonResponse({
        "status": "success",
        "points": points,
        "correct_text": correct_text
    })



def current_question(request, game_code):
    game = get_object_or_404(GameSession, code=game_code, is_active=True)

    # Get the current question
    question = game.quiz.questions.all()[game.current_q_index]
    options = question.options.all()

    # Send the question and options to the player
    question_data = {
        "question": question.text,
        "options": [option.text for option in options],
        "time_left": question.time_limit,
    }

    return JsonResponse(question_data)

















# ============================
# Host Start Quiz
# ============================

def start_quiz(request, game_code):
    game = get_object_or_404(GameSession, code=game_code)

    if not game.is_active:
        return JsonResponse({"status": "error", "message": "Game is already finished or not active!"})

    # Set current question index to 0 to start the first question
    game.current_q_index = 0
    game.save()

    # Fetch the first question of the quiz
    question = game.quiz.questions.all().first()
    if not question:
        return JsonResponse({"status": "error", "message": "No questions available!"})

    options = question.options.all()

    # Return the question and options
    question_data = {
        "question": question.text,
        "options": [option.text for option in options],
        "time_limit": question.time_limit
    }

    return JsonResponse({
        "status": "success",
        "message": "Quiz started",
        "question": question_data,
        "game_code": game.code
    })




def end_question(request, game_code):
    game = get_object_or_404(GameSession, code=game_code)

    # After question time ends, move to leaderboard
    game.next_question = True
    game.save()

    return redirect("quiz:leaderboard", game_code=game_code)



# ============================
# Display Leaderboard
# ============================

def show_leaderboard(request, game_code):
    game = get_object_or_404(GameSession, code=game_code)
    question = game.quiz.questions.all()[game.current_q_index]

    # Fetch player answers for the current question
    answers = PlayerAnswer.objects.filter(question=question)

    leaderboard_data = {}
    for answer in answers:
        option_text = answer.option.text
        if option_text not in leaderboard_data:
            leaderboard_data[option_text] = {"correct": 0, "incorrect": 0}

        if answer.is_correct:
            leaderboard_data[option_text]["correct"] += 1
        else:
            leaderboard_data[option_text]["incorrect"] += 1

    return JsonResponse({
        "status": "success",
        "message": "Leaderboard data",
        "leaderboard": leaderboard_data
    })



# views.py

def host_leaderboard(request, game_code):
    game = get_object_or_404(GameSession, code=game_code)
    
    # Get the leaderboard data (players sorted by score)
    leaderboard = game.players.order_by('-score')  # Sort players by score (high to low)
    
    # Check if it's time to move to the next question or end the game
    if game.next_question:
        return redirect("quiz:host_screen", game_code=game_code)
    
    if game.end_game:
        return redirect("quiz:end_game", game_code=game_code)

    return render(request, "quiz/host_leaderboard.html", {"game": game, "leaderboard": leaderboard})


from django.shortcuts import get_object_or_404, render, redirect
from .models import GameSession, Player, Leaderboard
def player_leaderboard(request, game_code, player_id):
    game = get_object_or_404(GameSession, code=game_code)
    player = get_object_or_404(Player, id=player_id, game=game)

    leaderboard = game.players.order_by('-score')

    # Check if it's time to move to the next question or end the game
    if game.next_question:
        return redirect("quiz:player_screen", game_code=game_code, player_id=player.id)
    
    if game.end_game:
        return redirect("quiz:end_player_game", game_code=game.code)

    return render(request, "quiz/player_leaderboard.html", {"game": game, "leaderboard": leaderboard, "player":player})

# views.py
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import GameSession

def check_redirect_status(request, game_code):
    game = get_object_or_404(GameSession, code=game_code)
    
    # Check the game status
    if game.end_game:
        return JsonResponse({"status": "end_game"})  # Trigger redirect to end game
    elif game.next_question:
        return JsonResponse({"status": "next_question"})  # Trigger redirect to player screen

    else:
        return JsonResponse({"status": "waiting"})  # Game is still in progress


# ============================
# Host Move to Next Question
# ============================
# Function to move to the next question
from django.shortcuts import get_object_or_404, redirect
from django.http import JsonResponse
from .models import GameSession

def next_question(request, game_code):
    game = get_object_or_404(GameSession, code=game_code)

    # Check if the game is finished
    if game.current_q_index >= game.quiz.questions.count():
        game.end_game = True
        game.save()
        return JsonResponse({"status": "end_game"})

    # Update to next question
    game.current_q_index += 1
    game.next_question = True
    game.save()

    # Return status for next question
    return JsonResponse({"status": "next_question"})


from django.shortcuts import render, get_object_or_404, redirect
from .models import GameSession, Player

def end_game(request, game_code):
    game = get_object_or_404(GameSession, code=game_code, is_active=True)

    # Get the leaderboard data (players sorted by score)
    leaderboard = game.players.order_by('-score')  # Sort players by score (high to low)

    # Set the game as ended
    game.end_game = True
    game.is_active = False  # Mark the game as inactive
    game.save()

    return render(request, 'quiz/end_game.html', {
        'game': game,
        'leaderboard': leaderboard
    })


from django.shortcuts import render, get_object_or_404
from .models import GameSession

def end_player_game(request, game_code):
    game = get_object_or_404(GameSession, code=game_code, is_active=True)

    # Get the leaderboard data (players sorted by score)
    leaderboard = game.players.order_by('-score')  # Sort players by score (high to low)

    # Set the game as ended
    game.end_game = True
    game.is_active = False  # Mark the game as inactive
    game.save()

    return render(request, 'quiz/end_player_game.html', {
        'game': game,
        'leaderboard': leaderboard
    })








def join(request):
    if request.method == "POST":
        return redirect("quiz:player_screen", code=request.POST["code"])
    return render(request, "quiz/join.html")




