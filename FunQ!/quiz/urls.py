from django.urls import re_path
from django.urls import path
from . import views
from . import consumers

app_name = 'quiz'  # Add this line


urlpatterns = [
    # Basic app pages
    path("", views.home, name="home"),
    path("signup/", views.signup, name="signup"),
    path("login/", views.login_view, name="login"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("create/", views.create_quiz, name="create_quiz"),

    # Host flow
    path("game/<int:quiz_id>/create/", views.host_create_game,
         name="host_create_game"),  # Create a game by the host
    path("game/<str:code>/host/", views.host_lobby,
         name="host_lobby"),  # Host lobby page
    # path("game/<str:game_code>/start/", views.host_start_game, name="start_game"), # Start the game
    path("game/<str:code>/players.json",
         views.lobby_players_api, name="lobby_players_api"),



    # Player join flow
    # Join game page (enter code and nickname)
    path("game/join/", views.join_game, name="join_game"),
    path("game/<str:code>/wait/<int:player_id>/",
         views.player_wait_room, name="player_wait_room"),
    # Player waiting room

    # Host starts the quiz
    # path('game/<str:game_code>/start/', views.start_quiz, name='start_quiz'),


    path('game/<str:game_code>/start/', views.start_game, name='start_game'),
#     path("game/<str:game_code>/host_screen/",
#          views.host_screen, name="host_screen"),
#     path('game/<str:game_code>/player_screen/',
#          views.player_screen, name='player_screen'),

    # Players submit answers
    path('game/<str:game_code>/player/<int:player_id>/submit/',
         views.submit_answer, name='submit_answer'),

    path("game/<str:game_code>/current_question.json",
         views.current_question, name="current_question"),

    # Show leaderboard after each question
    path('game/<str:game_code>/leaderboard/',
         views.show_leaderboard, name='show_leaderboard'),

    # Host moves to next question
#     path('game/<str:game_code>/next/', views.next_question, name='next_question'),
    path("game/<str:game_code>/check_status/", views.check_game_status, name="check_game_status"),

    path('game/<str:game_code>/host_screen/', views.host_screen, name='host_screen'),
    path('game/<str:game_code>/host_leaderboard/', views.host_leaderboard, name='host_leaderboard'),
    path('game/<str:game_code>/player_screen/<int:player_id>/', views.player_screen, name='player_screen'),
#     path('game/<str:game_code>/player_leaderboard/', views.player_leaderboard, name='player_leaderboard'),
    path('game/<str:game_code>/check_redirect_status/', views.check_redirect_status, name='check_redirect_status'),
    path('game/<str:game_code>/next_question/', views.next_question, name='next_question'),

#     path('game/<str:game_code>/player_screen/<int:player_id>/', views.player_screen, name='player_screen'),
    path('game/<str:game_code>/player_leaderboard/<int:player_id>/', views.player_leaderboard, name='player_leaderboard'),

    path('game/<str:game_code>/submit_answer/<int:player_id>/', views.submit_answer, name='submit_answer'),

    path('game/<str:game_code>/end_game/', views.end_game, name='end_game'),
    path('game/<str:game_code>/end_player_game/', views.end_player_game, name='end_player_game'),

]


# quiz/urls.py

from django.urls import re_path
from . import consumers

websocket_urlpatterns = [
    re_path(r'ws/game/(?P<game_code>\w+)/$', consumers.GameConsumer.as_asgi()),  # WebSocket URL
]

