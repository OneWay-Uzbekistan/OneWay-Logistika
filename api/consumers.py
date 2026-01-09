import json
from channels.generic.websocket import AsyncWebsocketConsumer
from django.conf import settings
from main.models import DriverProfile, Truck
from asgiref.sync import sync_to_async
from decimal import Decimal
from django.utils import timezone

class LocationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.driver_id = self.scope['url_route']['kwargs']['driver_id']
        self.driver_group_name = f'driver_{self.driver_id}'

        # Join driver group
        await self.channel_layer.group_add(
            self.driver_group_name,
            self.channel_name
        )

        await self.accept()
        print(f"WebSocket connected for driver {self.driver_id}")

    async def disconnect(self, close_code):
        # Leave driver group
        await self.channel_layer.group_discard(
            self.driver_group_name,
            self.channel_name
        )
        print(f"WebSocket disconnected for driver {self.driver_id} with code {close_code}")

    async def receive(self, text_data):
        try:
            text_data_json = json.loads(text_data)
            latitude = text_data_json.get('latitude')
            longitude = text_data_json.get('longitude')
            truck_id = text_data_json.get('truck_id')
            api_key = text_data_json.get('api_key')

            if not all([latitude is not None, longitude is not None, api_key]):
                print(f"Missing data from {self.driver_id}: latitude={latitude}, longitude={longitude}, api_key={api_key}")
                await self.send(text_data=json.dumps({
                    'error': 'Missing latitude, longitude, or API key'
                }))
                return

            if api_key != settings.API_SECRET_KEY:
                print(f"Unauthorized API Key for driver {self.driver_id}")
                await self.send(text_data=json.dumps({
                    'error': 'Unauthorized API Key'
                }))
                await self.close(code=4001) # Close with an unauthorized code
                return

            # Update driver's personal location
            await self.update_driver_location(latitude, longitude)

            # Update active truck's location if truck_id is provided
            if truck_id:
                await self.update_truck_location(truck_id, latitude, longitude)

            # Broadcast updated location to the group
            await self.channel_layer.group_send(
                self.driver_group_name,
                {
                    'type': 'location_message',
                    'driver_id': self.driver_id,
                    'latitude': str(latitude),
                    'longitude': str(longitude),
                    'truck_id': truck_id,
                    'timestamp': timezone.now().isoformat()
                }
            )
            
            await self.send(text_data=json.dumps({
                'status': 'Location updated and broadcasted'
            }))

        except json.JSONDecodeError:
            print(f"Invalid JSON received from {self.driver_id}: {text_data}")
            await self.send(text_data=json.dumps({
                'error': 'Invalid JSON format'
            }))
        except Exception as e:
            print(f"Error processing message from {self.driver_id}: {e}")
            await self.send(text_data=json.dumps({
                'error': str(e)
            }))

    async def location_message(self, event):
        # Send location data to WebSocket
        await self.send(text_data=json.dumps({
            'driver_id': event['driver_id'],
            'latitude': event['latitude'],
            'longitude': event['longitude'],
            'truck_id': event['truck_id'],
            'timestamp': event['timestamp']
        }))

    @sync_to_async
    def update_driver_location(self, latitude, longitude):
        try:
            driver_profile = DriverProfile.objects.get(id=self.driver_id)
            driver_profile.latitude = Decimal(str(latitude))
            driver_profile.longitude = Decimal(str(longitude))
            driver_profile.save()
            print(f"Driver {self.driver_id} personal location updated: Lat={latitude}, Lon={longitude}")
        except DriverProfile.DoesNotExist:
            print(f"DriverProfile with ID {self.driver_id} not found.")
        except Exception as e:
            print(f"Error updating driver {self.driver_id} location: {e}")

    @sync_to_async
    def update_truck_location(self, truck_id, latitude, longitude):
        try:
            # Ensure the truck belongs to this driver
            truck = Truck.objects.get(id=truck_id, driver_profile__id=self.driver_id, is_active=True)
            truck.latitude = Decimal(str(latitude))
            truck.longitude = Decimal(str(longitude))
            truck.last_location_update = timezone.now()
            truck.save()
            print(f"Truck {truck_id} location updated for driver {self.driver_id}: Lat={latitude}, Lon={longitude}")
        except Truck.DoesNotExist:
            print(f"Active Truck with ID {truck_id} not found for driver {self.driver_id}.")
        except Exception as e:
            print(f"Error updating truck {truck_id} location: {e}")


from main.models import Load, AdminUser

class ShippersConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        if not self.user.is_authenticated or self.user.role not in ['SUPERUSER', 'DISPATCHER', 'LOAD_FINDER']:
            await self.close()
            return

        self.room_group_name = 'shippers_room'
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()
        print(f"ShippersConsumer: User {self.user.username} connected and added to group {self.room_group_name}.")

    async def disconnect(self, close_code):
        # When a user disconnects, release any loads they had locked.
        unlocked_load_id = await self.unlock_load_for_user(self.user)
        if unlocked_load_id:
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'load_unlocked_message',
                    'load_id': unlocked_load_id,
                    'dispatcher_id': self.user.id,
                    'dispatcher_name': self.user.full_name
                }
            )

        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)
        print(f"ShippersConsumer: User {self.user.username} disconnected.")


    async def receive(self, text_data):
        data = json.loads(text_data)
        message_type = data.get('type')
        load_id = data.get('load_id')

        if message_type == 'lock_load':
            success, locked_by_user = await self.lock_load(load_id, self.user)
            if success:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'load_locked_message',
                        'load_id': load_id,
                        'dispatcher_id': self.user.id,
                        'dispatcher_name': self.user.full_name
                    }
                )
            else:
                # Send an error message back to the user who tried to lock it.
                await self.send(text_data=json.dumps({
                    'type': 'lock_error',
                    'load_id': load_id,
                    'message': f"Bu yuk allaqachon {locked_by_user} tomonidan tanlangan."
                }))

        elif message_type == 'unlock_load':
            unlocked_load_id = await self.unlock_load_for_user(self.user, load_id)
            if unlocked_load_id:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'load_unlocked_message',
                        'load_id': unlocked_load_id,
                        'dispatcher_id': self.user.id,
                        'dispatcher_name': self.user.full_name
                    }
                )
    
    # Message handlers that will be called by group_send
    async def load_locked_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'load_locked',
            'load_id': event['load_id'],
            'dispatcher_id': event['dispatcher_id'],
            'dispatcher_name': event['dispatcher_name']
        }))

    async def load_unlocked_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'load_unlocked',
            'load_id': event['load_id'],
            'dispatcher_id': event['dispatcher_id'],
            'dispatcher_name': event['dispatcher_name']
        }))

    async def load_updated(self, event):
        await self.send_json({
            'type': 'load_updated',
            'load': event['load'],
            'task': event['task'],
            'action_type': event['action_type']
        })

    async def load_created(self, event):
        await self.send_json({
            'type': 'load_created',
            'load': event['load']
        })

    async def load_assigned(self, event):
        await self.send_json({
            'type': 'load_assigned',
            'load_id': event['load_id']
        })

    async def load_cancelled_by_driver_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'load_cancelled_by_driver',
            'task_id': event['task_id'],
        }))

    async def load_completed_by_driver_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'load_completed_by_driver',
            'task_id': event['task_id'],
        }))
    
    async def cancellation_acknowledged_message(self, event):
        await self.send(text_data=json.dumps({
            'type': 'cancellation_acknowledged',
            'task_id': event['task_id'],
            'load': event['load'],
        }))

    # Database methods
    @sync_to_async
    def lock_load(self, load_id, user):
        try:
            # First, release any other load this user might have locked
            Load.objects.filter(locked_by=user).update(locked_by=None, locked_at=None)

            # Now, try to lock the new load
            load = Load.objects.get(id=load_id)
            if load.locked_by is None:
                load.locked_by = user
                load.locked_at = timezone.now()
                load.save()
                return True, None
            else:
                return False, load.locked_by.full_name
        except Load.DoesNotExist:
            return False, None

    @sync_to_async
    def unlock_load_for_user(self, user, load_id=None):
        # If a specific load_id is provided, only unlock that one if it belongs to the user
        if load_id:
            try:
                load = Load.objects.get(id=load_id, locked_by=user)
                load.locked_by = None
                load.locked_at = None
                load.save()
                return load.id
            except Load.DoesNotExist:
                return None # User didn't own this lock, or it doesn't exist
        # If no load_id is provided, unlock all loads locked by this user (e.g., on disconnect)
        else:
            loads_unlocked = Load.objects.filter(locked_by=user)
            if loads_unlocked.exists():
                # For simplicity, we assume one user locks one load, so we take the first
                unlocked_load_id = loads_unlocked.first().id
                loads_unlocked.update(locked_by=None, locked_at=None)
                return unlocked_load_id
        return None


class DriverNotificationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.driver_id = self.scope['url_route']['kwargs']['driver_id']
        self.group_name = f'driver_notifications_{self.driver_id}'

        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()
        print(f"DriverNotificationConsumer: WebSocket connected for driver {self.driver_id}")

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )
        print(f"DriverNotificationConsumer: WebSocket disconnected for driver {self.driver_id}")

    async def receive(self, text_data):
        data = json.loads(text_data)
        action = data.get('action')

        if action == 'get_assigned_loads':
            await self.send_existing_tasks()

    async def send_existing_tasks(self):
        try:
            assigned_tasks = await self.get_assigned_tasks_for_driver()
            # Send all tasks in a single message
            tasks_payload = [await self.serialize_task(task) for task in assigned_tasks]
            await self.send(text_data=json.dumps({
                'type': 'initial_assigned_loads',
                'loads': tasks_payload
            }))
            print(f"Sent {len(assigned_tasks)} existing tasks to driver {self.driver_id}")
        except Exception as e:
            print(f"Error sending existing tasks: {e}")

    @sync_to_async
    def get_assigned_tasks_for_driver(self):
        from main.models import Task, DriverProfile
        try:
            driver = DriverProfile.objects.get(id=self.driver_id)
        except DriverProfile.DoesNotExist:
            return []

        all_my_truck_ids = list(driver.trucks.values_list('id', flat=True))

        tasks = Task.objects.filter(
            truck_id__in=all_my_truck_ids,
            status='ASSIGNED'
        ).select_related('truck__driver_profile', 'load__client', 'client')
        return list(tasks)

    @sync_to_async
    def serialize_task(self, task):
        from .serializers import ReadOnlyTaskSerializer
        return ReadOnlyTaskSerializer(task).data

    async def load_assigned(self, event):
        await self.send(text_data=json.dumps({
            'type': 'load_assigned',
            'load': event['load']
        }))

    async def load_unassigned(self, event):
        await self.send(text_data=json.dumps({
            'type': 'load_unassigned',
            'load': event['load']
        }))

    async def driver_status_update(self, event):
        """
        Handler for sending driver status updates to the client.
        """
        message = event['message']
        await self.send(text_data=json.dumps(message))
