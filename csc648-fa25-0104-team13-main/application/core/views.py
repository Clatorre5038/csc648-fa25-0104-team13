from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.db.models import Q
from .models import Listing, LostFound, Transaction
from .forms import ListingForm, LostFoundForm, SignupForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.contrib.auth.hashers import make_password
from datetime import timedelta
from django.utils import timezone
from django.shortcuts import get_object_or_404
from .models import RegisteredUser, Message
from decimal import Decimal, InvalidOperation
from django.views.decorators.http import require_POST
from .models import Review
from .forms import ReviewForm
from .models import Image
from PIL import Image as PilImage
from io import BytesIO
from django.core.files.base import ContentFile
import pillow_heif
pillow_heif.register_heif_opener()
from django.shortcuts import render
from .models import Listing


def home(request):

    qs = Listing.objects.filter(
        listing_status='Active',
        is_approved=True,
        images__is_thumbnail=True,
        images__thumbnail__isnull=False
    ).distinct()

    # pick six at random
    featured_listings = qs.order_by('?')[:6]

    # categories for nav
    categories = [cat[0] for cat in Listing.CATEGORY_CHOICES]

    return render(request, 'core/home.html', {
        'categories': categories,
        'featured_listings': featured_listings,
    })

def aboutus(request):
    return render(request, 'core/aboutus.html')


