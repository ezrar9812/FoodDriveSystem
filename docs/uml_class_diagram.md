# UML Class Diagram

This diagram shows the four model classes (`models/`) — their attributes, methods, and the relationships between them, based on the database schema in [`database_schema.md`](database_schema.md).

## Model Layer

```mermaid
classDiagram
    class FoodItem {
        +str name
        +int category_id
        +int quantity
        +str unit
        +Optional~date~ expiration_date
        +Optional~date~ date_added
        +Optional~int~ item_id
        +is_low_stock(threshold: int) bool
        +is_expiring_soon(days: int) bool
        +__str__() str
    }

    class Distribution {
        +int item_id
        +int quantity_distributed
        +Optional~date~ date_distributed
        +Optional~str~ recipient
        +Optional~int~ user_id
        +Optional~int~ distribution_id
        +__str__() str
    }

    class Category {
        +str name
        +Optional~int~ category_id
        +__str__() str
    }

    class User {
        +str username
        +str role
        +Optional~int~ user_id
        +is_admin() bool
        +__str__() str
    }

    Category "1" --o "many" FoodItem : categorizes
    FoodItem "1" --o "many" Distribution : is distributed as
    User "1" --o "many" Distribution : records
```

*(Renders automatically on GitHub. View elsewhere via the [Mermaid Live Editor](https://mermaid.live).)*

## Reading This Diagram

**All four classes are `@dataclass`es** — the attributes shown are exactly the fields declared in each class; `@dataclass` generates their `__init__` automatically (see [Developer Documentation](developer_guide.md#why-dataclass-for-models) for why).

**Only `FoodItem` and `User` have behavior methods.** This is a deliberate design choice, not an oversight: `is_low_stock()` and `is_expiring_soon()` are checks intrinsic to what a `FoodItem` *is*, and `is_admin()` is intrinsic to what a `User` *is*. `Distribution` and `Category` are intentionally simpler — they represent data (a historical record, a label) with no behavior of their own. Logic that spans multiple models — like comparing a `Distribution` request against a `FoodItem`'s current stock — deliberately lives in the controller layer instead, not on either model.

**The relationships mirror the database foreign keys exactly:**
- One `Category` groups many `FoodItem`s (`FoodItem.category_id`)
- One `FoodItem` can appear in many `Distribution`s over time (`Distribution.item_id`)
- One `User` can record many `Distribution`s (`Distribution.user_id`)

## Where the Controller Layer Fits In

The model classes above have no knowledge of the database or the GUI — they're plain data. The controller layer is what connects them to storage:

```mermaid
classDiagram
    class InventoryController {
        +add_item(item: FoodItem) FoodItem
        +update_item(item: FoodItem) void
        +delete_item(item_id: int) void
        +get_all_items(sort_by: str) List~FoodItem~
        +search_items(keyword: str) List~FoodItem~
    }

    class DistributionController {
        +record_distribution(d: Distribution) Distribution
        +get_all_distributions() List~dict~
    }

    InventoryController ..> FoodItem : creates/returns
    DistributionController ..> Distribution : creates/returns
    DistributionController ..> FoodItem : reads stock from
```

The dashed arrows (`..>`) represent a *dependency* rather than ownership — `InventoryController` doesn't contain a `FoodItem`, it creates and hands them back to whoever called it (usually a view). This is what keeps the model layer completely independent of both the database and the GUI, and is described in full in the [Developer Documentation](developer_guide.md#architecture-overview).
