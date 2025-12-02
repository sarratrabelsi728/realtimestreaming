from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

def push_event_local(event):
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        "events_group",
        {
            "type": "send_event",
            "data": event
        }
    )
