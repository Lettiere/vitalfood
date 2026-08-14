from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify
from apps.customers.models import Customer
from .models import Activity

@transaction.atomic
def convert_lead(lead, user):
    if lead.customer_id:
        return lead.customer, False
    customer = Customer.objects.filter(email__iexact=lead.email).first() if lead.email else None
    created = customer is None
    if created:
        base = slugify(lead.company or lead.name) or "cliente"
        slug, suffix = base, 2
        while Customer.objects.filter(slug=slug).exists(): slug, suffix = f"{base}-{suffix}", suffix + 1
        customer = Customer.objects.create(name=lead.company or lead.name, trade_name=lead.company, email=lead.email, phone=lead.phone, whatsapp=lead.whatsapp, city=lead.city, state=lead.state, slug=slug, status=Customer.Status.ACTIVE)
    lead.customer = customer
    lead.status = lead.Status.WON
    lead.converted_at = timezone.now()
    lead.save(update_fields=("customer", "status", "converted_at", "updated_at"))
    Activity.objects.create(kind="lead", object_id=lead.pk, action="Lead convertido", user=user, after={"customer_id": customer.pk})
    return customer, created