def listing_detail(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    seller = listing.seller

    # If user is seller, just show warning in template, do NOT redirect
    is_own_listing = request.user == listing.seller if request.user.is_authenticated else False

    return render(request, 'core/listing_detail.html', {
        'listing': listing,
        'seller': seller,
        'is_own_listing': is_own_listing,
    })

@login_required
def start_payment(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id)
    user    = request.user

    # Only allow payment on active listings
    if listing.listing_status != "Active":
        return redirect('listing_detail', listing_id=listing_id)

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        total_price    = listing.price  # Decimal

        # Set defaults
        paid_by_points = Decimal('0')
        paid_by_cash   = Decimal('0')

        # 1) Full Gator Points
        if payment_method == "Gator Points":
            # must cover full price
            if user.gator_points < total_price:
                return render(request, 'core/payment.html', {
                    'listing':      listing,
                    'seller':       listing.seller,
                    'buyer_points': user.gator_points,
                    'error':        'Not enough Gator Points to pay in full.'
                })
            paid_by_points = total_price
            paid_by_cash   = Decimal('0')

        # 2) Full Cash
        elif payment_method == "Cash":
            paid_by_points = Decimal('0')
            paid_by_cash   = total_price

        # 3) Split
        elif payment_method == "Split":
            gp_input = request.POST.get('gator_points', '0').strip()
            try:
                paid_by_points = Decimal(gp_input)
            except InvalidOperation:
                paid_by_points = Decimal('0')

            # clamp
            if paid_by_points < 0:
                paid_by_points = Decimal('0')
            if paid_by_points > total_price:
                paid_by_points = total_price

            # guard
            if paid_by_points > user.gator_points:
                return render(request, 'core/payment.html', {
                    'listing':      listing,
                    'seller':       listing.seller,
                    'buyer_points': user.gator_points,
                    'error':        'Not enough Gator Points for that split amount.'
                })
            paid_by_cash = total_price - paid_by_points

        # 4) Fallback (shouldn't happen)
        else:
            paid_by_points = Decimal('0')
            paid_by_cash   = total_price

        # Create the transaction
        txn = Transaction.objects.create(
            buyer             = user,
            seller            = listing.seller,
            listing           = listing,
            total_price       = total_price,
            transaction_status= "Pending",
            payment_method    = payment_method,
            paid_by_points    = paid_by_points,
            paid_by_cash      = paid_by_cash,
            is_picked_up      = False
        )

        # Mark listing sold
        listing.listing_status = "Sold"
        listing.save()

        # Deduct user points if used
        if paid_by_points > 0:
            user.gator_points -= int(paid_by_points)
            user.save()

        return redirect('profile')

    # GET → just show the form
    return render(request, 'core/payment.html', {
        'listing':      listing,
        'seller':       listing.seller,
        'buyer_points': user.gator_points,
    })

def search_results(request):
    search_text = request.GET.get('q', '')
    category = request.GET.get('category', '')
    condition = request.GET.get('condition', '')
    price_range = request.GET.get('price_range', '') 
    date_range = request.GET.get('date_range', '')
    sort_order = request.GET.get('sort_price', '')
    search_text = request.GET.get('q', '').strip()
    search_text = search_text[:40]

    listings = Listing.objects.filter(listing_status='Active', is_approved=True)
    
    if search_text:
        listings = listings.filter(
            Q(title__icontains=search_text) |
            Q(description__icontains=search_text)
        )

    if category:
        listings = listings.filter(category=category)

    if condition:
        if condition == "Slightly Used":
            listings = listings.filter(condition__in=["New", "Slightly Used"])
        elif condition == "Used":
            listings = listings.filter(condition__in=["New", "Slightly Used", "Used"])
        else:
            listings = listings.filter(condition="New")

    # Store search history
    if search_text:
        history = request.session.get('search_history', [])
        if search_text not in history:
            history.insert(0, search_text)
            history = history[:5]
            request.session['search_history'] = history

    if price_range == '0-50':
        listings = listings.filter(price__gte=0, price__lte=50)
    elif price_range == '50-200':
        listings = listings.filter(price__gte=50, price__lte=200)
    elif price_range == '200-500':
        listings = listings.filter(price__gte=200, price__lte=500)
    elif price_range == '500+':
        listings = listings.filter(price__gte=500)

    if date_range:
        try:
            days = int(date_range)
            threshold_date = timezone.now() - timedelta(days=days)
            listings = listings.filter(date_listed__gte=threshold_date)
        except ValueError:
            pass

    if sort_order == 'asc':
        listings = listings.order_by('price')
    elif sort_order == 'desc':
        listings = listings.order_by('-price')

    all_categories = [cat[0] for cat in Listing.CATEGORY_CHOICES]

    return render(request, 'core/search_results.html', {
        'listings': listings,
        'categories': all_categories,
        'search_history': request.session.get('search_history', [])

    })

from .models import Review  # make sure this is at the top

@login_required
def profile_view(request):
    user = request.user

    # 1. Active Listings (only unsold ones for seller)
    active_listings = Listing.objects.filter(seller=user, listing_status='Active')

    # 2. Sales Pending (you are the seller + not picked up)
    sales_pending = Transaction.objects.filter(
        seller=user,
        transaction_status='Pending',
        is_picked_up=False
    )

    # 3. Items Sold (you are the seller + picked up)
    sold_items = Transaction.objects.filter(
        seller=user,
        transaction_status='Completed',
        is_picked_up=True
    )

    # 4. Items to Be Picked Up (you are the buyer + pending pickup)
    to_pick_up = Transaction.objects.filter(
        buyer=user,
        transaction_status='Pending',
        is_picked_up=False,
        payment_method__in=['Cash', 'Split']
    )

    # 5. Items Bought (you are the buyer + fully paid with points or picked up)
    bought_items = Transaction.objects.filter(
        buyer=user
    ).filter(
        Q(payment_method='Gator Points', transaction_status='Pending') |
        Q(transaction_status='Completed', is_picked_up=True)
    ).distinct()

    # Reviews received by the current user (as seller)
    received_reviews = Review.objects.filter(reviewed_user=user).order_by('-created_at')
    cumulative_rating = None

    if received_reviews.exists():
        total = 0
        weight_sum = 0
        for idx, review in enumerate(received_reviews):
            weight = max(1.0 - (idx * 0.1), 0.1)
            total += review.rating * weight
            weight_sum += weight
        cumulative_rating = round(total / weight_sum, 2)

    return render(request, 'core/profile.html', {
        'user': user,
        'active_listings': active_listings,
        'sales_pending': sales_pending,
        'sold_items': sold_items,
        'to_pick_up': to_pick_up,
        'bought_items': bought_items,
        'cumulative_rating': cumulative_rating,
        'received_reviews': received_reviews,
    })


@login_required
def add_listing(request):
    if request.method == 'POST':
        form = ListingForm(request.POST)
        images = request.FILES.getlist('images')
        thumbnail_index = int(request.POST.get('thumbnail_index', 0))

        MAX_IMAGE_SIZE_MB = 5
        ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp', 'image/heic']

        # 1. Check image count
        if len(images) > 4:
            return render(request, 'core/add_listing.html', {
                'form': form,
                'error': 'You can upload up to 4 images only.'
            })

        # 2. Check each file for type and size
        for file in images:
            if file.content_type not in ALLOWED_IMAGE_TYPES:
                return render(request, 'core/add_listing.html', {
                    'form': form,
                    'error': 'Only JPEG, PNG, and WebP images are allowed.'
                })

            if file.size > MAX_IMAGE_SIZE_MB * 1024 * 1024:
                return render(request, 'core/add_listing.html', {
                    'form': form,
                    'error': f'Each image must be under {MAX_IMAGE_SIZE_MB}MB.'
                })

        # 3. Save listing if valid
        if form.is_valid():
            listing = form.save(commit=False)
            listing.seller = request.user
            listing.listing_status = 'Active'
            listing.save()
            form.save_m2m()

            for idx, img in enumerate(images):
                image_obj = Image.objects.create(
                    listing=listing,
                    image_type='Listing',
                    original=img,
                    is_thumbnail=(idx == thumbnail_index)
                )

                # 4. Generate compressed thumbnail
                if idx == thumbnail_index:
                    from PIL import Image as PilImage
                    from io import BytesIO
                    from django.core.files.base import ContentFile

                    pil_img = PilImage.open(img).convert('RGB')  # ensure JPEG-safe mode
                    pil_img.thumbnail((300, 300))
                    thumb_io = BytesIO()
                    pil_img.save(thumb_io, format='JPEG', quality=85)
                    thumb_file = ContentFile(thumb_io.getvalue(), name=f"thumb_{img.name}")
                    image_obj.thumbnail.save(thumb_file.name, thumb_file)
                    image_obj.save()

            return redirect('search_results')

        else:
            return render(request, 'core/add_listing.html', {'form': form})  # form not valid

    else:
        form = ListingForm()

    return render(request, 'core/add_listing.html', {'form': form})




@login_required
def lost_found(request):
    if request.method == 'POST':
        form = LostFoundForm(request.POST, request.FILES)
        if form.is_valid():
            lost_item = form.save(commit=False)
            lost_item.posted_by_user = request.user
            lost_item.status = 'Unclaimed'
            lost_item.save()
            form.save_m2m()
            return redirect('lost_found')
    else:
        form = LostFoundForm()

    found_items = LostFound.objects.filter(status='Unclaimed')

    return render(request, 'core/lost_found.html', {
        'form': form,
        'found_items': found_items
    })

    
def logout_view(request):
    logout(request)
    return redirect('home')

def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])

            profile_pic = request.FILES.get('profile_picture_path')
            if profile_pic:
                user.profile_picture_path = profile_pic

            user.save()
            login(request, user)
            return redirect('home')
    else:
        form = SignupForm()

    return render(request, 'core/signup.html', {'form': form})



