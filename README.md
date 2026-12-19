# Tiny Shop

A very small shop API, written with Python, Flask and SQLite.

The app runs, but it has bugs. Your job is to find and fix them.
See the task document for details.

## How to run

You need Python 3.10 or newer.

```
pip install -r requirements.txt
python seed.py
python app.py
```

The API runs at `http://127.0.0.1:5000`.

Run `python seed.py` again any time you want a fresh database.

## Test users

| Username | Password    |
| -------- | ----------- |
| ali      | ali12345    |
| sara     | sara12345   |
| admin    | admin12345  |

## Endpoints

| Method | URL                          | Login needed | What it does                          |
| ------ | ---------------------------- | ------------ | ------------------------------------- |
| POST   | `/login`                     | No           | Log in                                |
| POST   | `/logout`                    | No           | Log out                               |
| GET    | `/products?page=1`           | No           | List products, 5 per page             |
| GET    | `/products/search?q=cable`   | No           | Search products by name               |
| POST   | `/orders`                    | Yes          | Create a new order                    |
| GET    | `/orders`                    | Yes          | List my orders                        |
| GET    | `/orders/<id>`               | Yes          | See one of my orders                  |

All prices are in Toman.

## Examples (with curl)

Log in and save the session cookie:

```
curl -c cookies.txt -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username": "ali", "password": "ali12345"}'
```

Create an order. The frontend sends the price it showed to the user:

```
curl -b cookies.txt -X POST http://127.0.0.1:5000/orders \
  -H "Content-Type: application/json" \
  -d '{"items": [{"product_id": 1, "quantity": 2, "price": 150000},
                 {"product_id": 7, "quantity": 1, "price": 450000}]}'
```

List my orders:

```
curl -b cookies.txt http://127.0.0.1:5000/orders
```
