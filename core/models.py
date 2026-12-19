from django.db import models
from django.contrib.auth.models import User
from imagekit.models import ProcessedImageField
from imagekit.processors import ResizeToFit

class PropertyCategory(models.Model):
    GROUP_CHOICES = [
        ('single_unit', 'Single Unit Residential'),
        ('multi_unit', 'Multi-Unit Residential (Building / Estate)'),
        ('multi_floor', 'Multi-Floor Building (Flat)'),
        ('office', 'Commercial / Office Space'),
    ]
    name = models.CharField(max_length=100, unique=True)
    group = models.CharField(max_length=50, choices=GROUP_CHOICES, default='single_unit')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['group', 'name']
        verbose_name_plural = 'Property Categories'

    def __str__(self):
        return f"{self.name} ({self.get_group_display()})"


class Property(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='properties', null=True, blank=True)
    SINGLE_UNIT_CHOICES = [
        ('single_room', 'Single Room'),
        ('self_contained', 'Self-Contained Room'),
        ('studio', 'Studio Apartment'),
        ('1_bed', '1 Bedroom Apartment'),
        ('2_bed', '2 Bedroom Apartment'),
        ('3_plus_bed', '3+ Bedroom Apartment'),
        ('bungalow', 'Bungalow'),
        ('standalone', 'Standalone House'),
    ]
    MULTI_UNIT_CHOICES = [
        ('apartment_block', 'Apartment Block'),
        ('condo_block', 'Condominium Block'),
        ('flat', 'Flat (Multi-Floor Building)'),
    ]
    OFFICE_CHOICES = [
        ('private_office', 'Private Office'),
        ('shared_office', 'Shared Office'),
        ('office_building', 'Office Building / Complex'),
    ]
    CATEGORY_CHOICES = SINGLE_UNIT_CHOICES + MULTI_UNIT_CHOICES + OFFICE_CHOICES

    STATUS_CHOICES = [
        ('available', 'Available'),
        ('rented', 'Rented'),
        ('under_maintenance', 'Under Maintenance'),
        ('pending_verification', 'Pending Verification'),
        ('under_inspection', 'Under Inspection'),
    ]

    LISTING_TYPE_CHOICES = [
        ('rent', 'For Rent'),
        ('sale', 'For Sale'),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=200, unique=True, blank=True, null=True)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, blank=True, null=True)
    category_ref = models.ForeignKey(PropertyCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='properties')
    listing_type = models.CharField(max_length=20, choices=LISTING_TYPE_CHOICES, default='rent')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending_verification')
    price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    price_per_month = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    price_per_year = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    location = models.CharField(max_length=255)
    latitude = models.FloatField(null=True, blank=True, help_text="Latitude coordinate (e.g. 0.3476)")
    longitude = models.FloatField(null=True, blank=True, help_text="Longitude coordinate (e.g. 32.5825)")
    
    @property
    def is_for_sale(self):
        if self.listing_type == 'rent':
            return False
        if self.listing_type == 'sale':
            return True
        if self.category in ['bungalow', 'standalone']:
            return True
        t_lower = (self.title or '').lower()
        if any(k in t_lower for k in ['sale', 'land', 'plot', 'estate', 'villa']):
            return True
        if self.price and float(self.price) >= 50000000:
            return True
        return False

    @property
    def is_office(self):
        if self.category in ['private_office', 'shared_office', 'office_building']:
            return True
        t_lower = (self.title or '').lower()
        if any(k in t_lower for k in ['office', 'co-working', 'desk workspace', 'work space']):
            return True
        return False
    
    # Parent-Child relationship
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='units')
    
    is_multi_unit = models.BooleanField(default=False)
    bedrooms = models.IntegerField(null=True, blank=True)
    
    # Office specific fields
    floor = models.CharField(max_length=100, blank=True, null=True, help_text="e.g. 3rd Floor, Suite 3B")
    office_pricing_unit = models.CharField(max_length=50, blank=True, null=True, choices=[('per_table', 'Per Table'), ('per_sqm', 'Per Square Meter')])
    electricity_cost = models.CharField(max_length=100, blank=True, null=True)
    water_cost = models.CharField(max_length=100, blank=True, null=True)
    wifi_cost = models.CharField(max_length=100, blank=True, null=True)
    
    # Images (Hero + 7 Gallery supporting photos - auto-converted to WebP format)
    hero_image = ProcessedImageField(upload_to='properties/hero/', processors=[ResizeToFit(1200, 900, upscale=False)], format='WEBP', options={'quality': 80}, null=True, blank=True)
    image_1 = ProcessedImageField(upload_to='properties/gallery/', processors=[ResizeToFit(1200, 900, upscale=False)], format='WEBP', options={'quality': 80}, null=True, blank=True)
    image_2 = ProcessedImageField(upload_to='properties/gallery/', processors=[ResizeToFit(1200, 900, upscale=False)], format='WEBP', options={'quality': 80}, null=True, blank=True)
    image_3 = ProcessedImageField(upload_to='properties/gallery/', processors=[ResizeToFit(1200, 900, upscale=False)], format='WEBP', options={'quality': 80}, null=True, blank=True)
    image_4 = ProcessedImageField(upload_to='properties/gallery/', processors=[ResizeToFit(1200, 900, upscale=False)], format='WEBP', options={'quality': 80}, null=True, blank=True)
    image_5 = ProcessedImageField(upload_to='properties/gallery/', processors=[ResizeToFit(1200, 900, upscale=False)], format='WEBP', options={'quality': 80}, null=True, blank=True)
    image_6 = ProcessedImageField(upload_to='properties/gallery/', processors=[ResizeToFit(1200, 900, upscale=False)], format='WEBP', options={'quality': 80}, null=True, blank=True)
    image_7 = ProcessedImageField(upload_to='properties/gallery/', processors=[ResizeToFit(1200, 900, upscale=False)], format='WEBP', options={'quality': 80}, null=True, blank=True)

    # Documents
    building_plans = models.FileField(upload_to='properties/documents/', null=True, blank=True)
    occupancy_permit = models.FileField(upload_to='properties/documents/', null=True, blank=True)
    lc1_letter = models.FileField(upload_to='properties/documents/', null=True, blank=True)
    tenancy_agreement = models.FileField(upload_to='properties/documents/', null=True, blank=True)
    security_agreement = models.FileField(upload_to='properties/documents/', null=True, blank=True)
    
    # Continuous Rent Collection & Location Cascade
    collect_rent_by_trust = models.BooleanField(default=True, help_text="Do you want TRUST PROTOCOL to collect Rent from your Tenants")
    district = models.ForeignKey('ServiceDistrict', on_delete=models.SET_NULL, null=True, blank=True, related_name='properties')
    division = models.ForeignKey('ServiceDivision', on_delete=models.SET_NULL, null=True, blank=True, related_name='properties')
    village = models.ForeignKey('ServiceVillage', on_delete=models.SET_NULL, null=True, blank=True, related_name='properties')
    
    amenities = models.ManyToManyField('PropertyAmenity', blank=True, related_name='properties')
    property_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_available(self):
        if self.is_multi_unit:
            # For multi-unit buildings, availability is based on children
            return self.units.filter(status='available').exists()
        return self.status == 'available'

    def __str__(self):
        if self.parent:
            return f"{self.title} (Unit in {self.parent.title})"
        return self.title

    def get_absolute_url(self):
        from django.urls import reverse
        if self.slug:
            return reverse('property_detail_slug', kwargs={'slug': self.slug})
        return reverse('property_detail', kwargs={'property_id': self.id})

    def save(self, *args, **kwargs):
        if not self.property_id:
            import random
            while True:
                code = str(random.randint(100000, 999999))
                if not Property.objects.filter(property_id=code).exists():
                    self.property_id = code
                    break
        if not self.slug and self.title:
            from django.utils.text import slugify
            loc_str = self.location or "uganda"
            base_slug = slugify(f"{self.title}-in-{loc_str}")
            if not base_slug:
                base_slug = slugify(self.title) or f"property-{self.property_id or 'item'}"
            slug = base_slug
            counter = 1
            while Property.objects.filter(slug=slug).exclude(id=self.id).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    class Meta:
        verbose_name_plural = "Properties"

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('tenant', 'Tenant'),
        ('agent', 'Agent'),
        ('landlord', 'Landlord'),
        ('admin', 'Admin'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=50, blank=True)
    nin = models.CharField(max_length=100, blank=True)
    is_approved = models.BooleanField(default=False)
    
    # Expanded Tenant Profile fields
    phone_2 = models.CharField(max_length=50, blank=True, null=True)
    image = models.FileField(upload_to='profiles/', blank=True, null=True)
    profession = models.CharField(max_length=100, blank=True, null=True)
    place_of_work = models.CharField(max_length=100, blank=True, null=True)
    marriage_status = models.CharField(max_length=50, blank=True, null=True)
    number_of_children = models.IntegerField(default=0, blank=True, null=True)
    emergency_conditions = models.TextField(blank=True, null=True)
    doctor_contact = models.CharField(max_length=100, blank=True, null=True)
    national_id_or_passport = models.FileField(upload_to='documents/identity/', blank=True, null=True)

    # 2FA Authenticator TOTP fields
    totp_secret = models.CharField(max_length=64, blank=True, null=True)
    is_2fa_enabled = models.BooleanField(default=False)

    # Agent Registration & Qualification fields
    district = models.ForeignKey('ServiceDistrict', on_delete=models.SET_NULL, null=True, blank=True, related_name='user_profiles')
    division = models.ForeignKey('ServiceDivision', on_delete=models.SET_NULL, null=True, blank=True, related_name='user_profiles')
    village = models.ForeignKey('ServiceVillage', on_delete=models.SET_NULL, null=True, blank=True, related_name='user_profiles')
    physical_address = models.CharField(max_length=255, blank=True, null=True)
    education_level = models.CharField(max_length=100, blank=True, null=True)
    languages = models.CharField(max_length=255, blank=True, null=True)
    what_do_you_do = models.CharField(max_length=255, blank=True, null=True)
    education_documents = models.FileField(upload_to='documents/agents/education/', blank=True, null=True)
    lc1_letter = models.FileField(upload_to='documents/agents/lc1/', blank=True, null=True)
    proof_of_work_1 = models.FileField(upload_to='documents/agents/work_proof/', blank=True, null=True)
    proof_of_work_2 = models.FileField(upload_to='documents/agents/work_proof/', blank=True, null=True)
    proof_of_work_3 = models.FileField(upload_to='documents/agents/work_proof/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} ({self.role})"

class AgentRole(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class InspectionAgent(models.Model):
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='agent_record')
    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=50)
    nin = models.CharField(max_length=100, blank=True, null=True)
    role = models.ForeignKey(AgentRole, on_delete=models.SET_NULL, null=True, blank=True, related_name='agents')
    district = models.ForeignKey('ServiceDistrict', on_delete=models.SET_NULL, null=True, blank=True, related_name='agents')
    division = models.ForeignKey('ServiceDivision', on_delete=models.SET_NULL, null=True, blank=True, related_name='agents')
    village = models.ForeignKey('ServiceVillage', on_delete=models.SET_NULL, null=True, blank=True, related_name='agents')
    physical_address = models.CharField(max_length=255, blank=True, null=True)
    education_level = models.CharField(max_length=100, blank=True, null=True)
    languages = models.CharField(max_length=255, blank=True, null=True)
    what_do_you_do = models.CharField(max_length=255, blank=True, null=True)
    national_id_doc = models.FileField(upload_to='documents/agents/identity/', blank=True, null=True)
    education_documents = models.FileField(upload_to='documents/agents/education/', blank=True, null=True)
    lc1_letter = models.FileField(upload_to='documents/agents/lc1/', blank=True, null=True)
    proof_of_work_1 = models.FileField(upload_to='documents/agents/work_proof/', blank=True, null=True)
    proof_of_work_2 = models.FileField(upload_to='documents/agents/work_proof/', blank=True, null=True)
    proof_of_work_3 = models.FileField(upload_to='documents/agents/work_proof/', blank=True, null=True)
    image = models.FileField(upload_to='agents/', null=True, blank=True)
    agent_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    joined_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.agent_id:
            import random
            while True:
                code = str(random.randint(100000, 999999))
                if not InspectionAgent.objects.filter(agent_id=code).exists():
                    self.agent_id = code
                    break
        super().save(*args, **kwargs)

