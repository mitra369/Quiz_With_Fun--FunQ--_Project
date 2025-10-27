

from django.db import models
from django.contrib.auth.models import User
import random
import string

# ============================
# Quiz and Related Models
# ============================


# class Quiz(models.Model):
#     title = models.CharField(max_length=200)
#     description = models.TextField(blank=True)
#     user = models.ForeignKey(
#         User, on_delete=models.CASCADE, related_name='quizzes', null=True, blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return self.title


# class Question(models.Model):
#     text = models.CharField(max_length=500)
#     quiz = models.ForeignKey(
#         Quiz, on_delete=models.CASCADE, related_name='questions')
#     time_limit = models.IntegerField()  # In seconds
#     points = models.IntegerField()

#     def __str__(self):
#         return self.text


# class Option(models.Model):
#     text = models.CharField(max_length=255)
#     is_correct = models.BooleanField(default=False)
#     question = models.ForeignKey(
#         Question, on_delete=models.CASCADE, related_name='options')

#     def __str__(self):
#         return self.text

class Quiz(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quizzes',null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Question(models.Model):
    text = models.CharField(max_length=500)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    time_limit = models.IntegerField()  # In seconds
    points = models.IntegerField()

    def __str__(self):
        return self.text


class Option(models.Model):
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')

    def __str__(self):
        return self.text

# ============================
# Game Play Models
# ============================

def generate_random_code():
    """Generates a random code for the game"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))


class GameSession(models.Model):
    quiz = models.ForeignKey(
        Quiz, on_delete=models.CASCADE, related_name="games")
    # room code with default
    code = models.CharField(max_length=8, unique=True,
                            default=generate_random_code)
    host = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="hosted_games")
    is_active = models.BooleanField(default=True)
    # New attribute to track if the game has started
    is_started = models.BooleanField(default=False)
    next_question = models.BooleanField(default=False)
    end_game = models.BooleanField(default=False)
    current_q_index = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Game: {self.code}"


class Player(models.Model):
    game = models.ForeignKey(
        GameSession, on_delete=models.CASCADE, related_name="players")
    nickname = models.CharField(max_length=20)
    score = models.FloatField(default=0.0)

    joined_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nickname

    @classmethod
    def create_unique_nickname(cls, game, nickname):
        """Creates a unique nickname for the player. If the nickname is taken, appends a number."""
        unique_nickname = nickname
        counter = 1
        while cls.objects.filter(game=game, nickname=unique_nickname).exists():
            unique_nickname = f"{nickname}{counter}"
            counter += 1
        return unique_nickname


class PlayerAnswer(models.Model):
    player = models.ForeignKey(
        Player, on_delete=models.CASCADE, related_name="answers")
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    option = models.ForeignKey(
        Option, on_delete=models.CASCADE, null=True, blank=True)
    is_correct = models.BooleanField(default=False)
    # For calculating the speed bonus
    time_taken_ms = models.IntegerField(default=0)
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.player.nickname} answer to {self.question.text}"

    def calculate_points(self):
        """Calculates points for the player based on the answer"""
        print(f"Calculating points for player: {self.player.nickname}")
        print(f"Answer correct: {self.is_correct}, Question points: {self.question.points}")
        
        question = self.question

        if self.is_correct:
            # # Simply return the points of the question
            # points = self.question.points
            # print(f"Points awarded: {points}")
            # return points
            time_left = question.time_limit - self.time_taken_ms / 1000  # Convert ms to seconds
            points =  self.question.points + time_left*100
            return points
            time_left = question.time_limit - self.time_taken_ms / 1000  # Convert ms to seconds
            points = (10 * self.question.points) + time_left
            return points
        else:
            print("Answer is incorrect. Points awarded: 0")
            return 0


class Leaderboard(models.Model):
    game = models.ForeignKey(
        GameSession, on_delete=models.CASCADE, related_name="leaderboards")
    player = models.ForeignKey(
        Player, on_delete=models.CASCADE, related_name="leaderboards")
    total_points = models.IntegerField(default=0)

    def __str__(self):
        return f"Leaderboard for {self.game.code} - {self.player.nickname}"

    @classmethod
    def update_or_create_leaderboard(cls, game, player):
        """Update or create leaderboard entry for a player"""
        total_points = player.score
        leaderboard, created = cls.objects.update_or_create(
            game=game, player=player,
            defaults={'total_points': total_points}
        )
        return leaderboard


from django.contrib.auth.forms import UserCreationForm


class SignupForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
