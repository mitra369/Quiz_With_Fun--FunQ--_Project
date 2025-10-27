import json
from channels.generic.websocket import AsyncWebsocketConsumer

class GameConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.game_code = self.scope['url_route']['kwargs']['game_code']
        self.room_group_name = f'game_{self.game_code}'

        # Join the WebSocket group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # Leave the WebSocket group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # Receive message from WebSocket
    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        action = text_data_json['action']

        if action == "next_question":
            # Handle the next question action (you could update the game state here)
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'game_next_question',
                    'game_code': self.game_code
                }
            )

    # Receive message from room group
    async def game_next_question(self, event):
        game_code = event['game_code']

        # Send message to WebSocket
        await self.send(text_data=json.dumps({
            'game_state': 'started',
            'game_code': game_code
        }))