class Inspection(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Inspection'),
        ('in_progress', 'Inspection in Progress'),
        ('completed', 'Inspection Completed'),
    ]
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='inspections')
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='in_progress')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Inspection for {self.property.title} ({self.get_status_display()})"

class InspectionReport(models.Model):
    STATUS_CHOICES = [
        ('approved', 'Approved / Safe'),
        ('flagged', 'Flagged / Minor Concerns'),
        ('rejected', 'Rejected / Unsafe'),
    ]
    inspection = models.ForeignKey(Inspection, on_delete=models.CASCADE, related_name='reports')
    agent = models.ForeignKey(InspectionAgent, on_delete=models.SET_NULL, null=True, blank=True, related_name='reports')
    findings = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='approved')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report by {self.agent.name if self.agent else 'Unknown'} for {self.inspection.property.title}"

class PropertyAmenity(models.Model):
    LAYER_CHOICES = [
        ('core', 'Core Details'),
        ('verification', 'Verification Details'),
        ('luxury', 'Luxury/Optional Amenities'),
        ('indoor', 'Indoor Amenities'),
        ('utilities', 'Utilities & Infrastructure'),
        ('security', 'Security Features'),
        ('outdoor', 'Outdoor Amenities'),
        ('building', 'Building Features'),
        ('location', 'Location & Convenience'),
        ('rental', 'Rental & Management Features'),
        ('commercial', 'Land & Commercial Property Features'),
    ]
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=100) # e.g. "Indoor", "Utilities", "Security", etc.
    layer = models.CharField(max_length=50, choices=LAYER_CHOICES, default='luxury')
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.get_layer_display()})"

class ProximityCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class ProximityItem(models.Model):
    category = models.ForeignKey(ProximityCategory, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} in {self.category.name}"

class PropertyProximity(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='proximities')
    item = models.ForeignKey(ProximityItem, on_delete=models.CASCADE)
    distance_km = models.DecimalField(max_digits=5, decimal_places=2) # e.g. 1.25 KM
    
    class Meta:
        unique_together = ('property', 'item')
        
    def __str__(self):
        return f"{self.item.name} is {self.distance_km} KM from {self.property.title}"

# --- NEW TENANT DASHBOARD MODELS ---

class TenantBooking(models.Model):
    tenant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='bookings')
    booked_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=30, 
        choices=[
            ('pending_payment', 'Pending payment'),
            ('active', 'Paid'),
            ('reserved', 'Paid'),
            ('failed_payment', 'Failed payment'),
            ('expired', 'Failed payment'),
            ('paid_rent', 'Paid')
        ], 
        default='pending_payment'
    )
    booking_fee = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    
    def is_expired(self):
        from django.utils import timezone
        if not self.expires_at:
            return False
        return timezone.now() > self.expires_at and self.status == 'active'

    def __str__(self):
        return f"Booking for {self.property.title} by {self.tenant.username}"

class TenantRental(models.Model):
    tenant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rentals')
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='rentals')
    start_date = models.DateField(auto_now_add=True)
    move_in_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20, 
        choices=[('active', 'Active'), ('terminated', 'Terminated')], 
        default='active'
    )
    signed_agreement = models.FileField(upload_to='agreements/signed/', null=True, blank=True)
    co_occupants_image = models.FileField(upload_to='occupants/', null=True, blank=True)
    payment_type = models.CharField(
        max_length=20, 
        choices=[('rent_2', '2 Months Rent'), ('rent_3', '3 Months Rent')], 
        default='rent_2'
    )
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    
    def __str__(self):
        return f"Rental of {self.property.title} by {self.tenant.username}"

