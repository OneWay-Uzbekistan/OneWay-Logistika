import json
import redis
from channels.generic.websocket import AsyncWebsocketConsumer
from django.conf import settings
from main.models import DriverProfile, Truck, Load, AdminUser
from asgiref.sync import sync_to_async
from decimal import Decimal
from django.utils import timezone

DASHBOARD_GROUP_NAME = "dashboard_map"

# Establish a connection to Redis
redis_conn = redis.Redis(host=settings.CHANNEL_LAYERS['default']['CONFIG']['hosts'][0][0],
                         port=settings.CHANNEL_LAYERS['default']['CONFIG']['hosts'][0][1], 
                         db=0, decode_responses=True)

class LocationConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.driver_id = self.scope['url_route']['kwargs']['driver_id']
        self.driver_group_name = f'driver_{self.driver_id}'

        await self.channel_layer.group_add(
            self.driver_group_name,
            self.channel_name
        )
        await self.channel_layer.group_add(
            DASHBOARD_GROUP_NAME,
            self.channel_name
        )

        await self.accept()
        print(f"WebSocket connected for driver {self.driver_id}")

        # Send a connection established message to the client
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': 'Successfully connected to location service.'
        }))

    async def disconnect(self, close_code):
        # On disconnect, remove the driver's location from Redis
        redis_conn.delete(f"driver:{self.driver_id}:location")
        
        await self.channel_layer.group_send(
            DASHBOARD_GROUP_NAME,
            {
                'type': 'driver_offline',
                'driver_id': self.driver_id,
            }
        )

        await self.channel_layer.group_discard(
            self.driver_group_name,
            self.channel_name
        )
        await self.channel_layer.group_discard(
            DASHBOARD_GROUP_NAME,
            self.channel_name
        )
        print(f"WebSocket disconnected for driver {self.driver_id} with code {close_code}")

    async def receive(self, text_data):
        try:
            text_data_json = json.loads(text_data)
            latitude = text_data_json.get('latitude')
            longitude = text_data_json.get('longitude')
            api_key = text_data_json.get('api_key')

            if not all([latitude is not None, longitude is not None, api_key]):
                await self.send_error('Missing latitude, longitude, or API key')
                return

            # if api_key != settings.API_SECRET_KEY:
            #     await self.send_error('Unauthorized API Key')
            #     await self.close(code=4001)
            #     return
            
            # --- REDIS IMPLEMENTATION ---
            # Save location to Redis instead of the database
            location_data = {
                'latitude': latitude,
                'longitude': longitude,
                'timestamp': timezone.now().isoformat()
            }
            redis_conn.hset(f"driver:{self.driver_id}:location", mapping=location_data)
            # --- END REDIS IMPLEMENTATION ---

            # Prepare location data for broadcasting
            broadcast_data = {
                'type': 'driver_location_update',
                'driver_id': self.driver_id,
                'latitude': latitude,
                'longitude': longitude,
            }

            # Broadcast updated location to the global dashboard group
            await self.channel_layer.group_send(DASHBOARD_GROUP_NAME, broadcast_data)
            
            await self.send(text_data=json.dumps({'status': 'Location updated in Redis and broadcasted'}))

        except json.JSONDecodeError:
            await self.send_error('Invalid JSON format')
        except Exception as e:
            await self.send_error(str(e))
    
    async def send_error(self, message):
        print(f"Error for driver {self.driver_id}: {message}")
        await self.send(text_data=json.dumps({'error': message}))
    
    # These handlers are now only for messages sent TO this consumer group, which we don't use for this logic.
    async def driver_location_update(self, event):
        pass

    async def driver_offline(self, event):
        pass

# This is a new consumer specifically for the dashboard map
class MapDashboardConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add(DASHBOARD_GROUP_NAME, self.channel_name)
        await self.accept()
        print("MapDashboardConsumer connected and added to group.")

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(DASHBOARD_GROUP_NAME, self.channel_name)
        print("MapDashboardConsumer disconnected.")

    # This handler receives messages broadcasted to the DASHBOARD_GROUP_NAME
    async def driver_location_update(self, event):
        # Forward the driver-centric location update to the connected client (the dashboard)
        await self.send(text_data=json.dumps({
            'type': 'driver_location_update',
            'driver_id': event['driver_id'],
            'latitude': event['latitude'],
            'longitude': event['longitude'],
        }))
        
    # This handler receives the offline message
    async def driver_offline(self, event):
        # Forward the offline notification to the client
        await self.send(text_data=json.dumps({
            'type': 'driver_offline',
            'driver_id': event['driver_id']
        }))



# --- The rest of the consumers remain unchanged ---