@login_required
def message_home(request):
    user = request.user

    # Build the sidebar conversation list
    raw = Message.objects.filter(
        Q(sender=user) | Q(recipient=user)
    ).select_related('listing', 'sender', 'recipient').order_by('-timestamp')

    conversations = []
    seen = set()
    for msg in raw:
        other = msg.recipient if msg.sender == user else msg.sender
        key = (other.id, msg.listing.id if msg.listing else None)
        if key not in seen and msg.listing:
            seen.add(key)
            conversations.append({
                'other_user': other,
                'listing':    msg.listing,
            })

    return render(request, 'core/messages.html', {
        'conversations': conversations,
        'recipient':     None,
        'messages':      [],
    })


@login_required
def messages_view(request, user_id, listing_id):
    user = request.user

    if user.id == user_id:
        return redirect('listing_detail', listing_id=listing_id)

    recipient = get_object_or_404(RegisteredUser, pk=user_id)
    listing = get_object_or_404(Listing, pk=listing_id)

    # Sidebar conversation list
    raw = Message.objects.filter(
        Q(sender=user) | Q(recipient=user)
    ).select_related('listing', 'sender', 'recipient').order_by('-timestamp')

    conversations = []
    seen = set()
    for msg in raw:
        other = msg.recipient if msg.sender == user else msg.sender
        key = (other.id, msg.listing.id if msg.listing else None)
        if key not in seen and msg.listing:
            seen.add(key)
            conversations.append({
                'other_user': other,
                'listing': msg.listing,
            })

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            Message.objects.create(
                sender=user,
                recipient=recipient,
                listing=listing,
                content=content
            )
        return redirect('messages_view', user_id=recipient.id, listing_id=listing.id)

    messages = Message.objects.filter(
        listing=listing
    ).filter(
        Q(sender=user, recipient=recipient) |
        Q(sender=recipient, recipient=user)
    ).order_by('timestamp')

    return render(request, 'core/messages.html', {
        'conversations': conversations,
        'recipient': recipient,
        'listing': listing,
        'messages': messages,
    })