class ViewingRequest(models.Model):
    tenant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='viewing_requests')
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='viewing_requests')
    assigned_agent = models.ForeignKey('InspectionAgent', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_viewings')
    preferred_date = models.DateTimeField()
    status = models.CharField(
        max_length=20, 
        choices=[('pending', 'Pending Review'), ('approved', 'Approved'), ('declined', 'Declined')], 
        default='pending'
    )
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Viewing for {self.property.title} requested by {self.tenant.username}"

class MaintenanceRequest(models.Model):
    tenant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='maintenance_requests')
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='maintenance_requests')
    issue_description = models.TextField()
    category = models.CharField(max_length=100) # Plumbing, Electrical, Structural, Security, Other
    reported_to = models.CharField(
        max_length=20, 
        choices=[('landlord', 'Landlord'), ('agent', 'Trust Agent')], 
        default='landlord'
    )
    status = models.CharField(
        max_length=20, 
        choices=[('pending', 'Pending'), ('in_progress', 'In Progress'), ('resolved', 'Resolved')], 
        default='pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Maintenance for {self.property.title} reported to {self.reported_to}"

class FavoriteProperty(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorite_properties')
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'property')
        verbose_name_plural = 'Favorite Properties'

    def __str__(self):
        return f"{self.user.username} favorited {self.property.title}"


class CommitteeExecutive(models.Model):
    name = models.CharField(max_length=150)
    role = models.CharField(max_length=150)
    email = models.EmailField(max_length=254, null=True, blank=True)
    image = models.FileField(upload_to='committee/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.role}"


class ServiceDistrict(models.Model):
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class ServiceDivision(models.Model):
    district = models.ForeignKey(ServiceDistrict, on_delete=models.CASCADE, related_name='divisions')
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('district', 'name')

    def __str__(self):
        return f"{self.name} ({self.district.name})"

class ServiceVillage(models.Model):
    division = models.ForeignKey(ServiceDivision, on_delete=models.CASCADE, related_name='villages')
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('division', 'name')

    def __str__(self):
        return f"{self.name} ({self.division.name})"


class PopupLogic(models.Model):
    PAGE_CHOICES = [
        ('search', 'Find a Property (Search Page)'),
        ('tenant_dashboard', 'Tenant Dashboard'),
        ('all', 'All Pages'),
    ]
    
    TRIGGER_CHOICES = [
        ('load', 'On Page Load'),
        ('payment_success', 'After Payment Completed (Redirect Trigger)'),
    ]
    
    POPUP_TYPE_CHOICES = [
        ('marketing', 'Marketing & Promotion'),
        ('logistics', 'Logistics / Booking Flow'),
    ]

    title = models.CharField(max_length=200)
    popup_type = models.CharField(max_length=20, choices=POPUP_TYPE_CHOICES, default='marketing')
    display_page = models.CharField(max_length=50, choices=PAGE_CHOICES, default='search')
    trigger_event = models.CharField(max_length=50, choices=TRIGGER_CHOICES, default='load')
    content = models.TextField(help_text="HTML/Text description of the offer or logistical guidelines")
    image = models.FileField(upload_to='popups/', null=True, blank=True, help_text="Popup hero graphic or icon")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_popup_type_display()} - {self.title}"


class SiteSetting(models.Model):
    site_name = models.CharField(max_length=100, default='TRUST')
    site_icon = models.FileField(upload_to='site_settings/', null=True, blank=True, help_text="Favicon / Tab icon")
    site_logo = models.FileField(upload_to='site_settings/', null=True, blank=True, help_text="Top header logo replacement for 'Shield and TRUST'")
    pdf_logo = models.FileField(upload_to='site_settings/', null=True, blank=True, help_text="Official high-resolution logo for PDF reports")

    # Counter Stats configured by Admin
    stat_properties = models.IntegerField(default=120, help_text="Houses / Properties Counter Display")
    stat_tenants = models.IntegerField(default=450, help_text="Tenants Counter Display")
    stat_moved_in = models.IntegerField(default=380, help_text="Moved In Counter Display")
    stat_landlords = models.IntegerField(default=85, help_text="Landlords Counter Display")
    stat_districts = models.IntegerField(default=14, help_text="Districts Counter Display")
    stat_agents = models.IntegerField(default=32, help_text="Agents Counter Display")
    stat_offices = models.IntegerField(default=45, help_text="Offices Counter Display")
    stat_projects = models.IntegerField(default=28, help_text="Projects Counter Display")

    # Top Selling Apartment configured by Admin
    top_selling_title = models.CharField(max_length=200, default="Penthouse Apartment in Kololo", help_text="Top Selling Apartment Title")
    top_selling_price = models.CharField(max_length=100, default="UGX 2,500,000 / mo", help_text="Top Selling Apartment Price")
    top_selling_location = models.CharField(max_length=150, default="Kololo, Kampala", help_text="Top Selling Apartment Location")
    top_selling_image = models.FileField(upload_to='featured/', null=True, blank=True, help_text="Top Selling Apartment Image uploaded by Admin")
    top_selling_link = models.CharField(max_length=255, default="/search/", help_text="Top Selling Apartment Link URL")

    # Custom Split Section Images configured by Admin
    pipeline_left_image = models.FileField(upload_to='pipeline/', null=True, blank=True, help_text="Left Section Image uploaded by Admin")
    pipeline_right_image = models.FileField(upload_to='pipeline/', null=True, blank=True, help_text="Right Section Image uploaded by Admin")

    # About Us Images configured by Admin
    about_hero_image = models.FileField(upload_to='site_settings/', null=True, blank=True, help_text="About Us Premium Hero Image uploaded by Admin")
    about_founder_image = models.FileField(upload_to='site_settings/', null=True, blank=True, help_text="About Us Founder Story Image uploaded by Admin")
    about_pillars_image_1 = models.FileField(upload_to='site_settings/', null=True, blank=True, help_text="About Us Pillars Image 1 uploaded by Admin")
    about_pillars_image_2 = models.FileField(upload_to='site_settings/', null=True, blank=True, help_text="About Us Pillars Image 2 uploaded by Admin")
    about_mission_image_1 = models.FileField(upload_to='site_settings/', null=True, blank=True, help_text="About Us Mission Image 1 uploaded by Admin")
    about_mission_image_2 = models.FileField(upload_to='site_settings/', null=True, blank=True, help_text="About Us Mission Image 2 uploaded by Admin")
    about_work_video_image = models.FileField(upload_to='site_settings/', null=True, blank=True, help_text="About Us How We Work Video Showcase Image uploaded by Admin")
    about_contact_image = models.FileField(upload_to='site_settings/', null=True, blank=True, help_text="About Us Contact Form Left Image uploaded by Admin")

    def __str__(self):
        return "Site Settings"

    class Meta:
        verbose_name = "Site Setting"
        verbose_name_plural = "Site Settings"


class PropertyPanorama(models.Model):
    PANORAMA_TYPE_CHOICES = [
        ('360', '360° Full Room Panorama'),
        ('180', '180° Balcony / Partial View'),
    ]
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='panoramas')
    title = models.CharField(max_length=150, help_text="e.g. Living Room, Master Bedroom, Balcony View")
    panorama_type = models.CharField(max_length=10, choices=PANORAMA_TYPE_CHOICES, default='360')
    image = models.FileField(upload_to='properties/panoramas/')
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"{self.title} ({self.get_panorama_type_display()}) - {self.property.title}"


