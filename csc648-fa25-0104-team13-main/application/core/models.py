from django.db import models
from django.core.validators import RegexValidator
from django.utils import timezone
from django.contrib.auth.models import AbstractUser

class RegisteredUser(AbstractUser):
    ACCOUNT_TYPES = [
        ('Student', 'Student'),
        ('Faculty', 'Faculty'),
        ('Admin', 'Admin'),  # Not shown to regular users
    ]

    sfsu_validator = RegexValidator(
        regex=r'^[\w\.-]+@sfsu\.edu$',
        message='Email must be an SFSU email (ending with @sfsu.edu)',
    )
    
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True, validators=[sfsu_validator])
    profile_picture_path = models.CharField(max_length=255, blank=True, null=True)
    bio = models.CharField(max_length=250, blank=True, null=True)
    account_type = models.CharField(max_length=10, choices=ACCOUNT_TYPES)
    gator_points = models.IntegerField(default=0)
    profile_picture_path = models.ImageField(upload_to='uploads/profiles/', blank=True, null=True)
    REQUIRED_FIELDS = ['email', 'account_type']
    USERNAME_FIELD = 'username'

    def __str__(self):
        return self.username


class Listing(models.Model):
    CATEGORY_CHOICES = [
        ('Books', 'Books'), ('Electronics', 'Electronics'),
        ('Dorm Essentials', 'Dorm Essentials'), ('Furniture', 'Furniture'),
        ('Clothing', 'Clothing'), ('School Supplies', 'School Supplies'),
        ('Bikes', 'Bikes'), ('Automobile', 'Automobile'),
        ('Kitchenware', 'Kitchenware'), ('Appliances', 'Appliances'),
        ('Art Supplies', 'Art Supplies'), ('Sports Equipment', 'Sports Equipment'),
        ('Musical Instruments', 'Musical Instruments'), ('Tickets', 'Tickets'),
        ('Health & Beauty', 'Health & Beauty'), ('Pet Supplies', 'Pet Supplies'),
        ('Games & Hobbies', 'Games & Hobbies'), ('Misc', 'Misc'),
    ]

    CONDITION_CHOICES = [
        ('New', 'New'),
        ('Slightly Used', 'Slightly Used'),
        ('Used', 'Used'),
    ]

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Sold', 'Sold'),
        ('Expired', 'Expired'),
    ]

    # not using this location part in front end just here to keep the existing db
    LOCATION_CHOICES = [
        ('Library', 'Library'), ('Student Center', 'Student Center'), ('Burk Hall', 'Burk Hall'),
        ('Business Building', 'Business Building'), ('HSS Building', 'HSS Building'),
        ('Science Building', 'Science Building'), ('Gymnasium', 'Gymnasium'),
        ('Fine Arts Building', 'Fine Arts Building'), ('Creative Arts Building', 'Creative Arts Building'),
        ('Children’s Campus', 'Children’s Campus'), ('Marcus Hall', 'Marcus Hall'),
        ('Mashouf Wellness Center', 'Mashouf Wellness Center'), ('Mary Ward Hall', 'Mary Ward Hall'),
        ('Mary Park Hall', 'Mary Park Hall'), ('West Grove Commons', 'West Grove Commons'),
        ('Towers Junior Suites', 'Towers Junior Suites'), ('Towers at Centennial Square', 'Towers at Centennial Square'),
        ('Village at Centennial Square', 'Village at Centennial Square'),
        ('University Park North', 'University Park North'), ('University Park South', 'University Park South'),
        ('Manzanita Square', 'Manzanita Square'),
    ]

    seller = models.ForeignKey(RegisteredUser, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    description = models.TextField(max_length=500)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='Used')
    tags = models.CharField(max_length=200, blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    date_listed = models.DateTimeField(default=timezone.now)
    pickup_location = models.CharField(max_length=50, choices=LOCATION_CHOICES, blank=True, null=True)
    listing_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')
    number_of_views = models.IntegerField(default=0)
    flag_inappropriate = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class Transaction(models.Model):
    TRANSACTION_STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Completed', 'Completed'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('Gator Points', 'Gator Points'),
        ('Cash', 'Cash'),
        ('Split', 'Split'),
    ]

    transaction_id = models.AutoField(primary_key=True)
    buyer = models.ForeignKey(RegisteredUser, related_name='purchases', on_delete=models.CASCADE)
    seller = models.ForeignKey(RegisteredUser, related_name='sales', on_delete=models.CASCADE)
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE)
    transaction_date = models.DateTimeField(auto_now=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_status = models.CharField(max_length=20, choices=TRANSACTION_STATUS_CHOICES)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    paid_by_points = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    paid_by_cash = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_picked_up = models.BooleanField(default=False)

    def __str__(self):
        return f"Transaction {self.transaction_id}"


class LostFound(models.Model):

    STATUS_CHOICES = [
        ('Claimed', 'Claimed'),
        ('Unclaimed', 'Unclaimed'),
    ]

    lost_found_id = models.AutoField(primary_key=True)
    posted_by_user = models.ForeignKey(RegisteredUser, on_delete=models.CASCADE)
    item_name = models.CharField(max_length=100, null=True)
    item_description = models.CharField(max_length=500)
    found_date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Unclaimed')
    claim_date = models.DateField(blank=True, null=True)

    def __str__(self):
        return f"Found Item - {self.item_name or 'Unnamed'}"



class Message(models.Model):
    sender = models.ForeignKey(RegisteredUser, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(RegisteredUser, on_delete=models.CASCADE, related_name='received_messages')
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='related_messages', null=True)
    content = models.TextField(max_length=1000)
    timestamp = models.DateTimeField(default=timezone.now)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f'Message from {self.sender.username} to {self.recipient.username}'

    class Meta:
        ordering = ['timestamp']


class Review(models.Model):
    reviewer = models.ForeignKey(RegisteredUser, on_delete=models.CASCADE, related_name='given_reviews')
    reviewed_user = models.ForeignKey(RegisteredUser, on_delete=models.CASCADE, related_name='received_reviews')
    transaction = models.OneToOneField(Transaction, on_delete=models.CASCADE)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review by {self.reviewer.username} for {self.reviewed_user.username} ({self.rating} stars)"



class Image(models.Model):
    IMAGE_TYPE_CHOICES = [
        ('Listing', 'Listing'),
    ]

    listing = models.ForeignKey('Listing', on_delete=models.CASCADE, related_name='images')
    image_type = models.CharField(max_length=20, choices=IMAGE_TYPE_CHOICES, default='Listing')

    original = models.ImageField(upload_to='uploads/originals/')
    thumbnail = models.ImageField(upload_to='uploads/thumbnails/', blank=True, null=True)
    is_thumbnail = models.BooleanField(default=False)

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image {self.id} - {self.image_type}"
