# Pagination — Loading All Records vs 20 Per Page

## Run

```bash
python before.py   # 10,000 records — slow
python after.py    # 20 records/pag — fast
```

## What to observe

**Before:** Loads 10,000 records from DB (2s query), renders all into a
massive HTML page (~800 KB). Unusable at scale.

**After:** Loads only 20 records (50ms query), renders tiny page (~3 KB).
Shows total count and "Next Page" link. User can navigate through pages.

## Key takeaway

Always paginate large datasets. SQLAlchemy's `paginate()` makes it easy:
```python
users = User.query.paginate(page=page, per_page=20, error_out=False)
```