class HeroVideo(models.Model):
    title = models.CharField(max_length=255, default="Estate Hero Video")
    video = models.FileField(upload_to='hero_videos/', help_text="Upload MP4/WebM video file for landing page hero background slider")
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.title


def generate_secret_property_id():
    """
    Generates a 6-character alphanumeric code in uppercase,
    excluding '0' and 'O' to eliminate any ambiguity.
    Allowed characters: 1-9 and A-Z except O.
    """
    import secrets
    charset = "123456789ABCDEFGHIJKLMNPQRSTUVWXYZ"
    return ''.join(secrets.choice(charset) for _ in range(6))


class ConstructionProject(models.Model):
    STATUS_CHOICES = [
        ('ongoing', 'Ongoing Construction'),
        ('completed', 'Completed Project'),
        ('upcoming', 'Upcoming Project'),
    ]

    title = models.CharField(max_length=255, help_text="e.g. Heights Executive Villa - Naalya Phase 2")
    location = models.CharField(max_length=255, blank=True, help_text="e.g. Naalya, Kampala, Uganda")
    short_description = models.TextField(help_text="Brief summary of the ongoing construction work")
    full_description = models.TextField(blank=True, help_text="Detailed project specifications, materials, and milestones")
    video = models.FileField(upload_to='project_videos/', blank=True, null=True, help_text="Upload MP4 video demonstrating construction progress")
    video_url = models.URLField(blank=True, help_text="Optional external video URL (e.g. MP4 or YouTube embed link)")
    thumbnail = models.ImageField(upload_to='project_thumbnails/', blank=True, null=True, help_text="Project cover image poster")
    hero_image = models.FileField(upload_to='project_thumbnails/', blank=True, null=True, help_text="Project hero/cover image")
    progress_percentage = models.IntegerField(default=0, help_text="Construction completion percentage (0 to 100)")
    completed_milestones = models.JSONField(default=list, blank=True, help_text="List of completed milestone numbers (1 to 25)")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ongoing')
    supervisor_name = models.CharField(max_length=150, blank=True, default="TRUST Engineering & Supervision Unit")
    client_name = models.CharField(max_length=150, blank=True, help_text="Optional client/owner reference")
    owner_phone = models.CharField(max_length=50, blank=True, help_text="Registered owner phone contact for credentials check")
    owner_email = models.EmailField(blank=True, null=True, help_text="Registered owner email")
    property_id = models.CharField(
        max_length=10, 
        unique=True, 
        blank=True, 
        null=True, 
        help_text="Top secret 6-char alphanumeric code (e.g. 7K9X2B, uppercase without 0 or O)"
    )
    application = models.ForeignKey(
        'DiasporaClientApplication', 
        null=True, 
        blank=True, 
        on_delete=models.SET_NULL, 
        related_name='construction_projects'
    )
    start_date = models.DateField(blank=True, null=True)
    expected_completion = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.progress_percentage}% Complete)"

    def save(self, *args, **kwargs):
        if not self.property_id:
            while True:
                code = generate_secret_property_id()
                if not ConstructionProject.objects.filter(property_id=code).exists() and not DiasporaClientApplication.objects.filter(property_id=code).exists():
                    self.property_id = code
                    break
        super().save(*args, **kwargs)


