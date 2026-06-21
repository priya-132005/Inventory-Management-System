from django.contrib import admin
from .models import Warehouse, Product, Inventory, Transfer, AuditLog


def process_transfer(modeladmin, request, queryset):
    for transfer in queryset:

        source_inventory = Inventory.objects.get(
            warehouse=transfer.source,
            product=transfer.product
        )

        destination_inventory, created = Inventory.objects.get_or_create(
            warehouse=transfer.destination,
            product=transfer.product,
            defaults={"quantity": 0}
        )

        if source_inventory.quantity < transfer.quantity:
            raise Exception("Not enough stock in source warehouse")

        source_inventory.quantity -= transfer.quantity
        source_inventory.save()

        destination_inventory.quantity += transfer.quantity
        destination_inventory.save()

    modeladmin.message_user(request, "Transfer processed successfully!")


process_transfer.short_description = "Process selected transfers"


class TransferAdmin(admin.ModelAdmin):
    actions = [process_transfer]


admin.site.register(Warehouse)
admin.site.register(Product)
admin.site.register(Inventory)
admin.site.register(Transfer, TransferAdmin)
admin.site.register(AuditLog)