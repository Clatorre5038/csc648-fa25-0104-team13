from .models import Listing

def categories_processor(request):
    return {
        'categories': [cat[0] for cat in Listing.CATEGORY_CHOICES]
    }

def search_history(request):
    return {
        'search_history': request.session.get('search_history', [])
    }