class ConstructionSliderImage(models.Model):
    image = models.FileField(upload_to='construction/slider/')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Construction Slider Image #{self.id}"


class ShowcaseSliderImage(models.Model):
    image = models.FileField(upload_to='showcase/slider/')
    title = models.CharField(max_length=255, blank=True, null=True, help_text="Primary text / headline for the hero slide")
    secondary_text = models.TextField(blank=True, null=True, help_text="Secondary text / subtext synced with the hero slide")
    order = models.IntegerField(default=0, help_text="Display order sequence")
    is_active = models.BooleanField(default=True, help_text="Show or hide this slide")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"Hero Slide #{self.id} ({self.title or 'Untitled'})"


class LandingPageAsset(models.Model):
    SLOT_CHOICES = [
        ('joseph_idle', 'Joseph — Idle Posture (Conclusion)'),
        ('joseph_speaking', 'Joseph — Speaking Posture (Cards)'),
        ('how_step_1', 'How It Works — Step 1 (Tell Us What You\'re Looking For)'),
        ('how_step_2', 'How It Works — Step 2 (We Search)'),
        ('how_step_3', 'How It Works — Step 3 (We Verify)'),
        ('how_step_4', 'How It Works — Step 4 (You Move In With Confidence)'),
        ('diaspora_land', 'Diaspora — 01 Land Location'),
        ('diaspora_construction', 'Diaspora — 02 Construction'),
        ('diaspora_renovation', 'Diaspora — 03 House Renovation'),
        ('joseph_leaning', 'Property Detail — Joseph Leaning on Price Card'),
        ('joseph_celebration', 'Registration — Joseph Jumping in Celebration'),
    ]

    SLOT_GROUPS = [
        {
            'heading': 'Section 2 · Joseph Advisor Showcase',
            'subtitle': 'Transparent PNG cutouts of Joseph shown beside the 4 tenant cards and conclusion.',
            'slots': [
                ('joseph_idle', 'Joseph — Idle Posture', 'Used on the final conclusion card (e.g. joseph 1.png)', True),
                ('joseph_speaking', 'Joseph — Speaking Posture', 'Used while the 4 white cards appear (e.g. joseph 2.png)', True),
            ],
        },
        {
            'heading': 'Section 3 · How It Works (4 Steps)',
            'subtitle': 'Transparent PNG scenes placed in front of the STEP 1–4 headers. Empty transparent margins are trimmed automatically on upload.',
            'slots': [
                ('how_step_1', 'Step 1 · Tell Us What You\'re Looking For', 'Joseph taking notes with client (e.g. joseph and friend.png)', True),
                ('how_step_2', 'Step 2 · We Search', 'Joseph searching the Uganda map (e.g. joseph seraching.png)', True),
                ('how_step_3', 'Step 3 · We Verify', 'Joseph with checklist at house (e.g. joseph verifing house.png)', True),
                ('how_step_4', 'Step 4 · You Move In With Confidence', 'Key handover with happy family (e.g. joseph handing over to the friend.png)', True),
            ],
        },
        {
            'heading': 'Section 5 · Are You in the Diaspora?',
            'subtitle': 'Widescreen (16:9) scenes displayed on the three Diaspora service cards.',
            'slots': [
                ('diaspora_land', '01 · Land Location', 'Joseph inspecting land plot (e.g. locating land.jpeg)', False),
                ('diaspora_construction', '02 · Construction', 'Joseph supervising construction crew (e.g. construction.jpeg)', False),
                ('diaspora_renovation', '03 · House Renovation', 'Joseph managing house renovation (e.g. house renovation.jpeg)', False),
            ],
        },
        {
            'heading': 'Property Detail & Registration Companions',
            'subtitle': 'Transparent PNG cutouts of Joseph for the Property Price card and the Registration Success fireworks celebration. Empty transparent margins are trimmed automatically on upload.',
            'slots': [
                ('joseph_leaning', 'Joseph — Leaning on Price Card', 'Used on the Property Detail page right of the price card (e.g. leaning on the wall.png)', True),
                ('joseph_celebration', 'Joseph — Jumping in Celebration', 'Shown with 4s fireworks after successful tenant/agent sign-up (e.g. jumping in celebration.png)', True),
            ],
        },
    ]

    slot = models.CharField(max_length=50, choices=SLOT_CHOICES, unique=True)
    image = models.FileField(upload_to='landing_assets/')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['slot']

    def __str__(self):
        return f"Landing Asset: {self.get_slot_display()}"


