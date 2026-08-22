TRACKING_KEYS = ("utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "gclid")

def capture_lead_tracking(request):
    tracking = {key: request.GET.get(key, "")[:200] for key in TRACKING_KEYS if request.GET.get(key)}
    if tracking:
        tracking.update(landing_page=request.get_full_path()[:500], referrer=request.META.get("HTTP_REFERER", "")[:500])
        request.session["lead_tracking"] = tracking

def save_public_lead(request, form, *, source):
    lead = form.save(commit=False); lead.source = source
    for key, value in request.session.pop("lead_tracking", {}).items(): setattr(lead, key, value)
    lead.save()
    return lead
