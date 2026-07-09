# Excessive Objects — Before vs After

## Run

```bash
python before.py   # 30,000 objects processed
python after.py    # 35 objects processed
```

## What to observe

**Before:** Template receives 10,000 users + 10,000 products + 10,000 orders.
Processing all of them is slow.

**After:** Template receives only 20 recent users, 10 recent products, 5 recent
orders. Stats show total counts without loading all objects.

## Key takeaway

Only pass the data the template actually needs. Use pagination and filtering
instead of dumping entire datasets into the template context.