class DiasporaClientApplication(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('under_review', 'Under Verification'),
        ('approved', 'Approved & Contract Active'),
        ('rejected', 'Declined'),
    ]

    PAYMENT_CHOICES = [
        ('swift', 'SWIFT Wire Transfer'),
        ('bank_direct', 'Direct Bank Transfer'),
        ('escrow', 'TRUST Escrow Account'),
        ('mobile_money', 'Mobile Money (MTN / Airtel)'),
        ('other', 'Other Arrangement'),
    ]

    # 1. Personal details
    full_name = models.CharField(max_length=255)
    passport_or_id = models.CharField(max_length=100, help_text="Passport Number or National ID Number")
    id_document = models.FileField(upload_to='diaspora_ids/', blank=True, null=True, help_text="Passport or ID Upload")
    applicant_photo = models.ImageField(upload_to='diaspora_photos/', blank=True, null=True, help_text="Applicant Passport Size Photo")
    country_of_residence = models.CharField(max_length=150)
    email = models.EmailField()
    phone_number = models.CharField(max_length=50)

    # 2. Land ownership status & details
    owns_land = models.CharField(max_length=10, default='yes', help_text="yes or no")
    land_proof = models.FileField(upload_to='diaspora_land_proofs/', blank=True, null=True, help_text="Proof of land ownership: Title, Agreement, or Search Letter")
    district = models.CharField(max_length=150)
    sub_county = models.CharField(max_length=150, blank=True)
    village = models.CharField(max_length=150, blank=True)

    # Land acquisition requirements (if owns_land == 'no')
    desired_land_size = models.CharField(max_length=100, blank=True, help_text="e.g. 50x100 ft, 100x100 ft, 1 Acre")
    desired_land_type = models.CharField(max_length=100, blank=True, help_text="Agricultural, Rental setup, Commercial, Urban, Off-town residential")
    land_budget_range = models.CharField(max_length=100, blank=True, help_text="e.g. UGX 30M - 70M")

    # 3. Building concept & budget
    building_plans = models.FileField(upload_to='diaspora_plans/', blank=True, null=True, help_text="Building plans or architectural concept files")
    building_concept_notes = models.TextField(blank=True, help_text="Building concept notes or custom specs")
    budget_range = models.CharField(max_length=100, blank=True, help_text="e.g. UGX 100M - 250M")
    construction_budget_range = models.CharField(max_length=100, blank=True, help_text="Construction budget range")
    preferred_timeline = models.CharField(max_length=100, help_text="e.g. Immediate (1-3 months)")

    # 4. Next of kin in Uganda
    next_of_kin_name = models.CharField(max_length=255)
    next_of_kin_relationship = models.CharField(max_length=100, blank=True)
    next_of_kin_phone = models.CharField(max_length=50)
    next_of_kin_district = models.CharField(max_length=150, blank=True)

    # 5. Payment method
    payment_method = models.CharField(max_length=50, choices=PAYMENT_CHOICES, default='swift')

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    property_id = models.CharField(
        max_length=10, 
        unique=True, 
        blank=True, 
        null=True, 
        help_text="Secret 6-char alphanumeric code (uppercase without 0 or O)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} ({self.country_of_residence}) - {self.district}"

    def save(self, *args, **kwargs):
        if not self.property_id:
            while True:
                code = generate_secret_property_id()
                if not DiasporaClientApplication.objects.filter(property_id=code).exists() and not ConstructionProject.objects.filter(property_id=code).exists():
                    self.property_id = code
                    break
        super().save(*args, **kwargs)


class PesapalTransaction(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('COMPLETED', 'Completed'),
        ('FAILED', 'Failed'),
        ('CANCELLED', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    booking = models.ForeignKey(TenantBooking, on_delete=models.SET_NULL, null=True, blank=True)
    rental = models.ForeignKey(TenantRental, on_delete=models.SET_NULL, null=True, blank=True)
    
    merchant_reference = models.CharField(max_length=100, unique=True)
    order_tracking_id = models.CharField(max_length=150, blank=True, null=True)
    amount = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    currency = models.CharField(max_length=10, default='UGX')
    payment_type = models.CharField(max_length=50, default='booking_fee')
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    ipn_id = models.CharField(max_length=150, blank=True, null=True)
    redirect_url = models.URLField(max_length=500, blank=True, null=True)
    raw_response = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.merchant_reference} - UGX {self.amount:,.0f} ({self.status})"


class OfficeApplication(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='office_applications')
    company_name = models.CharField(max_length=255)
    brn = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=50)
    industry = models.CharField(max_length=150, blank=True, null=True)
    number_of_staff = models.IntegerField(default=1)
    preferred_move_in = models.DateField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    cert_doc = models.FileField(upload_to='office_certs/', blank=True, null=True)
    company_logo = models.ImageField(upload_to='office_logos/', blank=True, null=True)
    booking_fee = models.DecimalField(max_digits=12, decimal_places=2, default=100000.00)
    payment_status = models.CharField(
        max_length=20,
        choices=[('pending_payment', 'Pending Payment'), ('paid', 'Paid')],
        default='pending_payment'
    )
    expires_at = models.DateTimeField(blank=True, null=True)
    status = models.CharField(
        max_length=20,
        choices=[('pending', 'Pending Review'), ('approved', 'Approved'), ('declined', 'Declined')],
        default='pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Office Application for {self.company_name} ({self.property.title})"


class RentCollection(models.Model):
    STATUS_CHOICES = [
        ('paid', 'Paid'),
        ('pending', 'Pending'),
        ('overdue', 'Overdue'),
        ('grace_period', 'Grace Period'),
        ('vacant', 'Vacant'),
    ]

    landlord = models.ForeignKey(User, on_delete=models.CASCADE, related_name='landlord_rent_collections')
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='rent_collections')
    tenant = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='tenant_rent_collections')
    unit_number = models.CharField(max_length=100, help_text="e.g. Single Room #01 or Unit 3B")
    property_category = models.CharField(max_length=100, blank=True, null=True, help_text="Category name from PropertyCategory")
    monthly_rent = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    due_date = models.DateField(null=True, blank=True)
    last_payment_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='vacant')
    trust_collects_rent = models.BooleanField(default=True, help_text="Whether TRUST Protocol handles rent collection for this unit")
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['property_category', 'unit_number']
        verbose_name = 'Rent Collection'
        verbose_name_plural = 'Rent Collections'

    def __str__(self):
        return f"{self.unit_number} - {self.property.title} ({self.get_status_display()})"


