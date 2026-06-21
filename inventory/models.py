from django.db import models


class Warehouse(models.Model):
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=100)
    sku = models.CharField(max_length=50, unique=True)
    threshold = models.IntegerField(default=10)

    def __str__(self):
        return self.name


class Inventory(models.Model):
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    quantity = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.product} - {self.warehouse}"


class AuditLog(models.Model):
    action = models.CharField(max_length=50)
    product = models.CharField(max_length=100)
    source = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    quantity = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} - {self.product}"


class Transfer(models.Model):
    source = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE,
        related_name="transfer_out"
    )

    destination = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE,
        related_name="transfer_in"
    )

    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):

        source_inventory = Inventory.objects.get(
            warehouse=self.source,
            product=self.product
        )

        if source_inventory.quantity < self.quantity:
            raise Exception("Not enough stock")

        # Deduct from source warehouse
        source_inventory.quantity -= self.quantity
        source_inventory.save()

        # Add to destination warehouse
        destination_inventory, created = Inventory.objects.get_or_create(
            warehouse=self.destination,
            product=self.product,
            defaults={"quantity": 0}
        )

        destination_inventory.quantity += self.quantity
        destination_inventory.save()

        # Create audit log
        AuditLog.objects.create(
            action="TRANSFER",
            product=self.product.name,
            source=self.source.name,
            destination=self.destination.name,
            quantity=self.quantity
        )

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product} {self.source} → {self.destination}"


def check_low_stock():
    low_stock_items = []

    for item in Inventory.objects.all():
        if item.quantity < item.product.threshold:
            low_stock_items.append(item)

    return low_stock_items