@require_POST
@login_required
def mark_picked_up(request, transaction_id):
    transaction = get_object_or_404(Transaction, pk=transaction_id)

    # Only the seller can mark it as picked up
    if request.user != transaction.seller:
        return redirect('profile')

    # Update transaction
    transaction.transaction_status = 'Completed'
    transaction.is_picked_up = True
    transaction.save()

    # Remove listing from active listings entirely
    transaction.listing.listing_status = 'Expired'
    transaction.listing.save()

    return redirect('profile')


@login_required
def transaction_summary(request, transaction_id):
    transaction = get_object_or_404(Transaction, pk=transaction_id)

    # Only buyer or seller can access
    if request.user not in (transaction.buyer, transaction.seller):
        return redirect('profile')

    # Always try to fetch an existing review
    try:
        review = Review.objects.get(transaction=transaction)
    except Review.DoesNotExist:
        review = None

    form = None
    # Only the buyer can leave a review after pickup—and only if none exists
    if request.user == transaction.buyer and transaction.is_picked_up and not review:
        if request.method == 'POST':
            form = ReviewForm(request.POST)
            if form.is_valid():
                new_review = form.save(commit=False)
                new_review.reviewer      = request.user
                new_review.reviewed_user = transaction.seller
                new_review.transaction   = transaction
                new_review.save()
                return redirect('profile')
        else:
            form = ReviewForm()

    thumbnail = transaction.listing.images.filter(is_thumbnail=True, thumbnail__isnull=False).first()

    return render(request, 'core/payment_summary.html', {
        'transaction': transaction,
        'listing':     transaction.listing,
        'seller':      transaction.seller,
        'buyer':       transaction.buyer,
        'review':      review,
        'form':        form,
        'thumbnail':   thumbnail,
    })


@require_POST
@login_required
def send_pretext_message(request, listing_id):
    if request.method != 'POST':
        return redirect('listing_detail', listing_id=listing_id)

    listing = get_object_or_404(Listing, pk=listing_id)
    seller = listing.seller
    content = request.POST.get("message", "Hi, is this item still available?").strip()

    if seller == request.user:
        return redirect('listing_detail', listing_id=listing.id)

    Message.objects.create(
        sender=request.user,
        recipient=seller,
        listing=listing,
        content=content
    )
    return redirect('messages_view', user_id=seller.id, listing_id=listing.id)