class HouseLocateRequest(models.Model):
    STATUS_CHOICES = [
        ('pending_payment', 'Pending Search Fee Payment'),
        ('paid_searching', 'Paid – Agent Searching'),
        ('property_located', 'Property Located'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='locate_requests')
    assigned_agent = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_locate_requests')
    located_property = models.ForeignKey('Property', on_delete=models.SET_NULL, null=True, blank=True, related_name='locate_requests')

    # Step 1: Property Requirements
    preferred_locations = models.JSONField(default=list, help_text="List of selected village names/IDs")
    min_budget = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    max_budget = models.DecimalField(max_digits=12, decimal_places=2)
    house_type = models.CharField(max_length=100)
    bedrooms = models.IntegerField(null=True, blank=True)
    time_or_period = models.CharField(max_length=150)
    special_requirements = models.TextField(blank=True)

    # Step 2: Authorization
    is_authorized = models.BooleanField(default=True)
    authorized_at = models.DateTimeField(auto_now_add=True)

    # Step 3: Personal Information
    full_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=50)
    profession = models.CharField(max_length=150)
    email = models.EmailField()
    nin_number = models.CharField(max_length=100)

    # Step 4: 20% Search Fee & Payment Status
    search_fee = models.DecimalField(max_digits=12, decimal_places=2, help_text="20% of max_budget")
    payment_status = models.CharField(
        max_length=20,
        choices=[('pending_payment', 'Pending Payment'), ('paid', 'Paid'), ('failed', 'Failed')],
        default='pending_payment'
    )
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending_payment')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'House Locate Request'
        verbose_name_plural = 'House Locate Requests'

    def __str__(self):
        return f"Locate Request #{self.id} - {self.full_name} ({self.house_type}, Max UGX {self.max_budget:,.0f})"


class PropertyReaction(models.Model):
    REACTION_CHOICES = [
        ('like', 'Like'),
        ('dislike', 'Dislike'),
    ]

    property = models.ForeignKey('Property', on_delete=models.CASCADE, related_name='reactions')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='property_reactions')
    session_key = models.CharField(max_length=64, blank=True, db_index=True)
    reaction = models.CharField(max_length=10, choices=REACTION_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        actor = self.user.username if self.user else (self.session_key[:8] or 'guest')
        return f"{actor} {self.reaction}d {self.property.title}"


class TransportOption(models.Model):
    name = models.CharField(max_length=120)
    image = models.FileField(upload_to='transport/', null=True, blank=True)
    description = models.CharField(max_length=255, blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'created_at']

    def __str__(self):
        return self.name


class TransportBookingRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='transport_requests')
    transport_option = models.ForeignKey(TransportOption, on_delete=models.SET_NULL, null=True, blank=True, related_name='booking_requests')
    transport_name = models.CharField(max_length=120)
    departure_address = models.CharField(max_length=255)
    departure_lat = models.FloatField(null=True, blank=True)
    departure_lng = models.FloatField(null=True, blank=True)
    destination_district = models.CharField(max_length=120)
    destination_division = models.CharField(max_length=120, blank=True)
    destination_village = models.CharField(max_length=120, blank=True)
    destination_notes = models.CharField(max_length=255, blank=True)
    full_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=40)
    move_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.transport_name}: {self.departure_address} -> {self.destination_village or self.destination_district}"






