from django.shortcuts import render

# Create your views here.
import json
from datetime import timedelta
from django.http import JsonResponse, HttpResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.utils.html import escape
from .models import Paste
from .utils import get_now

def home(request):
    paste_url = None

    if request.method == "POST":
        content = request.POST.get("content", "").strip()
        ttl = request.POST.get("ttl")
        max_views = request.POST.get("max_views")

        expires_at = None
        if ttl:
            expires_at = get_now(request) + timedelta(seconds=int(ttl))

        paste = Paste.objects.create(
            content=content,
            expires_at=expires_at,
            max_views=int(max_views) if max_views else None
        )

        paste_url = f"/p/{paste.id}"

    return render(request, "home.html", {"paste_url": paste_url})




def healthz(request):
    return JsonResponse({"ok": True})


@csrf_exempt
def create_paste(request):
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    try:
        data = json.loads(request.body)
        content = data.get("content", "").strip()
        if not content:
            return JsonResponse({"error": "content required"}, status=400)

        ttl = data.get("ttl_seconds")
        max_views = data.get("max_views")

        expires_at = None
        if ttl is not None:
            if not isinstance(ttl, int) or ttl < 1:
                return JsonResponse({"error": "invalid ttl_seconds"}, status=400)
            expires_at = get_now(request) + timedelta(seconds=ttl)

        if max_views is not None and (not isinstance(max_views, int) or max_views < 1):
            return JsonResponse({"error": "invalid max_views"}, status=400)

        paste = Paste.objects.create(
            content=content,
            expires_at=expires_at,
            max_views=max_views,
        )

        return JsonResponse({
            "id": str(paste.id),
            "url": f"/p/{paste.id}"
        }, status=201)

    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid json"}, status=400)


def get_paste_api(request, id):
    now = get_now(request)
    try:
        paste = Paste.objects.get(id=id)
    except Paste.DoesNotExist:
        raise Http404

    if paste.is_expired(now):
        raise Http404

    paste.views += 1
    paste.save()

    return JsonResponse({
        "content": paste.content,
        "remaining_views": None if paste.max_views is None else max(paste.max_views - paste.views, 0),
        "expires_at": paste.expires_at
    })


def view_paste_html(request, id):
    now = get_now(request)
    try:
        paste = Paste.objects.get(id=id)
    except Paste.DoesNotExist:
        raise Http404

    if paste.is_expired(now):
        raise Http404

    paste.views += 1
    paste.save()

    return HttpResponse(
        f"<pre>{escape(paste.content)}</pre>",
        content_type="text/html"
    )
