# main/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import json

from .models import DriverProfile

@receiver(post_save, sender=DriverProfile)
def driver_status_changed(sender, instance, created, **kwargs):
    """
    Sends a WebSocket message to the driver when their 'is_blocked' status changes.
    """
    update_fields = kwargs.get('update_fields', None)
    
    # We fire the signal if:
    # 1. The object is newly created.
    # 2. It's a full save (update_fields is None), so we can't know what changed.
    # 3. 'is_blocked' is explicitly in the list of updated fields.
    if created or update_fields is None or 'is_blocked' in update_fields:
        print(f"Driver {instance.id} 'is_blocked' status updated or user created. New status: {instance.is_blocked}")
        
        channel_layer = get_channel_layer()
        group_name = f'driver_notifications_{instance.id}'
        
        message = {
            'type': 'driver_status_update',
            'is_blocked': instance.is_blocked
        }
        
        async_to_sync(channel_layer.group_send)(
            group_name,
            {
                'type': 'driver_status_update',
                'message': message
            }
        )
        print(f"Sent 'driver_status_update' to group {group_name}")