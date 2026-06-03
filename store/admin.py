from django.contrib import admin
from .models import Category, Product, Order, OrderItem, Review, Wishlist


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'discount_price', 'stock', 'available', 'featured', 'new_arrival')
    list_filter = ('available', 'featured', 'new_arrival', 'category')
    list_editable = ('available', 'featured', 'new_arrival', 'stock', 'price')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'size', 'quantity', 'price')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'full_name', 'status', 'total_price', 'created_at')
    list_filter = ('status',)
    search_fields = ('full_name', 'email', 'user__username')
    list_editable = ('status',)
    inlines = [OrderItemInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'rating', 'created_at')
    list_filter = ('rating',)


admin.site.register(Wishlist)

admin.site.site_header = 'FashionStore Admin'
admin.site.site_title = 'FashionStore'
admin.site.index_title = 'Store Management'
