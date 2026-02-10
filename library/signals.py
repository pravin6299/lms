from django.db.models.signals import pre_save
from django.dispatch import receiver

from .models import BorrowRequest

__all__ = []  # signals are registered via ready()


@receiver(pre_save, sender=BorrowRequest)
def borrow_request_copy_tracking(sender, instance: BorrowRequest, **kwargs) -> None:
    """Adjust book.available_copies when status changes to APPROVED or RETURNED."""
    if instance.pk is None:
        return
    try:
        old = BorrowRequest.objects.get(pk=instance.pk)
    except BorrowRequest.DoesNotExist:
        return
    book = instance.book
    if old.status != instance.status:
        if instance.status == BorrowRequest.Status.APPROVED:
            if book.available_copies > 0:
                book.available_copies -= 1
                book.save(update_fields=['available_copies'])
        elif instance.status == BorrowRequest.Status.RETURNED:
            if book.available_copies < book.total_copies:
                book.available_copies += 1
                book.save(update_fields=['available_copies'])