class ShippersConsumer(AsyncWebsocketConsumer):
    LOCK_EXPIRATION_SECONDS = 30 # Set lock expiry to 30 seconds

    async def connect(self):
        self.user = self.scope["user"]
        if not self.user.is_authenticated or self.user.role not in ['SUPERUSER', 'DISPATCHER', 'LOAD_FINDER']:
            await self.close()
            return

        self.room_group_name = 'shippers_room'
        self.locked_load_id = None # Track the load locked by this specific connection
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()
        print(f"ShippersConsumer: User {self.user.username} connected and added to group {self.room_group_name}.")

    async def disconnect(self, close_code):
        # When a user disconnects, release the specific load they had locked in this session.
        if self.locked_load_id:
            unlocked = await self._unlock_load(self.locked_load_id, self.user)
            if unlocked:
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'load_unlocked_message',
                        'load_id': self.locked_load_id,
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
            # First, release any previous lock held by this same connection
            if self.locked_load_id and self.locked_load_id != load_id:
                await self._unlock_load(self.locked_load_id, self.user)

            # Try to acquire the new lock
            success, locked_by_user_info = await self._lock_load(load_id, self.user)
            if success:
                self.locked_load_id = load_id # Track the successfully locked load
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
                # If locking failed, send an error message back to the user who tried to lock it.
                await self.send(text_data=json.dumps({
                    'type': 'lock_error',
                    'load_id': load_id,
                    'message': f"Bu yuk allaqachon {locked_by_user_info} tomonidan tanlangan."
                }))

        elif message_type == 'unlock_load':
            unlocked = await self._unlock_load(load_id, self.user)
            if unlocked:
                self.locked_load_id = None # Untrack the load
                await self.channel_layer.group_send(
                    self.room_group_name,
                    {
                        'type': 'load_unlocked_message',
                        'load_id': load_id,
                        'dispatcher_id': self.user.id,
                        'dispatcher_name': self.user.full_name
                    }
                )
    
    # New Redis-based locking methods
    async def _lock_load(self, load_id, user):
        """Tries to acquire a lock for a given load_id using Redis."""
        return await sync_to_async(self._perform_redis_lock)(load_id, user)

    def _perform_redis_lock(self, load_id, user):
        """Synchronous Redis lock logic."""
        key = f"load_lock:{load_id}"
        # Store user_id and full_name together, separated by a colon
        value = f"{user.id}:{user.full_name}" 
        
        # Atomically set the key if it does not exist, with an expiration.
        if redis_conn.set(key, value, nx=True, ex=self.LOCK_EXPIRATION_SECONDS):
            return True, None # Lock acquired successfully
        else:
            # Lock is already held, get the current holder's info
            holder_info = redis_conn.get(key)
            if holder_info:
                # Return the full name of the holder
                return False, holder_info.split(':', 1)[-1] 
            return False, "Noma'lum" # Fallback

    async def _unlock_load(self, load_id, user):
        """Releases a lock for a given load_id using Redis, ensuring the user owns the lock."""
        return await sync_to_async(self._perform_redis_unlock)(load_id, user)

    def _perform_redis_unlock(self, load_id, user):
        """Synchronous Redis unlock logic."""
        key = f"load_lock:{load_id}"
        # Use a transaction to ensure atomicity of get-and-delete
        with redis_conn.pipeline() as pipe:
            try:
                pipe.watch(key) # Watch the key for changes
                lock_value = pipe.get(key)
                if lock_value and lock_value.startswith(f"{user.id}:"):
                    pipe.multi()
                    pipe.delete(key)
                    pipe.execute()
                    return True # Unlock successful
                pipe.unwatch()
            except redis.exceptions.WatchError:
                 # The key was changed by another client. The transaction failed.
                return False
        return False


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
        await self.send(text_data=json.dumps({
            'type': 'load_updated',
            'load': event['load'],
            'task': event['task'],
            'action_type': event['action_type']
        }))

    async def load_created(self, event):
        await self.send(text_data=json.dumps({
            'type': 'load_created',
            'load': event['load']
        }))

    async def load_assigned(self, event):
        await self.send(text_data=json.dumps({
            'type': 'load_assigned',
            'load_id': event['load_id']
        }))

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
            # Send only the IDs of the tasks
            task_ids = [task.id for task in assigned_tasks]
            await self.send(text_data=json.dumps({
                'type': 'initial_assigned_loads',
                'load_ids': task_ids
            }))
            print(f"Sent {len(task_ids)} existing task IDs to driver {self.driver_id}")
        except Exception as e:
            print(f"Error sending existing task IDs: {e}")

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
        # The 'load' event now contains the serialized task data
        task_data = event.get('load', {})
        task_id = task_data.get('id')
        if task_id:
            await self.send(text_data=json.dumps({
                'type': 'load_assigned',
                'load_id': task_id
            }))

    async def load_unassigned(self, event):
        # The 'load' event contains the serialized task data, we only need the id
        task_data = event.get('load', {})
        task_id = task_data.get('id')
        if task_id:
            await self.send(text_data=json.dumps({
                'type': 'load_unassigned',
                'load_id': task_id
            }))

    async def driver_status_update(self, event):
        """
        Handler for sending driver status updates to the client.
        """
        message = event['message']
        await self.send(text_data=json.dumps(message))