@login_required
def edit_listing(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id, seller=request.user)
    form = ListingForm(request.POST or None, request.FILES or None, instance=listing)

    if request.method == 'POST':
        if form.is_valid():
            form.save()

            # 1. Handle deletions
            delete_ids = request.POST.getlist('delete_images')
            if delete_ids:
                images_to_delete = listing.images.filter(id__in=delete_ids)
                for img in images_to_delete:
                    if img.original:
                        img.original.delete(save=False)
                    if img.thumbnail:
                        img.thumbnail.delete(save=False)
                    img.delete()

            # 2. Handle new uploads
            new_images = request.FILES.getlist('images')
            for img_file in new_images:
                img_obj = Image.objects.create(
                    listing=listing,
                    image_type='Listing',
                    original=img_file,
                    is_thumbnail=False  # we'll set thumbnail in step 3
                )

            # 3. Update selected thumbnail
            thumb_id = request.POST.get('thumbnail_image_id')
            listing.images.update(is_thumbnail=False)  # reset all
            if thumb_id:
                new_thumb = listing.images.filter(id=thumb_id).first()
                if new_thumb:
                    new_thumb.is_thumbnail = True

                    # Re-generate thumbnail (in case it's a newly uploaded one)
                    pil_img = PilImage.open(new_thumb.original).convert('RGB')
                    pil_img.thumbnail((300, 300))
                    thumb_io = BytesIO()
                    pil_img.save(thumb_io, format='JPEG', quality=85)
                    thumb_file = ContentFile(thumb_io.getvalue(), name=f"thumb_{new_thumb.original.name}")
                    new_thumb.thumbnail.save(thumb_file.name, thumb_file)
                    new_thumb.save()

            return redirect('listing_detail', listing_id=listing.id)
        else:
            print("Form errors:", form.errors)

    return render(request, 'core/edit_listing.html', {
        'form': form,
        'listing': listing
    })

@login_required
def delete_listing(request, listing_id):
    listing = get_object_or_404(Listing, pk=listing_id, seller=request.user)

    # 1. Delete related images and their files
    for image in listing.images.all():
        if image.original and image.original.name:
            image.original.delete(save=False)
        if image.thumbnail and image.thumbnail.name:
            image.thumbnail.delete(save=False)
        image.delete()


    # 2. Delete the listing itself
    listing.delete()

    return redirect('profile')

@login_required
def user_reviews(request):
    reviews = Review.objects.filter(reviewed_user=request.user).order_by('-created_at')
    return render(request, 'core/user_reviews.html', {
        'reviews': reviews,
    })


@login_required
def update_profile_picture(request):
    if request.method == 'POST' and request.FILES.get('profile_picture_path'):
        user = request.user

        # Delete old picture file if one exists
        if user.profile_picture_path and user.profile_picture_path.name:
            user.profile_picture_path.delete(save=False)

        # Save new one
        user.profile_picture_path = request.FILES['profile_picture_path']
        user.save()

        return redirect('profile')

    return redirect('profile')

@login_required
def public_profile(request, user_id):
    seller = get_object_or_404(RegisteredUser, pk=user_id)
    listings = Listing.objects.filter(seller=seller, listing_status='Active')
    reviews = Review.objects.filter(reviewed_user=seller).order_by('-created_at')

    cumulative_rating = None
    if reviews.exists():
        total = 0
        weight_sum = 0
        for idx, review in enumerate(reviews):
            weight = max(1.0 - (idx * 0.1), 0.1)
            total += review.rating * weight
            weight_sum += weight
        cumulative_rating = round(total / weight_sum, 2)

    return render(request, 'core/public_profile.html', {
        'seller': seller,
        'listings': listings,
        'reviews': reviews,
        'cumulative_rating': cumulative_rating
    })


def api_featured_listings(request):
    listings = Listing.objects.filter(listing_status='Active', images__is_thumbnail=True).distinct().order_by('?')[:4]
    data = []
    for listing in listings:
        thumb = listing.images.filter(is_thumbnail=True).first()
        if thumb and thumb.thumbnail:
            data.append({
                'id': listing.id,
                'title': listing.title,
                'price': str(listing.price),
                'thumbnail_url': thumb.thumbnail.url,
            })
    return JsonResponse(data, safe=False)

def terms(request):
    return render(request, 'core/terms.html')