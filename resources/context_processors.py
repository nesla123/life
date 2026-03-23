from .models import CATEGORY_CHOICES, Notification


def categories_processor(request):
    unread_notifications = 0
    if request.user.is_authenticated:
        unread_notifications = Notification.objects.filter(
            user=request.user, is_read=False
        ).count()
    return {
        'ALL_CATEGORIES': CATEGORY_CHOICES,
        'unread_notifications': unread_notifications,
    }
